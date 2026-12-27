import pathlib,sys,json,collections,hashlib,re,math,statistics
D=pathlib.Path(__file__).parent
p=D/'data'/'kisw_fresh_digit_deck.json'
Deck={r['id']:r for r in json.loads(p.read_text())}
assert len(Deck)==904
assert hashlib.sha256(p.read_bytes()).hexdigest()=='a5f13f4febc0c9cb1a0d8c8f2bb426f20ab310c471d7ec463fd8377a930ee925'
manifest={}
for name in sys.argv[1:] or ('KW5','MORENA','Crane'):
 rpath=D/f'{name}_raw_combined.jsonl'
 if not rpath.exists():rpath=D/f'{name}_raw.jsonl'
 if not rpath.exists(): continue
 rows=collections.defaultdict(dict)
 for line in rpath.open():
  raw=json.loads(line);rid=raw['id'];mode=str(raw['mode'])
  assert rid in Deck and rid not in rows[mode]
  assert re.fullmatch('[0-9]{1,2}',raw['raw']) and raw['stop']=='eos' and raw['parsed']
  assert raw['correct']==int(raw['raw']==Deck[rid]['key'])
  rows[mode][rid]=raw['raw']
 assert set(rows)=={'greedy','17','29','43','71','101'}
 assert all(set(v)==set(rows['greedy']) for v in rows.values())
 def score(values,lang):
  controls=collections.defaultdict(lambda:[0,0])
  data=collections.defaultdict(dict)
  for rid, p in Deck.items():
   if rid not in values or p['language']!=lang:continue
   ok=int(values[rid]==p['key'])
   if 's' not in p:
    q=controls[p['task']];q[0]+=ok;q[1]+=1
   else:data[p['s'],p['c']][tuple(rid.split(':')[1:3]),p['task']]=ok
  status=sum(c[0] for c in controls.values())>=18 and min(c[0] for c in controls.values())>=3 and sum(c[1] for c in controls.values())==20
  adv=[]
  for a in ((0,1),(1,1),(0,2),(1,2)):
   if a not in data or (a[0],0) not in data:continue
   old=data[a[0],0];nxt=data[a]
   for t in ('official','ledger','separate'):
    keys={k for k in old.keys()&nxt.keys() if k[1]==t}
    delta=[nxt[k]-old[k] for k in keys]
    adv.append(dict(scope=a[0],cue=a[1],task=t,paired_worlds=len(keys),gain=delta.count(1),loss=delta.count(-1),correct_before=sum(old[k] for k in keys),correct_after=sum(nxt[k] for k in keys)))
  return dict(controls=controls,qualifies=status,paired=adv)
 out=dict(rows_per_mode=len(rows['greedy']),modes={m:{lang:score(v,lang) for lang in ('en','sw')} for m,v in rows.items()})
 if len(rows['greedy'])==904:
  for m,lan in out['modes'].items():
   for l,v in lan.items():assert len(v['paired'])==12 and all(a['paired_worlds']==24 for a in v['paired'])
  def impacts(l,t):
   return [(find(out['modes'][str(m)][l]['paired'],0,1,t)['gain']-find(out['modes'][str(m)][l]['paired'],0,1,t)['loss'])/24 for m in [17,29,43,71,101]]
  def find(ps,s,c,t):return next(a for a in ps if (a['scope'],a['cue'],a['task'])==(s,c,t))
  out['sampled_decoding_deltas']={}
  for l in ('en','sw'):
   vals=impacts(l,'ledger')
   out['sampled_decoding_deltas'][l]=dict(paired_neutral_scope_ledger_delta_per_seed=vals,mean=statistics.mean(vals),sd=statistics.stdev(vals))
 manifest[name]=out
(D/'cloud_independent_scores.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
for name,out in manifest.items():
 print(name,'row count',out['rows_per_mode'])
 for lang,row in out['modes']['greedy'].items():
  print(lang,row['controls'],row['qualifies'], next((p for p in row['paired'] if p['scope']==0 and p['cue']==1 and p['task']=='ledger'),None))

