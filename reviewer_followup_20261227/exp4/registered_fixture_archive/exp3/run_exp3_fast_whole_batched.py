"""Fast EXACT native full-prompt-state all-layer replay, Qwen3 full attention only.
Mathematical equivalence: pre-layer k full prompt swap induces recipient K/V below k,
donor K/V at/above k, donor first-token logits. Subsequent tokens use this hybrid cache.
Explicit native prehook and teacher-forced candidate controls at early/mid/late cuts.
All scientific rows retain complete generated outputs and all candidate+EOS scores.
"""
import argparse,hashlib,json,os,time,tempfile,traceback
from pathlib import Path
import torch
from native_runner import NativeRunner,SEEDS
from batch_hybrid_scores import score_hybrid_requests
from run_exp3_optimized import prep,quant_gate,write_json,load_rows,append,sha,ARMS

def err(x,y):return max(abs(x['lp'][v]-y['lp'][v]) for v in x['lp'])
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--model',required=True);p.add_argument('--deck',required=True);p.add_argument('--quant-reference',required=True);p.add_argument('--output',required=True)
 p.add_argument('--dtype',default='bfloat16');p.add_argument('--device',default='cpu');p.add_argument('--threads',type=int,default=6);p.add_argument('--candidate-batch',type=int,default=1);p.add_argument('--tol',type=float,default=.06)
 p.add_argument('--pair-scope',choices=['priority','all-aligned'],default='priority');p.add_argument('--limit',type=int,default=0);p.add_argument('--diagnostic-if-gate-fails',action='store_true')
 p.add_argument('--controls',default='0,18,35',help='Sentinel cuts for independent direct prehook and teacher-forced controls; set all to run all cuts')
 p.add_argument('--increment-batch',type=int,default=3);p.add_argument('--cut-chunk',type=int,default=3);p.add_argument('--seeds',action='store_true',help='five seeded generation draws for every layer in addition to primary greedy (costly)')
 args=p.parse_args();d=Path(args.output);results=d/'raw.jsonl';past=load_rows(results)
 deck=json.loads(Path(args.deck).read_text(encoding='utf8'));by={x['id']:x for x in deck}
 lock=json.loads((d/'lock.json').read_text())
 assert lock['deck_sha256']==sha(args.deck) and lock['quant_reference_sha256']==sha(args.quant_reference) and lock['model_config_sha256']==sha(Path(args.model)/'config.json') and lock['dtype']==args.dtype and lock['device']==args.device
 ledger=[x for x in deck if x['language']=='sw' and x['task']=='ledger' and x['arm'] in ARMS]
 gate=quant_gate(past,ledger)
 if not gate.get('gate_pass') and not args.diagnostic_if_gate_fails:
  raise SystemExit('Native gate absent or failed, do not interpret mechanistic results: '+json.dumps(gate))
 with (d/'implementation_versions.jsonl').open('a',encoding='utf8') as f:
  f.write(json.dumps(dict(implementation='native full prompt-state K/V stitch exact equivalence with checked continuation minibatch',run_sha=sha(__file__),runner_sha=sha(Path(__file__).with_name('native_runner.py')),args=vars(args)))+'\n')
 pairs=[]
 for a in ledger:
  if a['arm']!=ARMS[0]:continue
  b=by[a['id'].replace(ARMS[0],ARMS[1])]
  if a['tokens']!=b['tokens']:
   if not any(x['kind']=='exclusion' and x.get('id')==a['id'] for x in past):append(results,dict(kind='exclusion',id=a['id'],status='unaligned_GGUF_lengths',a=a['tokens'],b=b['tokens']))
   continue
  if args.pair_scope=='priority' and a['world'] not in ('01','11'):continue
  pairs.append((a,b))
 pairs.sort(key=lambda v:(v[0]['world'] not in ('01','11'),v[0]['family'],v[0]['world']))
 done={(x['kind'],x.get('id'),x.get('cut'),x.get('region')):x for x in past if x.get('status')=='measured'}
 r=NativeRunner(args.model,args.device,args.dtype,args.threads,args.candidate_batch)
 assert r.m.config.model_type=='qwen3' and all(z.attention_type=='full_attention' for z in r.layers)
 controls=list(range(len(r.layers))) if args.controls=='all' else [int(x) for x in args.controls.split(',')]
 assert min(controls)>=0 and max(controls)<len(r.layers)
 for a,b in pairs[:args.limit or None]:
  id=a['id'];pending=[x for x in range(len(r.layers)) if ('scan',id,x,'whole') not in done]
  if not pending:continue
  tic=time.monotonic()
  try:
   e1,e2=[prep(r,z) for z in (a,b)];n=e1['n'];changed=[i for i,(u,v) in enumerate(zip(e1['ids'],e2['ids'])) if u!=v]
   if n!=e2['n'] or e1['labels']!=e2['labels'] or e1['regions']!=e2['regions'] or not set(changed)<=set(e1['regions']['cue']):
    append(results,dict(kind='exclusion',id=id,status='alignment_failure',lengths=[n,e2['n']],changed=changed));continue
   p1,p2=r.causal_prefix(e1),r.causal_prefix(e2)
   base1=r.score_from_prefix(e1,*p1,(None,));base2=r.score_from_prefix(e2,*p2,(None,))
   base=[base1['score'],base2['score']]
   # Actual native independent sentinel controls, including all candidate continuations.
   # Capture first to verify native prefix cached score vs teacher-forced full sequence score.
   h1=r.capture_prompt(e1,controls);h2=r.capture_prompt(e2,controls)
   append(results,dict(kind='kv_capture',id=id,status='measured',seconds=time.monotonic()-tic,endpoints=base,lp=[base1['lp'],base2['lp']],generated=[base1['generated'],base2['generated']],gate=gate,diagnostic_only=not gate.get('gate_pass')))
   with tempfile.TemporaryDirectory(prefix='kv_controls_',dir=d) as tdir:
    r.activation_dir=Path(tdir);st1,lp1=r.capture_candidates(e1,controls);st2,lp2=r.capture_candidates(e2,controls)
    endpoint_errors=[err(base1,dict(lp=lp1)),err(base2,dict(lp=lp2))]
    if max(endpoint_errors)>args.tol:
     append(results,dict(kind='kv_controls',id=id,status='failed',reason='endpoint_cached_vs_teacher_forced',errors=endpoint_errors));continue
    fail=False
    for cut in controls:
     if ('kv_controls',id,cut,None) in done:continue
     t0=time.monotonic();qr=[]
     for e,other_e,own,donor,ta,tb,hs,hd,st,st_d,lp,lp_d in [
       (e1,e2,base1,base2,p1,p2,h1[cut],h2[cut],st1,st2,lp1,lp2),
       (e2,e1,base2,base1,p2,p1,h2[cut],h1[cut],st2,st1,lp2,lp1)]:
      # Full-prompt patched prefix and cache splice independent execution paths.
      sp=r.score_from_prefix(e,*r.splice_full_prompt(ta,tb,cut),(None,))
      direct=r.causal_score(e,cut,hd,list(range(n)),(None,))
      identity=r.causal_score(e,cut,hs,list(range(n)),(None,))
      empty=r.causal_score(e,cut,hd,[],(None,))
      tf=r.evaluate(e,cut,st,full_source=st_d)
      # Teacher-forced prompt-only swap is distinct from teacher-forced all-position control.
      tf_prompt=r.evaluate(e,cut,st,h=hd)
      re=dict(splice_vs_prehook=err(sp,direct),splice_vs_teacher_forced_prompt=err(sp,tf_prompt),identity=err(identity,own),empty=err(empty,own),teacher_forced_full=max(abs(tf['lp'][v]-lp_d[v]) for v in lp_d))
      generation_ok=sp['generated']==direct['generated'] and identity['generated']==own['generated'] and empty['generated']==own['generated']
      qr.append(dict(errors=re,generated_exact=generation_ok,passed=max(re.values())<=args.tol and generation_ok,splice_gen=sp['generated'],direct_gen=direct['generated'],identity_gen=identity['generated'],empty_gen=empty['generated']))
     good=all(u['passed'] for u in qr);fail=fail or not good
     append(results,dict(kind='kv_controls',id=id,cut=cut,status='measured' if good else 'failed',directions=qr,seconds=time.monotonic()-t0))
     if not good:break
    if fail:continue
    r.activation_dir=None
   # Actual independent candidate minibatch control on this pair; fall back
   # to exact singleton continuation if BF16 batched kernels change results.
   effective=args.increment_batch
   if effective>1:
    ck=controls[len(controls)//2];tt=time.monotonic()
    control_requests=[('a',e1,*r.splice_full_prompt(p1,p2,ck)),('b',e2,*r.splice_full_prompt(p2,p1,ck))]
    bb=score_hybrid_requests(r,control_requests,effective,(None,))
    ss={k:r.score_from_prefix(e,z,c,(None,)) for k,e,z,c in control_requests}
    b_err=max(err(bb[k],ss[k]) for k in ss);g_ok=all(bb[k]['generated']==ss[k]['generated'] for k in ss)
    b_ok=b_err<=args.tol and g_ok
    append(results,dict(kind='kv_batch_control',id=id,cut=ck,status='measured' if b_ok else 'failed',max_candidate_lp_error=b_err,generated_exact=g_ok,batch=args.increment_batch,fallback_singleton=not b_ok,seconds=time.monotonic()-tt))
    if not b_ok:effective=1
   # Every full prompt swap at all layers, exact native future-token continuation.
   # Group several cuts to amortize actual model weight reads. Cache entries remain row-distinct.
   for j in range(0,len(pending),args.cut_chunk):
    chunk=pending[j:j+args.cut_chunk];t0=time.monotonic();req=[]
    for cut in chunk:
     sp1=r.splice_full_prompt(p1,p2,cut);sp2=r.splice_full_prompt(p2,p1,cut)
     assert all(sp1[1].layers[z] is (p1[1].layers[z] if z<cut else p2[1].layers[z]) for z in range(len(r.layers)))
     assert all(sp2[1].layers[z] is (p2[1].layers[z] if z<cut else p1[1].layers[z]) for z in range(len(r.layers)))
     req.extend([(f'{cut}:a',e1,*sp1),(f'{cut}:b',e2,*sp2)])
    modes=(None,)+SEEDS if args.seeds else (None,)
    ss=score_hybrid_requests(r,req,effective,modes) if effective>1 else {k:r.score_from_prefix(e,z,c,modes) for k,e,z,c in req}
    elapsed=time.monotonic()-t0
    for cut in chunk:
     q1=ss[f'{cut}:a'];q2=ss[f'{cut}:b']
     append(results,dict(kind='scan',id=id,cut=cut,region='whole',status='measured',method='native_KV_stitch_exact_full_prompt_equivalence',direct_controls_cuts=controls,mask=list(range(n)),endpoints=base,patched_scores=[q1['score'],q2['score']],effects=[q1['score']-base[0],q2['score']-base[1]],candidate_lp=[q1['lp'],q2['lp']],generated=[q1['generated'][0],q2['generated'][0]],seeded_generation=[q1['generated'],q2['generated']],increment_batch=effective,shared_chunk_cuts=chunk,shared_chunk_seconds=elapsed,seconds=elapsed/len(chunk),counts=dict(r.counts)))
  except Exception as ex:
   traceback.print_exc();append(results,dict(kind='kv_scan',id=id,status='failed',error=repr(ex)));raise
if __name__=='__main__':main()

