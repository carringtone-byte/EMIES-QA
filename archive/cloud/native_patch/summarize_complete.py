from pathlib import Path
from collections import Counter,defaultdict
from statistics import mean
import json,sys
out={}
for path in sorted(Path('.').glob('*_grid.jsonl')):
 z=list(map(json.loads,path.read_text().splitlines()))
 if not z:continue
 acc=defaultdict(list); exclude=Counter()
 for r in z:
  exclude[','.join([r['lang'],r['split'],r['status']])]+=1
  for d in r.get('replays',[]):
   for name,v in d['results'].items():
    acc[r['lang'],r['split'],name,r['family']].append(v['error'])
 fam=defaultdict(list)
 for (l,s,n,f),pts in acc.items():fam[l,s,n].append(mean(pts))
 out[path.stem]=dict(n_pairs=len(z),coverage=exclude,family_macro_reciprocal_abs_error={','.join(k):dict(mean=mean(v),n_families=len(v)) for k,v in fam.items()},max_absolute_closure=max((d['absolute_closure'] for r in z for d in r.get('replays',[])),default=None),max_control_abs_error=max((max(abs(d['identity']-r['score'][d['direction']]),abs(d['full']-d['full_expected'])) for r in z for d in r.get('replays',[])),default=None),max_suffix_parity=max((max(d.get('suffix_parity',{}).values(),default=0) for r in z for d in r.get('replays',[])),default=None))
print(json.dumps(out,indent=2))
