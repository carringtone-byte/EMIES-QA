"""Native full-state all-layer sweep with validated padded-query continuation.
Actual teacher-forced control on sentinel cuts and direct prehook cache equivalence.
Padded future queries never recorded as outputs; exact crop before each next token.
"""
import argparse,json,time,tempfile,traceback
from pathlib import Path
import torch
from native_runner import NativeRunner,SEEDS
from batch_hybrid_scores import score_hybrid_requests
from partial_suffix_prefix import capture_prefix_states
from native_patch_recompute_control import patched_recompute_generate
from run_exp3_optimized import prep,quant_gate,load_rows,append,sha,ARMS

def err(q,lp):return max(abs(q['lp'][v]-lp[v]) for v in lp)
def cache_verify(a,b):
  ff,aa=a;gg,bb=b;kes=[];ves=[]
  for x,y in zip(aa.layers,bb.layers):
    kes.append(float((x.keys.float()-y.keys.float()).abs().max()));ves.append(float((x.values.float()-y.values.float()).abs().max()))
  return dict(first_logit_abs=float((ff-gg).abs().max()),key_max_abs=max(kes),value_max_abs=max(ves),keys_bitwise=max(kes)==0,values_bitwise=max(ves)==0)

def main():
 p=argparse.ArgumentParser()
 p.add_argument('--model',required=True);p.add_argument('--deck',required=True);p.add_argument('--quant-reference',required=True);p.add_argument('--output',required=True)
 p.add_argument('--dtype',default='bfloat16');p.add_argument('--device',default='cpu');p.add_argument('--threads',type=int,default=6);p.add_argument('--candidate-batch',type=int,default=2);p.add_argument('--increment-batch',type=int,default=3);p.add_argument('--query-pad',type=int,default=16);p.add_argument('--tol',type=float,default=.06)
 p.add_argument('--pair-scope',choices=['priority','all-aligned'],default='priority');p.add_argument('--limit',type=int,default=0);p.add_argument('--controls',default='0,18,35');p.add_argument('--cut-chunk',type=int,default=3);p.add_argument('--diagnostic-if-gate-fails',action='store_true');p.add_argument('--seeds',action='store_true')
 args=p.parse_args();d=Path(args.output);results=d/'raw.jsonl';past=load_rows(results);deck=json.loads(Path(args.deck).read_text(encoding='utf8'));by={x['id']:x for x in deck};lock=json.loads((d/'lock.json').read_text())
 assert lock['deck_sha256']==sha(args.deck) and lock['quant_reference_sha256']==sha(args.quant_reference) and lock['model_config_sha256']==sha(Path(args.model)/'config.json') and lock['dtype']==args.dtype and lock['device']==args.device
 if args.query_pad>1:
  assert any(x.get('kind')=='parity' and x.get('status')=='measured' and x.get('query_pad')==args.query_pad and (x.get('singleton_raw_logit_audit') or {}).get('passed') for x in past),'actual native query-pad raw-logit parity must pass first'
 ledger=[x for x in deck if x['language']=='sw' and x['task']=='ledger' and x['arm'] in ARMS];gate=quant_gate(past,ledger)
 if not gate.get('gate_pass') and not args.diagnostic_if_gate_fails:raise SystemExit('Native behavioral replication gate failed or incomplete')
 with (d/'implementation_versions.jsonl').open('a',encoding='utf8') as f:
  f.write(json.dumps(dict(implementation='native exact full-prompt KV equivalence and padded-query candidate continuation; direct teacher-forced+prehook+no-cache recompute controls',run_sha=sha(__file__),runner_sha=sha(Path(__file__).with_name('native_runner.py')),padding_sha=sha(Path(__file__).with_name('native_padded_increment.py')),args=vars(args)))+'\n')
 pairs=[]
 for a in ledger:
  if a['arm']!=ARMS[0]:continue
  b=by[a['id'].replace(ARMS[0],ARMS[1])]
  if a['tokens']!=b['tokens']:
   if not any(x['kind']=='exclusion' and x.get('id')==a['id'] for x in past):append(results,dict(kind='exclusion',id=a['id'],status='unaligned_GGUF_lengths',a=a['tokens'],b=b['tokens']))
   continue
  if args.pair_scope=='priority' and a['world'] not in ('01','11'):continue
  pairs.append((a,b))
 pairs.sort(key=lambda q:(q[0]['world'] not in ('01','11'),q[0]['family'],q[0]['world']))
 done={(x['kind'],x.get('id'),x.get('cut'),x.get('region')):x for x in past if x.get('status')=='measured'}
 r=NativeRunner(args.model,args.device,args.dtype,args.threads,args.candidate_batch);L=len(r.layers)
 cuts=list(range(L)) if args.controls=='all' else [int(x) for x in args.controls.split(',')]
 for a,b in pairs[:args.limit or None]:
  id=a['id'];pending=[c for c in range(L) if ('scan',id,c,'whole') not in done]
  if not pending:continue
  tic=time.monotonic()
  try:
   e1,e2=prep(r,a),prep(r,b);n=e1['n'];changed=[i for i,(x,y) in enumerate(zip(e1['ids'],e2['ids'])) if x!=y]
   if n!=e2['n'] or e1['labels']!=e2['labels'] or e1['regions']!=e2['regions'] or not set(changed)<=set(e1['regions']['cue']):
    append(results,dict(kind='exclusion',id=id,status='alignment_failure',changed=changed,lengths=[n,e2['n']]));continue
   with tempfile.TemporaryDirectory(prefix='padded_whole_',dir=d) as t:
    p1,h1=capture_prefix_states(r,e1,cuts,Path(t)/'h1');p2,h2=capture_prefix_states(r,e2,cuts,Path(t)/'h2')
    padded=lambda req,modes=(None,):score_hybrid_requests(r,req,args.increment_batch,modes,args.query_pad)
    bb=padded([('a',e1,*p1),('b',e2,*p2)]);base=[bb['a']['score'],bb['b']['score']]
    append(results,dict(kind='kv_capture',id=id,status='measured',endpoints=base,lp=[bb['a']['lp'],bb['b']['lp']],generated=[bb['a']['generated'],bb['b']['generated']],query_pad=args.query_pad,seconds=time.monotonic()-tic))
    # Direct teacher-forced native candidate states; no incremental padded queries.
    r.activation_dir=Path(t)/'candidate';st1,lp1=r.capture_candidates(e1,cuts);st2,lp2=r.capture_candidates(e2,cuts)
    native_err=max(err(bb['a'],lp1),err(bb['b'],lp2))
    append(results,dict(kind='padded_endpoint_candidate_control',id=id,status='measured' if native_err<=args.tol else 'failed',max_complete_candidate_lp_error=native_err))
    if native_err>args.tol:continue
    failures=False
    for cut in cuts:
     t0=time.monotonic();h1c=r.load_state(h1[cut]).cpu();h2c=r.load_state(h2[cut]).cpu()
     s1=r.splice_full_prompt(p1,p2,cut);s2=r.splice_full_prompt(p2,p1,cut)
     pp=padded([('a',e1,*s1),('b',e2,*s2)])
     controls=[]
     for label,e,hd,hs,own,other,st,st_d,lp,lp_d,sp in [
       ('a',e1,h2c,h1c,p1,p2,st1,st2,lp1,lp2,s1),('b',e2,h1c,h2c,p2,p1,st2,st1,lp2,lp1,s2)]:
      # Native direct full prehook prefix cache. If bitwise identical, splice exactly the same native cache.
      direct=r.causal_prefix(e,cut,hd,list(range(n)));kv=cache_verify(sp,direct)
      if kv['keys_bitwise'] and kv['values_bitwise'] and kv['first_logit_abs']==0:
       cache_ok=True;cache_err=0.;cache_gen=True
      else:
       ctl=padded([('direct',e,*direct)])['direct'];cache_err=err(pp[label],ctl['lp']);cache_gen=ctl['generated']==pp[label]['generated'];cache_ok=cache_err<=args.tol and cache_gen
      # Independent teacher-forced complete sequence scores incl all declared EOS.
      replay=r.evaluate(e,cut,st);identity=r.evaluate(e,cut,st,h=hs);empty=r.evaluate(e,cut,st,h=hd,mask=[]);full_control=r.evaluate(e,cut,st,full_source=st_d);prompt=r.evaluate(e,cut,st,h=hd)
      er=dict(replay=err(replay,lp),identity=err(identity,lp),empty=err(empty,lp),teacher_forced_full=err(full_control,lp_d),padded_prompt_vs_teacher_forced_prompt=err(pp[label],prompt['lp']))
      # Direct whole-context actual generated answer (no cache, no padded queries) at middle sentinel.
      gen_ok=None;gen=None
      if cut==cuts[len(cuts)//2]:
       gen,_=patched_recompute_generate(r,e,cut,hd,list(range(n)))
       gen_ok=gen==pp[label]['generated'][0]
      good=cache_ok and max(er.values())<=args.tol and (gen_ok is not False)
      controls.append(dict(direction=label,kv=kv,cache_candidate_lp_error=cache_err,cache_generation_exact=cache_gen,errors=er,direct_no_cache_generated=gen,direct_no_cache_generation_exact=gen_ok,padded_generated=pp[label]['generated'][0],passed=good))
     ok=all(z['passed'] for z in controls);failures|=not ok
     append(results,dict(kind='padded_whole_controls',id=id,cut=cut,status='measured' if ok else 'failed',directions=controls,query_pad=args.query_pad,seconds=time.monotonic()-t0))
     if not ok:break
    if failures:continue
    r.activation_dir=None
   # Actual reciprocal complete-answer score and normal EOS generated outputs for every layer.
   for i in range(0,len(pending),args.cut_chunk):
    chunk=pending[i:i+args.cut_chunk];t0=time.monotonic();req=[]
    for cut in chunk:
     s1=r.splice_full_prompt(p1,p2,cut);s2=r.splice_full_prompt(p2,p1,cut)
     assert all(s1[1].layers[j] is (p1[1].layers[j] if j<cut else p2[1].layers[j]) for j in range(L))
     assert all(s2[1].layers[j] is (p2[1].layers[j] if j<cut else p1[1].layers[j]) for j in range(L))
     req.extend([(f'{cut}:a',e1,*s1),(f'{cut}:b',e2,*s2)])
    pp=padded(req,(None,)+SEEDS if args.seeds else (None,));elapsed=time.monotonic()-t0
    for cut in chunk:
     q,z=pp[f'{cut}:a'],pp[f'{cut}:b'];append(results,dict(kind='scan',id=id,cut=cut,region='whole',status='measured',method='native_exact_KV_stitch_query_padded_continuation_actual_controls_passed',query_pad=args.query_pad,increment_batch=args.increment_batch,mask=list(range(n)),direct_control_cuts=cuts,endpoints=base,patched_scores=[q['score'],z['score']],effects=[q['score']-base[0],z['score']-base[1]],candidate_lp=[q['lp'],z['lp']],generated=[q['generated'][0],z['generated'][0]],seeded_generation=[q['generated'],z['generated']],shared_chunk_cuts=chunk,shared_chunk_seconds=elapsed,seconds=elapsed/len(chunk),counts=dict(r.counts)))
  except Exception as ex:
   traceback.print_exc();append(results,dict(kind='kv_scan',id=id,status='failed',error=repr(ex)));raise
if __name__=='__main__':main()

