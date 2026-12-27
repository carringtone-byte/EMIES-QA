
import json,pathlib as P,re,collections as C,itertools as I
D=P.Path(__file__).resolve().parent
PILOT=D.parent/'confirmatory_english_pilot'
def read(p):return json.loads(p.read_text(encoding='utf8'))
def rr(p):
 a=[json.loads(l) for l in p.read_text(encoding='utf8').splitlines() if l]
 assert len(a)==len({x['id'] for x in a})
 return {x['id']:x for x in a}
e=read(D/'aya_deck.json');s=read(D/'kiswahili_dev_deck.json')
assert len(e)==len(s)==452 and [x['id'] for x in e]==[x['id'] for x in s]
for x,y in zip(e,s):
 assert all(x[k]==y[k] for k in x if k not in {'prompt','gold'})
 assert y['gold']==('haijulikani' if x['gold']=='unknown' else x['gold'])
 assert y['prompt']!=x['prompt']
orig=rr(D/'matched_qwen3_english_reference.jsonl');sw=rr(D/'kiswahili_native.jsonl')
assert len(sw)==452 and [x['id'] for x in s]==list(sw)
def assess(x,y,word):
 p=re.fullmatch('([0-9]+|'+word+r')[.]?',y['raw'].strip(),re.I) if y['stop'] in ('eos','word') else None
 ans=p[1].lower() if p else None
 return dict(exact=ans==x['gold'],parsed=ans is not None,withheld=ans==word,stop=y['stop'])
E={x['id']:assess(x,orig[x['id']],'unknown') for x in e}
S={x['id']:assess(x,sw[x['id']],'haijulikani') for x in s}
def pack(rr):return dict(n=len(rr),exact=sum(x['exact'] for x in rr),parsed=sum(x['parsed'] for x in rr),withheld=sum(x['withheld'] for x in rr),stops=dict(C.Counter(x['stop'] for x in rr)))
tabs={}
for u,v,t in I.product(range(2),range(3),('official','ledger','separate')):
 ids=[x['id'] for x in e if x['stage']=='core' and (x['scope'],x['cue'],x['task'])==(u,v,t)]
 assert len(ids)==24
 tabs[f'{u}:{v}:{t}']={'en':pack([E[i] for i in ids]),'sw':pack([S[i] for i in ids]),'paired':dict(C.Counter(f"{int(E[i]['exact'])}{int(S[i]['exact'])}" for i in ids))}
qual={}
for t in ('source0','source1','ledger','separate','unknown'):
 ids=[x['id'] for x in e if x['stage']=='qualification' and x['task']==t]
 qual[t]={'en':pack([E[i] for i in ids]),'sw':pack([S[i] for i in ids])}
paired_scope={}
for lang,results in [('en',E),('sw',S)]:
 for cue,t in I.product(range(3),('official','ledger','separate')):
  xx=[x for x in e if x['stage']=='core' and (x['scope'],x['cue'],x['task'])==(0,cue,t)]
  p=[]
  for x in xx:
   a=x['id']
   b=f"{x['family']}:{x['world']}:1:{cue}:{t}"
   p.append(f"{int(results[a]['exact'])}{int(results[b]['exact'])}")
  paired_scope[f'{lang}:{cue}:{t}']=dict(C.Counter(p))
joint={};inactive={}
for lang,results in [('en',E),('sw',S)]:
 for a,b in I.product(range(2),range(3)):
  ids=[x for x in e if x['stage']=='core' and (x['scope'],x['cue'],x['task'])==(a,b,'official')]
  assert len(ids)==24
  j=sum(all(results[f"{x['family']}:{x['world']}:{a}:{b}:{t}"]['exact'] for t in ('official','ledger','separate')) for x in ids)
  joint[f'{lang}:{a}:{b}']=[j,len(ids)]
  uu=[results[x['id']] for x in ids if x['world'][-1]=='2']
  inactive[f'{lang}:{a}:{b}']=pack(uu)
out={'status':'Machine-authored draft Kiswahili; structural key parity only, no independent translation or gold adjudication.',
     'comparison_unit':'same checkpoint, matching world/question/arm IDs, separate output vocabularies',
     'entire':{'en':pack(list(E.values())),'sw':pack(list(S.values()))},'arms':tabs,'qualification':qual,'scope_paired':paired_scope,'joint':joint,'inactive_official':inactive}
(D/'bilingual_paired_summary.json').write_text(json.dumps(out,indent=2),encoding='utf8')
print(json.dumps(dict(entire=out['entire'],separate={k:v for k,v in tabs.items() if k.endswith(':separate')},qualification=qual,scope_paired=paired_scope)))

