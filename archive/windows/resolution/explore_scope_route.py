"""Exploratory, not part of the frozen primary scoring."""
from pathlib import Path
import collections,itertools,json,re
p=Path(__file__).resolve().parent
d=json.loads((p/'scope_route_deck.json').read_text())
raw=list(map(json.loads,(p/'scope_route_raw.jsonl').read_text().splitlines()))
assert [a['id'] for a in d]==[a['id'] for a in raw]
by={}
for a,b in zip(d,raw):
 m=re.fullmatch(r'([0-9]+|unknown)[.]?',b['raw'].strip(),re.I)
 a['answer']=m[1].lower() if m and b['stop'] in ('eos','word') else None
 a['ok']=a['answer']==a['gold']
 by[a['id']]=a
D={}
for t in ('stock','routed'):
 xs=[x for x in d if x['selector']<2 and x['task']==t]
 sel=lambda f,m,o,s:by[f'{f}:{m}:{o}:{s}:{t}']
 groups={
 'selector':[[sel(f,m,o,s) for s in range(2)] for f,m,o in itertools.product(range(8),range(2),range(2))],
 'mapping':[[sel(f,m,o,s) for m in range(2)] for f,o,s in itertools.product(range(8),range(2),range(2))],
 'order':[[sel(f,m,o,s) for o in range(2)] for f,m,s in itertools.product(range(8),range(2),range(2))]
 }
 D[t]={'paired':{},'position':{},'active_matched_to_routed':{}}
 for k,v in groups.items():
  D[t]['paired'][k]=dict(exact_both=sum(all(a['ok'] for a in v2) for v2 in v),both_observed=sum(all(a['answer'] is not None for a in v2) for v2 in v),
      equal_answer_both_observed=sum(a['answer']==b['answer'] is not None for a,b in v),n=len(v))
 v=[x for x in xs if x['answer'] in x['devices']]
 D[t]['position']=dict(device_answers=len(v),first=sum(x['answer']==x['devices'][x['order']] for x in v),last=sum(x['answer']==x['devices'][1-x['order']] for x in v))
pairs=[(x,by[x['id'].replace(':stock',':routed')]) for x in d if x['selector']<2 and x['task']=='stock']
D['stock_vs_routed_order_matched']=dict(n=len(pairs),paired_parseable=sum(a['answer'] is not None and b['answer'] is not None for a,b in pairs),cell_counts={f'stock_{int(a)}_routed_{int(b)}':n for (a,b),n in collections.Counter((x['ok'],y['ok']) for x,y in pairs).items()})
out=p/'scope_route_exploratory.json';out.write_text(json.dumps(D,indent=2)+'\n')
print(out.read_text())

