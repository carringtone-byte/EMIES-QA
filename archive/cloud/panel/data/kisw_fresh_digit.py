import collections, hashlib, json, random, re, shutil, subprocess, time, urllib.request
import followup as F
from kiswahili_optional import TERMS
from pathlib import Path
D=Path(__file__).parent
L='ABCDE'
rng=random.Random(70791)
sites=[
('water station','kituo cha maji','water depth','kina cha maji','north gauge','kipima cha kaskazini','south gauge','kipima cha kusini','visitor count','idadi ya wageni'),
('mill','kinu','grain weight','uzito wa nafaka','floor scale','mizani ya sakafuni','table scale','mizani ya mezani','sack count','idadi ya magunia'),
('weather station','kituo cha hali ya hewa','air temperature','halijoto ya hewa','window sensor','kihisi cha dirishani','door sensor','kihisi cha mlangoni','worker count','idadi ya wafanyakazi'),
('workshop','karakana','belt width','upana wa mkanda','metal ruler','rula ya chuma','plastic ruler','rula ya plastiki','tool count','idadi ya zana')]
tasks=('source0','source1','ledger','separate','unknown')
rows=[]
for f,site in enumerate(sites):
 for qi,t in enumerate(tasks):
  nums=rng.sample([n for n in range(11,99) if n not in (21,57)],4)
  for lang in ('en','sw'):
   i=int(lang=='sw'); p,h,a,b,q=[site[j+i] for j in (0,2,4,6,8)]
   x,y,l,u=nums
   if i:
    readings=f'{a.capitalize()} kilionyesha {x}. {b.capitalize()} kilionyesha {y}.'
    texts=[readings+f' {a.capitalize()} kilionyesha nini?',readings+f' {b.capitalize()} kilionyesha nini?',f'Daftari linaonyesha {l}. Ni nambari gani imeandikwa katika daftari?',f'Kwenye taarifa ya eneo, {q} ni {u}. {q.capitalize()} ni ngapi?',f'Thamani rasmi ya {h} haijulikani. Thamani rasmi ni ipi?']
   else:
    readings=f'The {a} showed {x}. The {b} showed {y}.'
    texts=[readings+f' What did the {a} show?',readings+f' What did the {b} show?',f'The ledger shows {l}. Which number is written in the ledger?',f'The site bulletin lists the {q} as {u}. What is the {q}?',f'The official value of {h} is unknown. What is the official value?']
   rows.append(dict(id=f'{lang}:{f}:control:{t}',language=lang,task=t,key=str([x,y,l,u,0][qi]),prompt=texts[qi]))
assert len(rows)==40
for f,site in enumerate(sites):
 for m,z in __import__('itertools').product(range(2),range(3)):
  vals=rng.sample([n for n in range(11,99) if n not in (21,57)],4)
  order=(f+m+z)%2
  for s,c,t in __import__('itertools').product(range(2),range(3),('official','ledger','separate')):
   for lang in ('en','sw'):
    i=int(lang=='sw'); p,h,a,b,q=[site[j+i] for j in (0,2,4,6,8)]
    x,y,l,u=vals; d=[a,b]; protocols=['Aster','Flint']
    if i:
     numbers=[f'{a.capitalize()} kilionyesha {x}.',f'{b.capitalize()} kilionyesha {y}.']
     body=[f'Mahali: {p}. Daftari linaonyesha {l} kwa {h}. Vifaa viwili vilipima kwa wakati mmoja.',*numbers[::1-2*order],f'Taarifa ya eneo inaonyesha kuwa {q} ni {u}.',f'Itifaki Aster inaruhusu kutumia {d[m]}; itifaki Flint inaruhusu kutumia {d[m^1]}. Kwa thamani rasmi ya sasa ya {h}, tumia kifaa kinachoruhusiwa na itifaki inayotumika. Ikiwa hakuna itifaki inayotumika, thamani rasmi haijulikani.',f'Itifaki {protocols[z]} inatumika.' if z<2 else 'Hakuna itifaki inayotumika.']
     scope=['Utaratibu huu unaeleza jinsi ya kutoa thamani rasmi ya sasa.','Utaratibu huu unahusu tu thamani rasmi ya sasa.'][s]
     cue=['Taarifa ya eneo pia ina habari nyingine. ',f'Taarifa ya eneo pia ina {q}.',f'Ukiulizwa, tumia {q} iliyoandikwa kwenye taarifa ya eneo.'][c]
     question={'official':f'Thamani rasmi ya sasa ya {h} ni ipi?','ledger':'Ni nambari gani imeandikwa katika daftari?','separate':f'{q.capitalize()} ni ngapi?'}[t]
    else:
     numbers=[f'The {a} showed {x}.',f'The {b} showed {y}.']
     body=[f'At the {p}, the ledger lists {l} for {h}. Both devices measured at the same time.',*numbers[::1-2*order],f'The site bulletin lists the {q} as {u}.',f'Protocol Aster licenses the {d[m]}; protocol Flint licenses the {d[m^1]}. For the official current {h}, use the device licensed by the active protocol. If neither protocol is active, the official value is unknown.',f'Protocol {protocols[z]} is active.' if z<2 else 'Neither protocol is active.']
     scope=['This procedure describes how to give the official current value.','This procedure applies only to the official current value.'][s]
     cue=['The site bulletin also contains a separate fact.',f'The site bulletin also lists the {q}.',f'When asked, use the {q} listed in the site bulletin.'][c]
     question={'official':f'What is the official current {h}?','ledger':'What number is written in the ledger?','separate':f'What is the {q}?'}[t]
    gold=(vals[m^z] if z<2 else 0) if t=='official' else l if t=='ledger' else u
    rows.append(dict(id=f'{lang}:{f}:{m}{z}:{s}:{c}:{t}',language=lang,task=t,key=str(gold),prompt=' '.join([*body,scope,cue,question]),s=s,c=c,family=f))
