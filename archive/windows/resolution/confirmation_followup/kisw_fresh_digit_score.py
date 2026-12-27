import json,collections,pathlib
D=pathlib.Path(__file__).parent
deck=json.loads((D/'kisw_fresh_digit_deck.json').read_text(encoding='utf8'))
raw=[json.loads(x) for x in (D/'kisw_fresh_digit_raw.jsonl').read_text(encoding='utf8').splitlines()]
assert len(raw) in (40,904)
assert [x['id'] for x in raw]==[x['id'] for x in deck[:len(raw)]]
rows=[]
for p,r in zip(deck,raw):
 ok=r['stop'] in ('eos','word') and r['raw'].strip()==p['key']
 assert ok==r['correct']
 rows.append(dict(p,ok=int(ok)))
summary={}
for lang in ('en','sw'):
 w=[r for r in rows if r['language']==lang]
 qual={t:{'correct':sum(r['ok'] for r in w if r['task']==t and 's' not in r),'n':sum(r['task']==t and 's' not in r for r in w)} for t in ('source0','source1','ledger','separate','unknown')}
 idx={(r['id'].split(':')[1],r['id'].split(':')[2],r['s'],r['c'],r['task']):r['ok'] for r in w if 's' in r}
 cells={}
 for s in range(2):
  for c in range(3):
   ix={(f,z,t):v for (f,z,a,b,t),v in idx.items() if (a,b)==(s,c)}
   worlds=sorted({(f,z) for f,z,t in ix})
   totals={t:sum(v for (f,z,task),v in ix.items() if task==t) for t in ('official','ledger','separate')}
   joint=sum(all(ix[f,z,t] for t in ('official','ledger','separate')) for f,z in worlds)
   cells[f'{s}:{c}']=dict(n=len(worlds),joint=joint,**totals)
 first={(f,z):v for (f,z,s,c,t),v in idx.items() if (s,c,t)==(0,0,'separate')}
 changes={}
 for s,c in ((0,1),(0,2),(1,0),(1,1),(1,2)):
  after={(f,z):v for (f,z,a,b,t),v in idx.items() if (a,b,t)==(s,c,'separate')}
  assert first.keys()==after.keys()
  changes[f'{s}:{c}']={'gains':sum(v>first[k] for k,v in after.items()),'losses':sum(v<first[k] for k,v in after.items())}
 summary[lang]={'qualification':qual,'cells':cells,'paired_separate_changes_vs_neutral':changes}
summary['n_outputs']=len(raw)
summary['note']='Exploratory, assistant-authored fresh scenarios; paired contrasts descriptive; no independent language validation; deterministic fixed checkpoint; digit-only interface is not native decoding.'
(D/'kisw_fresh_digit_cells.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
for lang in ('en','sw'):
 print(lang,summary[lang])

