"""Re-score exact GGUF sparse reciprocal effects, separate from signed conductance."""
import glob,json,statistics,collections
from pathlib import Path
p=Path('signed_panel_results')
out={}
for model in ['Qwen3-4B','AfriqueQwen3_5-4B-Instruct-v2']:
 rows=[]
 for suff in (('gguf-midcut-recovered.jsonl','gguf-midcut-repair.jsonl') if (p/f'{model}.gguf-midcut-recovered.jsonl').exists() else ('gguf-midcut.jsonl','gguf-midcut-tail.jsonl')):
  f=p/f'{model}.{suff}'
  if not f.exists() or not f.stat().st_size:continue
  rows += [json.loads(line) for line in f.read_text(encoding='utf8').splitlines()]
 assert len({r['id'] for r in rows})==len(rows)
 report={}
 for lang in ('en','sw'):
  for split in ('development','heldout'):
   r=[r for r in rows if r['lang']==lang and ('development' if r['family']<2 else 'heldout')==split]
   passr=[r for r in r if r.get('full_identity_pass')]
   scores=collections.defaultdict(list)
   for x in passr:
    A,B=x['endpoint']; delta=B-A
    for method, v in x['patches'].items():
     F,R=v['margin'];scores[method].append({
      'fwd_shift':F-A,'reverse_shift':R-B,'error':(abs(F-B)+abs(R-A))/2,
      'reciprocal_correct_sign':(F-A)*delta>0 and (R-B)*delta<0,'n':v['n']})
   report[f'{lang}_{split}']={'tested':len(r),'expected':4,'statuses':dict(collections.Counter(x['status']for x in r)),'gates_pass':len(passr),
     'endpoint_shifts':[x['endpoint'][1]-x['endpoint'][0] for x in passr],
     'methods':{m:dict(mean_abs_error=statistics.mean(x['error'] for x in z),mean_forward=statistics.mean(x['fwd_shift']for x in z),
      mean_reverse=statistics.mean(x['reverse_shift']for x in z),both_direction_expected_sign=sum(x['reciprocal_correct_sign']for x in z),size=[x['n']for x in z]) for m,z in scores.items()}}
 out[model]=report
(p/'gguf_patch_summary.json').write_text(json.dumps(out,indent=2),encoding='utf8')
print(json.dumps(out,indent=2))