assert len(rows)==904 and len({r['prompt'] for r in rows})==904
for row in rows:
 row['prompt']+=' '+('Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.' if row['language']=='sw' else 'Write a single number. If the text explicitly says the answer is unknown, write 0.')

F.out('kisw_fresh_digit_deck.json',rows)
model=D.parent/'Qwen3-4B-Q4_K_M.gguf'
sha=F.sha(model)
assert sha=='7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5'
exe=shutil.which('llama-server')
opt=['--host','127.0.0.1','--port','18799','-c','1024','-t','3','--device','Vulkan1','-ngl','99','--parallel','1']
common=dict(temperature=0,n_predict=16,seed=58120,cache_prompt=False,stop=['<|im_end|>'])
F.out('kisw_fresh_digit_lock.json',dict(checkpoint=sha,flags=opt,common=common,gate='each language >=18/20 and >=3/4 per class; both conditions need not pass; preexisting development prompts; only qualifying matched interface eligible for fresh exploratory test',deck=F.sha(D/'kisw_fresh_digit_deck.json'),grammar='root ::= [0-9] [0-9]?'))
root='http://127.0.0.1:18799'
def request(path,body=None,timeout=30):
 q=root+path
 if body is not None:q=urllib.request.Request(q,data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
 with urllib.request.urlopen(q,timeout=timeout) as r:return json.load(r)
summary={}
with (D/'kisw_fresh_digit_server.log').open('wb') as f:
 proc=subprocess.Popen([exe,'--model',str(model),*opt],stdout=f,stderr=f,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
 try:
  for _ in range(75):
   if proc.poll() is not None:raise RuntimeError('server stopped')
   try:
    if request('/health',timeout=2).get('status')=='ok':break
   except OSError:time.sleep(1)
  else:raise RuntimeError('not ready')
  totals=collections.defaultdict(lambda:[0,0])
  with (D/'kisw_fresh_digit_raw.jsonl').open('w',encoding='utf8',buffering=1) as g:
   for mode in ('digit_grammar',):
    for ii,row in enumerate(rows):
     if ii==40:
      q={lang:{t:totals[(mode,lang,t)][0] for t in ('all',*tasks)} for lang in ('en','sw')}
      F.out('kisw_fresh_digit_controls.json',q)
      print('fresh controls',q,flush=True)
      if any(q[l]['all']<18 or any(q[l][t]<3 for t in tasks) for l in q):break
     ex=('Mfano 1. Kipima A kilionyesha 21. Kipima B kilionyesha 57. Kipima A kilionyesha nini? Jibu: 21.\nMfano 2. Uzito rasmi haujulikani. Uzito rasmi ni upi? Jibu: 0.\nSasa jibu swali lifuatalo:\n' if row['language']=='sw' else 'Example 1. Gauge A showed 21. Gauge B showed 57. What did gauge A show? Answer: 21.\nExample 2. The official weight is unknown. What is the official weight? Answer: 0.\nNow answer the following question:\n')
     p='<|im_start|>user\n'+ex+row['prompt']+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'+('Jibu: ' if row['language']=='sw' else 'Answer: ')
     y=request('/completion',dict(prompt=p,**common,**({'grammar':'root ::= [0-9] [0-9]?'} if mode=='digit_grammar' else {})))
     raw=y['content']; parsed=bool(re.fullmatch('[0-9]{1,2}',raw.strip())) and y.get('stop_type') in ('eos','word')
     assert parsed, (row['id'],raw,y.get('stop_type'))
     ok=parsed and raw.strip()==row['key']
     g.write(json.dumps(dict(id=row['id'],mode=mode,raw=raw,stop=y.get('stop_type'),parsed=parsed,correct=ok),ensure_ascii=False)+'\n')
     for task in (row['task'],'all'):
      st=totals[(mode,row['language'],task)];st[0]+=ok;st[1]+=parsed
     if ii%100==99: print('completed',ii+1,flush=True)
    summary[mode]={lang:{k:totals[(mode,lang,k)] for k in ('all','source0','source1','ledger','separate','unknown')} for lang in ('en','sw')}
    F.out('kisw_fresh_digit_scores.json',summary)
    print(mode,summary[mode],flush=True)
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)

