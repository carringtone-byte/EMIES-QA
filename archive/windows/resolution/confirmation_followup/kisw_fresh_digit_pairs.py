import collections,json,pathlib,statistics
D=pathlib.Path(__file__).parent
d={p['id']:p for p in json.loads((D/'kisw_fresh_digit_deck.json').read_text(encoding='utf8'))}
r=[json.loads(s) for s in (D/'kisw_fresh_digit_raw.jsonl').read_text(encoding='utf8').splitlines()]
assert len(r)==len(d)==904
paired=collections.defaultdict(dict)
for y in r:
 p=d[y['id']]
 if 's' in p:paired[p['id'].split(':',1)[1]][p['language']]=int(y['correct'])
assert len(paired)==432 and all(set(p)=={'en','sw'} for p in paired.values())
lang_dis=collections.defaultdict(collections.Counter)
for k,v in paired.items():
 f,z,s,c,t=k.split(':')
 lang_dis[f'{s}:{c}:{t}'][f'EN{v["en"]}:SW{v["sw"]}']+=1
family=[]
for f in range(4):
 row={'family':f}
 for lang in ('en','sw'):
  row[lang]={}
  for s,c in ((0,0),(0,1),(0,2),(1,0),(1,1),(1,2)):
   items=[v[lang] for k,v in paired.items() if k.startswith(str(f)+':') and k.endswith(f':{s}:{c}:separate')]
   assert len(items)==6
   row[lang][f'{s}:{c}']=sum(items)
 family.append(row)
out=dict(paired_language_descriptive=lang_dis,by_family_separate=family,stop_counts=collections.Counter(y['stop'] for y in r))
(D/'kisw_fresh_digit_pair_diagnostics.json').write_text(json.dumps(out,indent=2),encoding='utf8')
print(json.dumps(out,indent=2))

