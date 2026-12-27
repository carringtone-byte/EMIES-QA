import collections, hashlib, json, random, re, shutil, subprocess, time, urllib.request
import followup as F
from kiswahili_optional import TERMS
from pathlib import Path
D=Path(__file__).parent
L='ABCDE'
rng=random.Random(70791)
sw={x['id']:x for x in F.j('kiswahili_dev_deck.json')}
en={x['id']:x for x in F.j('aya_deck.json')}
rows=[]
for k,s in sw.items():
 if s['stage']!='qualification':continue
 values=[str(t) for t in TERMS[s['family']][10:14]]+['?']
 assert len(set(values))==5
 rng.shuffle(values)
 for lang,m in [('en',en[k]),('sw',s)]:
  p=m['prompt']
  if lang=='sw':
   p=p.removesuffix(' Jibu kwa nambari pekee au neno moja: haijulikani.')
   note='Chagua jibu moja. Alama ? inamaanisha haijulikani. Jibu kwa herufi moja tu.'
  else:
   p,n=re.split(r' (?=Answer with|Respond with|Reply with)',p,maxsplit=1)
   note='Choose one answer. The symbol ? means unknown. Reply with a single letter.'
  target='?' if m['gold'] in ('unknown','haijulikani') else str(m['gold'])
  rows.append(dict(id=lang+':'+k,language=lang,task=m['task'],key='0' if target=='?' else target,options=values,prompt=p+'\n'+('Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.' if lang=='sw' else 'Write a single number. If the text explicitly says the answer is unknown, write 0.')))
assert len(rows)==40
F.out('kisw_prefix_grammar_qualification_deck.json',rows)
model=D.parent/'Qwen3-4B-Q4_K_M.gguf'
sha=F.sha(model)
assert sha=='7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5'
exe=shutil.which('llama-server')
opt=['--host','127.0.0.1','--port','18798','-c','1024','-t','3','--device','Vulkan1','-ngl','99','--parallel','1']
common=dict(temperature=0,n_predict=16,seed=58120,cache_prompt=False,stop=['<|im_end|>'])
F.out('kisw_prefix_grammar_qualification_lock.json',dict(checkpoint=sha,flags=opt,common=common,gate='each language >=18/20 and >=3/4 per class; both conditions need not pass; preexisting development prompts; only qualifying matched interface eligible for fresh exploratory test',deck=F.sha(D/'kisw_prefix_grammar_qualification_deck.json'),grammar='root ::= [0-9] [0-9]?'))
root='http://127.0.0.1:18798'
def request(path,body=None,timeout=30):
 q=root+path
 if body is not None:q=urllib.request.Request(q,data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
 with urllib.request.urlopen(q,timeout=timeout) as r:return json.load(r)
summary={}
with (D/'kisw_prefix_grammar_qualification_server.log').open('wb') as f:
 proc=subprocess.Popen([exe,'--model',str(model),*opt],stdout=f,stderr=f,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
 try:
  for _ in range(75):
   if proc.poll() is not None:raise RuntimeError('server stopped')
   try:
    if request('/health',timeout=2).get('status')=='ok':break
   except OSError:time.sleep(1)
  else:raise RuntimeError('not ready')
  totals=collections.defaultdict(lambda:[0,0])
  with (D/'kisw_prefix_grammar_qualification_raw.jsonl').open('w',encoding='utf8',buffering=1) as g:
   for mode in ('digit_grammar',):
    for row in rows:
     ex=('Mfano 1. Kipima A kilionyesha 21. Kipima B kilionyesha 57. Kipima A kilionyesha nini? Jibu: 21.\nMfano 2. Uzito rasmi haujulikani. Uzito rasmi ni upi? Jibu: 0.\nSasa jibu swali lifuatalo:\n' if row['language']=='sw' else 'Example 1. Gauge A showed 21. Gauge B showed 57. What did gauge A show? Answer: 21.\nExample 2. The official weight is unknown. What is the official weight? Answer: 0.\nNow answer the following question:\n')
     p='<|im_start|>user\n'+ex+row['prompt']+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'+('Jibu: ' if row['language']=='sw' else 'Answer: ')
     y=request('/completion',dict(prompt=p,**common,**({'grammar':'root ::= [0-9] [0-9]?'} if mode=='digit_grammar' else {})))
     raw=y['content']; parsed=bool(re.fullmatch('[0-9]{1,2}',raw.strip())) and y.get('stop_type') in ('eos','word')
     assert parsed, (row['id'],raw,y.get('stop_type'))
     ok=parsed and raw.strip()==row['key']
     g.write(json.dumps(dict(id=row['id'],mode=mode,raw=raw,stop=y.get('stop_type'),parsed=parsed,correct=ok),ensure_ascii=False)+'\n')
     for task in (row['task'],'all'):
      st=totals[(mode,row['language'],task)];st[0]+=ok;st[1]+=parsed
    summary[mode]={lang:{k:totals[(mode,lang,k)] for k in ('all','source0','source1','ledger','separate','unknown')} for lang in ('en','sw')}
    F.out('kisw_prefix_grammar_qualification_scores.json',summary)
    print(mode,summary[mode],flush=True)
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)

