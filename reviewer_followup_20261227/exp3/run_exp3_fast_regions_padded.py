"""Exact regional native prompt-state scan after whole-layer scan.
Use native cached lower K/V, explicitly recompute mixed upper suffix only.
Identity-certified zero-delta masks do not cause fabricated forward rows.
"""
import argparse,json,time,tempfile,traceback
from pathlib import Path
import torch
from native_runner import NativeRunner,SEEDS
from batch_hybrid_scores import score_hybrid_requests
from partial_suffix_prefix import capture_prefix_states,suffix_prefix
from native_patch_recompute_control import patched_recompute_generate
from run_exp3_fast_whole_padded import cache_verify
from run_exp3_optimized import prep,quant_gate,write_json,load_rows,append,sha,ARMS
def err(a,b):return max(abs(a['lp'][v]-b['lp'][v]) for v in a['lp'])
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--model',required=True);p.add_argument('--deck',required=True);p.add_argument('--quant-reference',required=True);p.add_argument('--output',required=True)
 p.add_argument('--dtype',default='bfloat16');p.add_argument('--device',default='cpu');p.add_argument('--threads',type=int,default=6);p.add_argument('--tol',type=float,default=.06)
 p.add_argument('--pair-scope',choices=['priority','all-aligned'],default='priority');p.add_argument('--limit',type=int,default=0);p.add_argument('--diagnostic-if-gate-fails',action='store_true')
 p.add_argument('--cuts',default='0,18,35');p.add_argument('--regions',default='instruction,evidence,question,final');p.add_argument('--increment-batch',type=int,default=3);p.add_argument('--query-pad',type=int,default=16)
 args=p.parse_args();d=Path(args.output);results=d/'raw.jsonl';past=load_rows(results)
 deck=json.loads(Path(args.deck).read_text(encoding='utf8'));by={x['id']:x for x in deck}
 if args.query_pad>1:assert any(x.get('kind')=='parity' and x.get('status')=='measured' and x.get('query_pad')==args.query_pad and (x.get('singleton_raw_logit_audit') or {}).get('passed') for x in past),'actual query-pad singleton raw-logit gate must pass first'
 lock=json.loads((d/'lock.json').read_text())
 assert lock['deck_sha256']==sha(args.deck) and lock['quant_reference_sha256']==sha(args.quant_reference) and lock['model_config_sha256']==sha(Path(args.model)/'config.json') and lock['dtype']==args.dtype and lock['device']==args.device
 ledger=[x for x in deck if x['language']=='sw' and x['task']=='ledger' and x['arm'] in ARMS]
 gate=quant_gate(past,ledger)
 if not gate.get('gate_pass') and not args.diagnostic_if_gate_fails:raise SystemExit('Native gate failed or incomplete')
 with (d/'implementation_versions.jsonl').open('a',encoding='utf8') as f:
  f.write(json.dumps(dict(implementation='exact upper suffix partial-prompt replay, padded-query native candidates, direct prehook cache and no-cache greedy controls; measured identity certificates',run_sha=sha(__file__),runner_sha=sha(Path(__file__).with_name('native_runner.py')),suffix_sha=sha(Path(__file__).with_name('partial_suffix_prefix.py')),batch_sha=sha(Path(__file__).with_name('batch_hybrid_scores.py')),args=vars(args)))+'\n')
 pairs=[]
 for a in ledger:
  if a['arm']!=ARMS[0]:continue
  b=by[a['id'].replace(ARMS[0],ARMS[1])]
  if a['tokens']!=b['tokens']:continue
  if args.pair_scope=='priority' and a['world'] not in ('01','11'):continue
  pairs.append((a,b))
 pairs.sort(key=lambda v:(v[0]['world'] not in ('01','11'),v[0]['family'],v[0]['world']))
 done={(x['kind'],x.get('id'),x.get('cut'),x.get('region')):x for x in past if x.get('status')=='measured'}
 r=NativeRunner(args.model,args.device,args.dtype,args.threads)
 cuts=list(range(len(r.layers))) if args.cuts=='all' else [int(x) for x in args.cuts.split(',')]
 rg=args.regions.split(',')
 for a,b in pairs[:args.limit or None]:
  id=a['id']
  pending=[(c,z) for c in cuts for z in rg if ('scan',id,c,z) not in done]
  if not pending:continue
  # Ensure full-state effect exists for every region cut first.
  if any(('scan',id,c,'whole') not in done for c,z in pending):
   append(results,dict(kind='region_stage',id=id,status='missing_whole_scan',missing=sorted(set(c for c,z in pending if ('scan',id,c,'whole') not in done))));continue
  tic=time.monotonic()
  try:
   e1,e2=prep(r,a),prep(r,b);n=e1['n'];changed=[i for i,(x,y) in enumerate(zip(e1['ids'],e2['ids'])) if x!=y]
   assert n==e2['n'] and e1['labels']==e2['labels'] and e1['regions']==e2['regions'] and set(changed)<=set(e1['regions']['cue'])
   with tempfile.TemporaryDirectory(prefix='regional_states_',dir=d) as tmp:
    pp1,hs1=capture_prefix_states(r,e1,cuts,disk=Path(tmp)/'a');pp2,hs2=capture_prefix_states(r,e2,cuts,disk=Path(tmp)/'b')
    baseq=score_hybrid_requests(r,[('a',e1,*pp1),('b',e2,*pp2)],args.increment_batch,(None,),args.query_pad);base1=baseq['a'];base2=baseq['b'];base=[base1['score'],base2['score']]
    append(results,dict(kind='regional_capture',id=id,status='measured',endpoints=base,generated=[base1['generated'],base2['generated']],seconds=time.monotonic()-tic))
    # Actual direct prehook vs suffix partial controls on early/mid/late selected cuts.
    sent=sorted(set([cuts[0],cuts[len(cuts)//2],cuts[-1]]));batch=args.increment_batch;failed=False
    for cut in sent:
     h1=r.load_state(hs1[cut]).cpu();h2=r.load_state(hs2[cut]).cpu()
     mask=e1['regions']['instruction'];t0=time.monotonic();req=[];direct=[];kvs=[]
     for j,(e,pp,hs,hd) in enumerate(((e1,pp1,h1,h2),(e2,pp2,h2,h1))):
      cp,info=suffix_prefix(r,e,pp,hs,hd,cut,mask);req.append((str(j),e,*cp))
      direct_pref=r.causal_prefix(e,cut,hd,mask);kv=cache_verify(cp,direct_pref);kvs.append(kv)
      direct.append((str(j),e,*direct_pref))
     native=score_hybrid_requests(r,req,batch,(None,),args.query_pad)
     control=score_hybrid_requests(r,direct,batch,(None,),args.query_pad)
     ce=max(err(native[str(j)],control[str(j)]) for j in range(2));cg=all(native[str(j)]['generated']==control[str(j)]['generated'] for j in range(2))
     recompute=None
     if cut==sent[len(sent)//2]:
      recompute=[patched_recompute_generate(r,e,cut,hd,mask)[0] for e,hd in ((e1,h2),(e2,h1))]
      cg=cg and all(native[str(j)]['generated'][0]==recompute[j] for j in range(2))
     ok=ce<=args.tol and cg;failed=failed or not ok
     append(results,dict(kind='regional_controls',id=id,cut=cut,region='instruction',status='measured' if ok else 'failed',partial_suffix_lp_error=ce,generated_exact=cg,cache_errors=kvs,direct_no_cache_generated=recompute,increment_batch=batch,query_pad=args.query_pad,seconds=time.monotonic()-t0))
     if not ok:break
    if failed:continue
    for cut,region in pending:
     t0=time.monotonic();h1=r.load_state(hs1[cut]).cpu();h2=r.load_state(hs2[cut]).cpu();mask=e1['regions'][region]
     req=[];infos=[];qq={}
     for j,(e,pp,hs,hd,baseq) in enumerate(((e1,pp1,h1,h2,base1),(e2,pp2,h2,h1,base2))):
      cp,info=suffix_prefix(r,e,pp,hs,hd,cut,mask);infos.append(info)
      if info['identity']:qq[str(j)]=baseq
      else:req.append((str(j),e,*cp))
     if req:
      ss=score_hybrid_requests(r,req,batch,(None,),args.query_pad);qq.update(ss)
     z1,z2=qq['0'],qq['1'];elapsed=time.monotonic()-t0
     append(results,dict(kind='scan',id=id,cut=cut,region=region,status='measured',method='native_upper_suffix_recompute_from_mixed_residual_or_bitwise_identity_certificate',identity_certificates=infos,scientific_forward_executed=[not x['identity'] for x in infos],mask=mask,endpoints=base,patched_scores=[z1['score'],z2['score']],effects=[z1['score']-base[0],z2['score']-base[1]],candidate_lp=[z1['lp'],z2['lp']],generated=[z1['generated'][0],z2['generated'][0]],increment_batch=batch,query_pad=args.query_pad,seconds=elapsed,counts=dict(r.counts)))
  except Exception as ex:
   traceback.print_exc();append(results,dict(kind='region_stage',id=id,status='failed',error=repr(ex)));raise
if __name__=='__main__':main()

