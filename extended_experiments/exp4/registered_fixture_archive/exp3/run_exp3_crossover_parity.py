"""Native optional whitespace × lexical crossover parity, exact frozen render.
Reuse already measured identical native prompt SHA only; no synthetic output.
Do not interpret unequal token-length whitespace pairs as exact position swaps.
"""
from pathlib import Path
import argparse,json,time,collections,hashlib
from native_runner import NativeRunner,SEEDS
from run_exp3_optimized import sha,prep,load_rows,append,write_json
ARMS=('original_none','original_mention','neutral_paraphrase')
def normalized(row):
 r=dict(row)
 r['cue']=r['cue'].rstrip()+' '*r['spaces']
 r['body_after_cue']=r['body_after_cue'].lstrip()
 assert r['prompt']==r['body_before_cue']+r['cue']+r['body_after_cue']
 assert hashlib.sha256(r['rendered'].encode('utf8')).hexdigest()==r['render_sha']
 return r
def summary(rows):
 latest={r['id']:r for r in rows if r.get('status')=='measured'}
 cells={}
 for arm in ARMS:
  for sp in (1,2):
   q=[r for r in latest.values() if r['arm']==arm and r['spaces']==sp]
   if not q:continue
   n=len(q);g=sum(x['native'][0]['correct'] for x in q);v=sum(x['quant_correct'] for x in q)
   seeds={str(s):dict(n=sum(len(x['native'])>i for x in q),correct=sum(x['native'][i]['correct'] for x in q if len(x['native'])>i)) for i,s in enumerate(SEEDS,1)}
   cells[f'{arm}:{sp}']=dict(n=n,native_greedy=g,quant_greedy=v,seed_correct=seeds,exact_agreement=sum(x['native'][0]['raw'].strip()==x['quant_raw'].strip() and x['native'][0]['parsed'] for x in q),reused_identical_render=sum(x['origin']=='reused_exact_render' for x in q))
 contrasts=[]
 for a,b in [(('original_none',1),('original_mention',1)),(('original_none',2),('original_mention',2)),*((arm_1,arm_2) for arm in ARMS for arm_1,arm_2 in [((arm,1),(arm,2))])]:
  matched=[]
  for u,v in [(x,y) for x in latest.values() for y in latest.values() if x['family']==y['family'] and x['world']==y['world'] and (x['arm'],x['spaces'])==a and (y['arm'],y['spaces'])==b]:
   matched.append((u,v))
  if matched:
   n=len(matched);diff=sum(v['native'][0]['correct']-u['native'][0]['correct'] for u,v in matched)/n;qd=sum(v['quant_correct']-u['quant_correct'] for u,v in matched)/n
   contrasts.append(dict(a=a,b=b,n=n,native_delta=diff,quant_delta=qd,complete=n==24,aligned_render_lengths=sum(u['tokens']==v['tokens'] for u,v in matched),family_effects={str(f):dict(n=sum(u['family']==f for u,v in matched),delta=sum(v['native'][0]['correct']-u['native'][0]['correct'] for u,v in matched if u['family']==f)) for f in range(4)}))
 return dict(rows=len(latest),cells=cells,contrasts=contrasts,native_reuse='Only bit-identical prior renderer hashes from same native checkpoint and locked runtime reused; not new observations.')
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--model',required=True);p.add_argument('--deck',required=True);p.add_argument('--quant-raw',required=True);p.add_argument('--original-output',required=True);p.add_argument('--output',required=True)
 p.add_argument('--dtype',default='bfloat16');p.add_argument('--device',default='cpu');p.add_argument('--threads',type=int,default=6);p.add_argument('--batch-size',type=int,default=1);p.add_argument('--memo-cache',type=int,default=2);p.add_argument('--greedy-only',action='store_true');p.add_argument('--include-neutral',action='store_true');p.add_argument('--limit',type=int,default=0)
 args=p.parse_args();d=Path(args.output);d.mkdir(parents=True,exist_ok=True);out=d/'native_crossover.jsonl';past=load_rows(out)
 org=Path(args.original_output);lock=json.loads((org/'lock.json').read_text())
 assert lock['model_config_sha256']==sha(Path(args.model)/'config.json') and lock['dtype']==args.dtype and lock['device']==args.device
 rows=[normalized(x) for x in json.loads(Path(args.deck).read_text(encoding='utf8')) if x['task']=='ledger' and (args.include_neutral or x['arm']!='neutral_paraphrase')]
 assert len(rows)==(144 if args.include_neutral else 96)
 refs={x['id']:x for x in load_rows(args.quant_raw) if x['mode']=='greedy'}
 assert all(x['id'] in refs and x['render_sha']==refs[x['id']]['render_sha'] for x in rows)
 prev={x['render_sha']:x for x in load_rows(org/'raw.jsonl') if x['kind']=='parity' and x.get('status')=='measured' and (args.greedy_only or len(x['native'])==6)}
 done={x['id'] for x in past if x['status']=='measured' and (args.greedy_only or len(x['native'])==6)}
 prot=dict(model_config_sha256=lock['model_config_sha256'],crossover_deck_sha256=sha(args.deck),quant_raw_sha256=sha(args.quant_raw),original_lock=lock,args=vars(args),implementation_sha=sha(__file__),runner_sha=sha(Path(__file__).with_name('native_runner.py')))
 with (d/'protocol_runs.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(prot)+'\n')
 def record(row,outs,origin,seconds=0,extra=None):
  q=dict(kind='crossover_parity',id=row['id'],arm=row['arm'],spaces=row['spaces'],family=row['family'],world=row['world'],gold=row['key'],native=outs,quant_raw=refs[row['id']]['raw'],quant_correct=bool(refs[row['id']]['ok']),render_sha=row['render_sha'],tokens=row['tokens'],origin=origin,status='measured',seconds=seconds)
  if extra:q.update(extra)
  append(out,q);past.append(q);write_json(d/'summary.json',summary(past))
 todo=[]
 for row in rows:
  if row['id'] in done:continue
  if row['render_sha'] in prev:
   x=prev[row['render_sha']];assert x['tokens']==row['tokens'] and x['gold']==row['key']
   record(row,x['native'],'reused_exact_render',0,dict(original_native_id=x['id']))
  else:todo.append(row)
 if not todo:return
 # Prioritize lexical matched families (family3), then others independent of native outcomes.
 todo.sort(key=lambda x:(x['family']!=3,x['family'],x['world'],x['arm'],x['spaces']));todo=todo[:args.limit or None]
 groups=collections.defaultdict(list)
 for i,x in enumerate(todo):groups[x['tokens']].append((i,x))
 batches=sorted([v[j:j+args.batch_size] for v in groups.values() for j in range(0,len(v),args.batch_size)],key=lambda v:v[0][0])
 r=NativeRunner(args.model,args.device,args.dtype,args.threads)
 for ib,batch in enumerate(batches):
  q=[row for _,row in batch];e=[prep(r,x) for x in q];tic=time.monotonic();print('CROSSOVER PREFILL START',ib,len(q),e[0]['n'],flush=True)
  pr=r.causal_prefix_batch(e) if len(q)>1 else [r.causal_prefix(e[0])]
  dt=time.monotonic()-tic
  for j,(row,x,cache) in enumerate(zip(q,e,pr)):
   t0=time.monotonic();z=r.generate_from_prefix_memo(x,*cache,seeds=(None,) if args.greedy_only else (None,)+SEEDS,memo_cache=args.memo_cache)
   extra=dict(batch_size=len(q),prefill_shared_seconds=dt)
   if ib==0 and j==0:
    alt=r.generate(x);extra['native_singleton_control']=alt
    if alt['raw']!=z[0]['raw'] or alt['terminated']!=z[0]['terminated']:
     append(out,dict(kind='crossover_parity',id=row['id'],status='batch_parity_failed',native=z,singleton=alt));raise SystemExit('actual native singleton control failed')
   record(row,z,'new_native_inference',dt/len(q)+time.monotonic()-t0,extra)
if __name__=='__main__':main()

