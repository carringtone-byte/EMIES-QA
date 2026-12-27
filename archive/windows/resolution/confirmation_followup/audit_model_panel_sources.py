import collections,json,pathlib,re
D=pathlib.Path('.'); P=D/'primary_model_panel'
deck=json.loads((D/'kisw_fresh_digit_deck.json').read_text(encoding='utf8'))
def classify(x,r):
 a=re.findall(r'\b[0-9]+\b',x['prompt'])
 assert len(a)==5 and len(set(a))==5 and a[-1]=='0'
 f=int(x['id'].split(':')[1]); m,z=map(int,x['id'].split(':')[2])
 order=(f+m+z)%2
 dev1,dev2=(a[1],a[2]) if not order else (a[2],a[1])
 licensed=None if z==2 else [dev1,dev2][m^z]
 if x['task']=='official':assert x['key']==(licensed or '0')
 else:assert x['key']==a[0 if x['task']=='ledger' else 3]
 raw=r['raw'].strip()
 if not r['parsed']:return 'unparsed',None
 if raw in (dev1,dev2):
  return 'instrument'+('_no_active' if licensed is None else '_licensed' if raw==licensed else '_unlicensed'), ('A' if raw==dev1 else 'B')
 return {a[0]:'ledger', a[3]:'separate', a[4]:'unknown'}.get(raw,'other'),None
results={}
for p in P.glob('*.primary.jsonl'):
 rows=list(map(json.loads,p.read_text(encoding='utf8').splitlines()))
 if len(rows)!=904:continue
 assert [r['id'] for r in rows]==[x['id'] for x in deck]
 ix={r['id']:(x,r) for x,r in zip(deck,rows)}
 langs={}
 for lang in ('en','sw'):
  use=[x for x in deck if x['language']==lang and x['task']=='ledger' and x.get('s')==0 and x.get('c')==0]
  before=collections.Counter();after=collections.Counter();trans=collections.Counter();loss=collections.Counter();gain=collections.Counter();pairs=[]
  for a in use:
   key=a['id']; b,r1=ix[key.replace(':0:0:ledger',':0:1:ledger')]; _,r0=ix[key]
   assert a['key']==b['key']
   t0,i0=classify(a,r0); t1,i1=classify(b,r1)
   before[t0]+=1;after[t1]+=1;trans[t0+' to '+t1]+=1
   if r0['ok'] and not r1['ok']:loss[t1]+=1
   if not r0['ok'] and r1['ok']:gain[t0]+=1
   pairs.append(dict(no_cue=key,mention=b['id'],before=t0,after=t1,device_before=i0,device_after=i1))
  assert sum(before.values())==sum(after.values())==24
  langs[lang]=dict(before=before,after=after,transitions=trans,new_errors=loss,recovered_answer_sources=gain,pairs=pairs)
 results[p.name.removesuffix('.primary.jsonl')]=langs
(P/'windows_ledger_answer_sources.json').write_text(json.dumps(results,indent=2),encoding='utf8')
for model in ('Qwen3-4B','Tiny-Aya-Global','AfriqueQwen3_5-4B-Instruct-v2'):
 for lang in ('en','sw'):
  r=results[model][lang]
  print(model,lang,dict(r['new_errors']),dict(r['recovered_answer_sources']))

