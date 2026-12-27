import collections, hashlib,json,pathlib,re
D=pathlib.Path(__file__).parent
p=D/'kisw_fresh_digit_deck.json'
k=json.loads((D/'kisw_fresh_digit_lock.json').read_text())
assert hashlib.sha256(p.read_bytes()).hexdigest()==k['deck']
deck=json.loads(p.read_text(encoding='utf8'))
assert all(str(int(x['key']))==x['key'] for x in deck)
core=[x for x in deck if 's' in x]
structure=collections.defaultdict(list)
for x in core:
 l,f,w,s,c,t=x['id'].split(':')
 assert x['language']==l and x['family']==int(f) and x['s']==int(s) and x['c']==int(c) and x['task']==t
 assert len(w)==2 and int(w[0]) in range(2) and int(w[1]) in range(3)
 structure[(f,w,t)].append(x)
assert len(structure)==72
for (f,w,t),rows in structure.items():
 assert len(rows)==12
 assert set((x['language'],x['s'],x['c']) for x in rows)==set(__import__('itertools').product(('en','sw'),range(2),range(3)))
 vals={x['key'] for x in rows}
 assert len(vals)==1
 g=next(iter(vals)); assert (g=='0')==(t=='official' and w[1]=='2')
 for x in rows:
  digits=re.findall(r'\b[0-9]+\b',x['prompt'])
  assert len(digits)==5 and digits[-1]=='0' and len(set(digits))==5
  assert not set(digits)&{'21','57'}
  assert g in digits
  if t=='ledger': assert g==digits[0]
  if t=='separate': assert g==digits[3]
  if t=='official' and w[1]!='2':
   selected=int(w[0])^int(w[1])
   order=(int(f)+sum(map(int,w)))%2
   assert g==digits[1+(selected^order)]
print('Structured oracle and balanced matches verified for',len(core),'rows')

