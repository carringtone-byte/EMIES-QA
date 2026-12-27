from pathlib import Path
from collections import defaultdict
import json,math
p=Path('primary_model_panel')
deck=json.loads(Path('kisw_fresh_digit_deck.json').read_text(encoding='utf-8'))
ids=[x['id'] for x in deck]
by_model={}
for f in p.glob('*.primary.jsonl'):
 rows=list(map(json.loads,f.read_text(encoding='utf-8').splitlines()))
 if len(rows)!=len(deck):continue
 assert ids==[r['id'] for r in rows]
 assert all(r['ok']==int(r['parsed'] and r['raw'].strip()==q['key']) for q,r in zip(deck,rows))
 idx={r['id']:r for r in rows}
 models={}
 for lang in ('en','sw'):
  qq=[d for d in deck if d['id'].startswith(lang+':') and ':0:0:' in d['id'] and d.get('s')==0 and d.get('c')==0]
  assert len(qq)==72
  metrics={}
  for task in ('official','ledger','separate'):
   by_f=defaultdict(list)
   transitions=[]
   for q in qq:
    if q['task']!=task:continue
    alt=q['id'].replace(':0:0:',':0:1:')
    assert idx[alt]['id']!=q['id']
    a,b=idx[q['id']]['ok'],idx[alt]['ok']
    by_f[q['family']].append(b-a)
    transitions.append((q['id'],a,b))
   assert sorted(map(len,by_f.values()))==[6]*4 and len(transitions)==24
   pooled=sum(b-a for k,a,b in transitions)
   metrics[task]={'by_family':{f:{'gains':v.count(1),'losses':v.count(-1),'n':6} for f,v in sorted(by_f.items())},
                  'leave_one_family_out_pp':{f:round(100*(pooled-sum(v))/18,3) for f,v in sorted(by_f.items())},
                  'gains':sum(b>a for k,a,b in transitions),'losses':sum(b<a for k,a,b in transitions),
                  'worlds':transitions,'note':'Fixed-deck count; drop-one-family sensitivity is not a population confidence interval.'}
  models[lang]=metrics
 by_model[f.name.removesuffix('.primary.jsonl')]=models
(p/'windows_primary_paired_family_audit.json').write_text(json.dumps(by_model,indent=2),encoding='utf-8')
print('Completed and independently joined:',list(by_model))

