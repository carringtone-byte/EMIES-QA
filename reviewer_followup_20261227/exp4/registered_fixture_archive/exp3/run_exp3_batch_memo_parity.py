"""Optional same-length prompt prefill minibatches and memoized exact independent draws.
Batched actual Qwen3 kernel may have roundoff; check native single-row first.
Preserve previous parity records and lock, append all actual outputs.
"""
from pathlib import Path
import argparse,json,time,traceback,collections
import torch
from native_runner import NativeRunner,SEEDS
from batch_memo_generation import batch_memo_generate
from run_exp3_optimized import prep,quant_gate,write_json,load_rows,append,sha,ARMS
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--model',required=True);p.add_argument('--deck',required=True);p.add_argument('--quant-reference',required=True);p.add_argument('--output',required=True)
 p.add_argument('--dtype',default='bfloat16');p.add_argument('--device',default='cpu');p.add_argument('--threads',type=int,default=6);p.add_argument('--batch-size',type=int,default=2);p.add_argument('--memo-cache',type=int,default=2)
 p.add_argument('--increment-batch',type=int,default=3);p.add_argument('--greedy-only',action='store_true');p.add_argument('--parity-tasks',default='ledger');p.add_argument('--limit',type=int,default=0)
 p.add_argument('--sentinels',type=int,default=2,help='Actual singleton-greedy preference cross checks for first batch, before committing results')
 args=p.parse_args();d=Path(args.output);results=d/'raw.jsonl';past=load_rows(results)
 deck=json.loads(Path(args.deck).read_text(encoding='utf8'));refs=json.loads(Path(args.quant_reference).read_text(encoding='utf8'))
 lock=json.loads((d/'lock.json').read_text())
 assert lock['deck_sha256']==sha(args.deck) and lock['quant_reference_sha256']==sha(args.quant_reference) and lock['model_config_sha256']==sha(Path(args.model)/'config.json') and lock['dtype']==args.dtype and lock['device']==args.device
 ledger=sorted([x for x in deck if x['language']=='sw' and x['task']=='ledger' and x['arm'] in ARMS],key=lambda x:(x['family'],x['world'],x['arm']))
 tasks=args.parity_tasks.split(',');intended=sorted([x for x in deck if x['language']=='sw' and x['task'] in tasks and x['arm'] in ARMS],key=lambda x:(x['task']!='ledger',x['family'],x['world'],x['arm'],x['task']))
 done={z['id'] for z in past if z['kind']=='parity' and z.get('status')=='measured' and (args.greedy_only or len(z['native'])==6)}
 todo=[x for x in intended if x['id'] not in done];todo=todo[:args.limit or None]
 with (d/'implementation_versions.jsonl').open('a',encoding='utf8') as f:
  f.write(json.dumps(dict(implementation='unpadded equal-length native prompt minibatch + deduplicated generated-prefix native batched continuation',run_sha=sha(__file__),runner_sha=sha(Path(__file__).with_name('native_runner.py')),args=vars(args)))+'\n')
 groups=collections.defaultdict(list)
 for i,row in enumerate(todo):groups[row['tokens']].append((i,row))
 batches=sorted([group[i:i+args.batch_size] for group in groups.values() for i in range(0,len(group),args.batch_size)],key=lambda z:z[0][0])
 r=NativeRunner(args.model,args.device,args.dtype,args.threads)
 print('BATCH PARITY jobs',len(todo),'batches',len(batches),'size',args.batch_size,'modes',1 if args.greedy_only else 6,flush=True)
 modes=(None,) if args.greedy_only else (None,)+SEEDS
 for bi,batch in enumerate(batches):
  tic=time.monotonic();items=[x for _,x in batch]
  es=[prep(r,x) for x in items]
  print('PREFILL START',bi,len(items),es[0]['n'],flush=True)
  pre=r.causal_prefix_batch(es) if len(es)>1 else [r.causal_prefix(es[0])]
  pretime=time.monotonic()-tic
  print('PREFILL DONE',bi,len(items),'seconds',round(pretime,2),flush=True)
  t1=time.monotonic();generated=batch_memo_generate(r,es,pre,modes,batch=args.increment_batch,verbose=True);gentime=time.monotonic()-t1
  print('BATCH GENERATION DONE',bi,'seconds',round(gentime,2),flush=True)
  for ii,(row,e,outs) in enumerate(zip(items,es,generated)):
   t0=time.monotonic()
   rr=refs[row['id']];assert rr['render_sha']==e['prompt_sha']
   q=dict(kind='parity',id=row['id'],family=row['family'],world=row['world'],arm=row['arm'],task=row['task'],gold=row['key'],native=outs,quant_raw=rr['raw'],quant_correct=bool(rr['ok']),quant_stop=rr['stop'],render_sha=e['prompt_sha'],tokens=e['n'],status='measured',batch_size=len(items),batch_shared_prefill_seconds=pretime,seconds=(gentime+pretime)/len(items),batch_shared_generation_seconds=gentime,increment_batch=args.increment_batch,increment_counts=dict(r.counts))
   if bi==0 and ii<args.sentinels:
    tent=dict(q,status='pending_singleton_control');append(results,tent)
    print('SINGLETON CONTROL START',row['id'],flush=True)
    # Actual same native runtime singleton model.generate control.
    alt=r.generate(e)
    q['generation_crosscheck']=alt
    q['singleton_control_pass']=alt['raw']==outs[0]['raw'] and alt['terminated']==outs[0]['terminated']
    if not q['singleton_control_pass']:
     q['status']='batch_parity_failed';append(results,q)
     raise SystemExit('Batch greedy numerical parity failed; use same-row singleton path')
   append(results,q);past.append(q)
   write_json(d/'parity_summary.json',quant_gate(past,ledger))
  # release group’s cache before next batch
  del pre
if __name__=='__main__':main()

