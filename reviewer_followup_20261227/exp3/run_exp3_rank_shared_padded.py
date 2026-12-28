"""Native fixed-middle-cut complete-answer attribution with checked shared padded gradient.
Must pass actual behavioral replication, padded query raw-logit audit, full sweep,
and native direct candidate/gradient equivalence before interpreting results.
"""
import argparse,json,time,tempfile,traceback
from pathlib import Path
import torch
from native_runner import NativeRunner,SEEDS
from partial_suffix_prefix import capture_prefix_states,suffix_prefix
from batch_hybrid_scores import score_hybrid_requests
from native_patch_recompute_control import patched_recompute_generate
from shared_prefix_gradient_padded import shared_prefix_evaluate,verify_shared
from run_exp3_optimized import prep,quant_gate,load_rows,append,sha,ARMS

def err(z,lp):return max(abs(z['lp'][v]-lp[v]) for v in lp)
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--model',required=True);p.add_argument('--deck',required=True);p.add_argument('--quant-reference',required=True);p.add_argument('--output',required=True)
 p.add_argument('--dtype',default='bfloat16');p.add_argument('--device',default='cpu');p.add_argument('--threads',type=int,default=6);p.add_argument('--candidate-batch',type=int,default=1);p.add_argument('--increment-batch',type=int,default=2);p.add_argument('--query-pad',type=int,default=16);p.add_argument('--tol',type=float,default=.06);p.add_argument('--grad-rtol',type=float,default=.01)
 p.add_argument('--cut',type=int,default=18);p.add_argument('--nodes',type=int,default=8);p.add_argument('--k',type=int,default=3);p.add_argument('--pair-scope',choices=['priority','all-aligned'],default='priority');p.add_argument('--limit',type=int,default=0);p.add_argument('--diagnostic-if-gate-fails',action='store_true')
 args=p.parse_args();d=Path(args.output);results=d/'raw.jsonl';past=load_rows(results);deck=json.loads(Path(args.deck).read_text(encoding='utf8'));by={x['id']:x for x in deck};lock=json.loads((d/'lock.json').read_text())
 assert lock['deck_sha256']==sha(args.deck) and lock['quant_reference_sha256']==sha(args.quant_reference) and lock['model_config_sha256']==sha(Path(args.model)/'config.json') and lock['dtype']==args.dtype and lock['device']==args.device
 if args.query_pad>1:assert any(x.get('kind')=='parity' and x.get('status')=='measured' and x.get('query_pad')==args.query_pad and (x.get('singleton_raw_logit_audit') or {}).get('passed') for x in past),'actual query pad gate required'
 ledger=[x for x in deck if x['language']=='sw' and x['task']=='ledger' and x['arm'] in ARMS];gate=quant_gate(past,ledger)
 if not gate.get('gate_pass') and not args.diagnostic_if_gate_fails:raise SystemExit('Native behavior gate failed/incomplete')
 with (d/'implementation_versions.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(dict(implementation='native shared prompt suffix gradient with causal future residual dummy queries, direct score+gradient checks and sparse masks actual native padded candidates',run_sha=sha(__file__),runner_sha=sha(Path(__file__).with_name('native_runner.py')),gradient_sha=sha(Path(__file__).with_name('shared_prefix_gradient_padded.py')),args=vars(args)))+'\n')
 pairs=[]
 for a in ledger:
  if a['arm']!=ARMS[0]:continue
  b=by[a['id'].replace(ARMS[0],ARMS[1])]
  if a['tokens']!=b['tokens']:continue
  if args.pair_scope=='priority' and a['world'] not in ('01','11'):continue
  pairs.append((a,b))
 pairs.sort(key=lambda q:(q[0]['world'] not in ('01','11'),q[0]['family'],q[0]['world']))
 done={(x['kind'],x.get('id'),x.get('cut'),x.get('region')):x for x in past if x.get('status')=='measured'}
 r=NativeRunner(args.model,args.device,args.dtype,args.threads,args.candidate_batch,checkpoint_grad=True);cut=args.cut
 direct_eval=r.evaluate
 for a,b in pairs[:args.limit or None]:
  id=a['id'];tic=time.monotonic()
  if ('rank',id,cut,'attribution') in done:continue
  prior=done.get(('scan',id,cut,'whole'))
  if not prior:append(results,dict(kind='rank',id=id,cut=cut,status='missing_whole_scan'));continue
  try:
   e1,e2=prep(r,a),prep(r,b);n=e1['n'];assert n==e2['n'] and e1['labels']==e2['labels'] and e1['regions']==e2['regions'] and set(i for i,(x,y) in enumerate(zip(e1['ids'],e2['ids'])) if x!=y)<=set(e1['regions']['cue'])
   with tempfile.TemporaryDirectory(prefix='rank_shared_',dir=d) as t:
    p1,h1=capture_prefix_states(r,e1,[cut]);p2,h2=capture_prefix_states(r,e2,[cut]);h1=h1[cut];h2=h2[cut]
    padded=lambda req,modes=(None,):score_hybrid_requests(r,req,args.increment_batch,modes,args.query_pad)
    bb=padded([('a',e1,*p1),('b',e2,*p2)]);base=[bb['a']['score'],bb['b']['score']]
    full_prior=prior['effects']
    # actual candidate tail residual states from direct native teacher-forcing, not inferred.
    r.activation_dir=Path(t);st1,lp1=r.capture_candidates(e1,cut);st2,lp2=r.capture_candidates(e2,cut)
    be=max(err(bb['a'],lp1),err(bb['b'],lp2))
    if be>args.tol:
     append(results,dict(kind='rank',id=id,cut=cut,status='candidate_endpoint_parity_failed',error=be));continue
    # Verify shared-gradient numerical equivalence on actual model at both endpoints
    # and at midpoint in each direction, before using optimized objective.
    mid=h1.float()+.5*(h2.float()-h1.float());checks=[]
    for label,e,st,own in [('a',e1,st1,h1),('b',e2,st2,h2)]:
     for alpha,h in [(0.,own),(.5,mid)]:
      start=time.monotonic()
      z=verify_shared(r,e,cut,st,h,score_tol=args.tol,grad_rtol=args.grad_rtol,query_pad=args.query_pad);z.update(direction=label,alpha=alpha,seconds=time.monotonic()-start);checks.append(z)
      append(results,dict(kind='rank_shared_gradient_control',id=id,cut=cut,status='measured' if z['pass'] else 'failed',direction=label,alpha=alpha,audit=z,seconds=z['seconds']))
      if not z['pass']:break
     if not checks[-1]['pass']:break
    if not all(z['pass'] for z in checks):continue
    # Retain direct function for later independent finite intervention check.
    def shared_eval(e,c,st,h=None,mask=None,grad=False,full_source=None):
     if grad:
      assert h is not None and full_source is None
      return shared_prefix_evaluate(r,e,c,st,h,grad=True,mask=mask,query_pad=args.query_pad)
     return direct_eval(e,c,st,h=h,mask=mask,grad=grad,full_source=full_source)
    r.evaluate=shared_eval
    try:rank=r.rank(e1,e2,cut,st1,st2,h1,h2,nodes=args.nodes,k=args.k)
    finally:r.evaluate=direct_eval
    # Actual full swap at this cut from native stitched states, identical objective used by all methods.
    full=padded([('a',e1,*r.splice_full_prompt(p1,p2,cut)),('b',e2,*r.splice_full_prompt(p2,p1,cut))])
    truth=[full['a']['score']-base[0],full['b']['score']-base[1]]
    append(results,dict(kind='rank_targets',id=id,cut=cut,status='measured',effects=truth,prior_whole_effects=full_prior,prior_discrepancy=[abs(x-y) for x,y in zip(truth,full_prior)],integrated_credit=rank['integrated_sum'],credit_closure=[x-y for x,y in zip(rank['integrated_sum'],truth)]))
    measured={};cache={}
    for name,mask in rank['masks'].items():
     start=time.monotonic();key=tuple(sorted(mask))
     if key in cache:
      measured[name]={**cache[key],'reused_identical_mask':True};continue
     req=[]
     for label,e,pp,hs,hd in [('a',e1,p1,h1,h2),('b',e2,p2,h2,h1)]:
      pref,info=suffix_prefix(r,e,pp,hs,hd,cut,mask);req.append((label,e,*pref))
     got=padded(req,(None,)+SEEDS);q,z=got['a'],got['b'];effects=[q['score']-base[0],z['score']-base[1]];ae=[abs(x-y) for x,y in zip(effects,truth)]
     res=dict(mask=list(key),scores=[q['score'],z['score']],effects=effects,abs_error=ae,normalized_error=[x/max(abs(y),1e-6) for x,y in zip(ae,truth)],candidate_lp=[q['lp'],z['lp']],generated=[q['generated'],z['generated']],seconds=time.monotonic()-start,query_pad=args.query_pad,reused_identical_mask=False)
     if name=='signed':
      # Actual direct whole-sequence native teacher-forced score AND no-cache
      # complete greedy output check for this sparse intervention, both directions.
      ctl=[]
      for label,e,st,hd in [('a',e1,st1,h2),('b',e2,st2,h1)]:
       dc=direct_eval(e,cut,st,h=hd,mask=mask);gen,_=patched_recompute_generate(r,e,cut,hd,mask);er=err(got[label],dc['lp']);ge=gen==got[label]['generated'][0]
       ctl.append(dict(direction=label,max_candidate_lp_error=er,generated_exact=ge,pass_=er<=args.tol and ge))
      res['direct_sparse_controls']=ctl
      if not all(x['pass_'] for x in ctl):append(results,dict(kind='rank',id=id,cut=cut,status='sparse_control_failed',controls=ctl));break
     cache[key]=res;measured[name]=res
     append(results,dict(kind='rank_method',id=id,cut=cut,method=name,status='measured',result=res,seconds=res['seconds']))
    if len(measured)!=len(rank['masks']):continue
    append(results,dict(kind='rank',id=id,cut=cut,region='attribution',status='measured',endpoints=base,full_effects=truth,rank=rank,closure=[x-y for x,y in zip(rank['integrated_sum'],truth)],methods=measured,shared_gradient_controls=checks,seconds=time.monotonic()-tic,counts=dict(r.counts),compute=dict(gradient_nodes=args.nodes,selection_k=args.k,explanation='same k and nonzero delta eligibility; exact IG requires more backward compute than local/norm; random mask seeds 17,29,43,71,101')))
  except Exception as ex:
   traceback.print_exc();append(results,dict(kind='rank',id=id,cut=cut,status='failed',error=repr(ex)));raise
if __name__=='__main__':main()

