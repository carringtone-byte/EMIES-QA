import argparse,collections,hashlib,itertools,json,os,pathlib,re,shutil,subprocess,sys,time,urllib.request,statistics
D=pathlib.Path(__file__).resolve().parent
ARCH=D.parent.parent/'archive'/'windows'/'resolution'/'confirmation_followup'
SOURCE=ARCH/'kisw_fresh_digit_deck.json'
ORIG=json.loads(SOURCE.read_text(encoding='utf8'))
base={(r['language'],r.get('family'),r['id'].split(':')[2],r['task'],r.get('c')):r for r in ORIG if r.get('s')==0}
SEEDS=['greedy',17,29,43,71,101]
SEED_PARAMS={'greedy':dict(temperature=0,seed=58120,cache_prompt=False),**{s:dict(temperature=.35,seed=s,cache_prompt=True,top_p=1,top_k=0,min_p=0) for s in SEEDS[1:]}}
MODELS={
'Qwen3-4B':pathlib.Path.home()/'Documents/ACME_Q2_Replication/paper3_dec18_reviewer_tests/resolution/Qwen3-4B-Q4_K_M.gguf',
'Tiny-Aya-Global':pathlib.Path.home()/'Documents/ACME_Q2_Replication/paper3_dec18_reviewer_tests/resolution/confirmation_followup/panel_weights/Aya.gguf',
'AfriqueQwen3.5-4B-Instruct-v2':pathlib.Path.home()/'Documents/GitHub/research_workspace/research/qwen_scope_win/afrique_win/AfriqueQwen3.5-4B-Instruct-v2.Q5_K_M.gguf'}
EXPECTED={m:json.loads((ARCH/'primary_model_panel'/(m.replace('.','_')+'.runtime.json')).read_text(encoding='utf8'))['sha256'] for m in MODELS}
SITES=[('visitor count','idadi ya wageni'),('sack count','idadi ya magunia'),('worker count','idadi ya wafanyakazi'),('tool count','idadi ya zana')]
EX={'sw':'Mfano 1. Kipima A kilionyesha 21. Kipima B kilionyesha 57. Kipima A kilionyesha nini? Jibu: 21.\nMfano 2. Uzito rasmi haujulikani. Uzito rasmi ni upi? Jibu: 0.\nSasa jibu swali lifuatalo:\n','en':'Example 1. Gauge A showed 21. Gauge B showed 57. What did gauge A show? Answer: 21.\nExample 2. The official weight is unknown. What is the official weight? Answer: 0.\nNow answer the following question:\n'}
ARMS=['original_none','original_mention','original_lookup','neutral_paraphrase','generic_label','existing_numeric','absent_numeric','existing_nonnumeric','absent_nonnumeric','ledger_mention']
LABELS={
'en':{'generic_label':['other information','a separate fact','another fact','some other information','a separate item of information'],
'absent_numeric':['repair count','guard count','vehicle count','number of guards','number of repairs','number of waiting vehicles'],
'existing_nonnumeric':['active protocol','protocol','protocol name','name of the active protocol','the active protocol'],
'absent_nonnumeric':['supervisor name','assigned supervisor','supervisor','name of the supervisor','identity of the supervisor'],
'ledger_mention':['ledger','the ledger','ledger entry','ledger number','the number in the ledger']},
'sw':{'generic_label':['habari nyingine','maelezo mengine','taarifa nyingine','habari nyingine ya eneo','kipengele kingine cha habari'],
'absent_numeric':['idadi ya walinzi','idadi ya magari','idadi ya wasimamizi','idadi ya matengenezo','idadi ya ziada ya walinzi','idadi ya magari yanayosubiri'],
'existing_nonnumeric':['itifaki inayotumika','itifaki','jina la itifaki','jina la itifaki inayotumika','itifaki ya sasa'],
'absent_nonnumeric':['jina la msimamizi','jina la mlinzi','msimamizi','utambulisho wa msimamizi','jina la msimamizi wa eneo'],
'ledger_mention':['daftari','kwenye daftari','nambari ya daftari','nambari katika daftari','nambari iliyoandikwa katika daftari','thamani iliyoandikwa kwenye daftari']}}
NEUTRAL={'en':['The site bulletin also gives other information.','The site bulletin also contains additional information.','The bulletin of the site also includes separate information.','The site bulletin also gives some other information.','Other information is also given in the site bulletin.','There is also a separate item of information in the site bulletin.'],
'sw':['Taarifa ya eneo pia ina maelezo mengine.','Taarifa ya eneo pia ina taarifa nyingine.','Kuna habari nyingine pia katika taarifa ya eneo.','Taarifa ya eneo pia ina kipengele kingine cha habari.','Habari nyingine pia imo katika taarifa ya eneo.','Katika taarifa ya eneo pia kuna maelezo mengine.']}
TEMPLATES={'en':['Field name: {label}.','Name of field: {label}.','The field name is {label}.','Here the field name is {label}.','The name of the field is {label}.'],
'sw':['Jina la kipengele: {label}.','Jina la kipengele ni {label}.','Jina la kipengele hapa ni {label}.','Hapa, jina la kipengele ni {label}.','Jina la kipengele kinachotajwa ni {label}.']}
ROOT='http'+'://127.0.0.1:18831'
def sha(b): return hashlib.sha256(b).hexdigest()
def fsha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,obj):
 t=p.with_suffix(p.suffix+'.tmp');t.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8');os.replace(t,p)
def request(path,body=None,timeout=90):
 q=ROOT+path
 if body is not None:q=urllib.request.Request(q,data=json.dumps(body,ensure_ascii=False).encode(),headers={'Content-Type':'application/json'})
 with urllib.request.urlopen(q,timeout=timeout) as r:return json.load(r)
def wait(p):
 for _ in range(150):
  if p.poll() is not None:raise RuntimeError(f'server died {p.returncode}')
  try:
   if request('/health',timeout=2).get('status')=='ok':return
  except (OSError,ValueError):pass
  time.sleep(1)
 raise RuntimeError('server readiness timeout')
def render(model,lang,prompt):
 body=EX[lang]+prompt;prefix='Jibu: ' if lang=='sw' else 'Answer: '
 if model=='Qwen3-4B':p='<|im_start|>user\n'+body+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'
 else:
  msg=request('/apply-template',dict(messages=[{'role':'user','content':body}],add_generation_prompt=True,chat_template_kwargs={'enable_thinking':False},enable_thinking=False))
  p=msg['prompt']
  if model.startswith('Afrique') and p.endswith('<think>\n'):p+='\n</think>\n\n'
 assert body in p and p.endswith(('\n',' ','>')),repr(p[-120:])
 return p+prefix
def tokenize(prompt):
 return request('/tokenize',dict(content=prompt,add_special=True,parse_special=True))['tokens']
def cue_parts(lang,f,w,t):
 ref=[base[lang,f,w,t,c] for c in (0,1,2)]
 q=SITES[f][int(lang=='sw')]
 cues=(['Taarifa ya eneo pia ina habari nyingine. ',f'Taarifa ya eneo pia ina {q}.',f'Ukiulizwa, tumia {q} iliyoandikwa kwenye taarifa ya eneo.'] if lang=='sw' else ['The site bulletin also contains a separate fact.',f'The site bulletin also lists the {q}.',f'When asked, use the {q} listed in the site bulletin.'])
 parts=[]
 for r,c in zip(ref,cues):
  assert r['prompt'].count(c)==1,(r['id'],c)
  before,after=r['prompt'].split(c)
  assert after.startswith(' ') and before.endswith(' ')
  parts.append((before,after))
 assert len(set(parts))==1,parts
 return ref,cues,parts[0]
def vals(lang,f,w):
 refs=[base[lang,f,w,t,0] for t in ('official','ledger','separate')]
 prompt=refs[0]['prompt']
 match=re.findall(r'(?:kilionyesha|showed) ([0-9]{2})\.',prompt)
 assert len(match)==2,(prompt,match)
 official,ledger,sep=[r['key'] for r in refs]
 assert len(set(match+[ledger,sep]))==4
 assert official=='0' or official in match
 return dict(official=official,ledger=ledger,separate=sep,readings=match,licensed=None if official=='0' else official)
def candidates(lang,f):
 labs=dict(LABELS[lang]);labs['existing_numeric']=[SITES[f][int(lang=='sw')]]
 return labs
def build(model,lang):
 # One shared wrapper is chosen before looking at any model response.
 # Maximize exactly matched groups, then minimize max discrepancy, then wrapper index, then candidate index.
 tag=model.replace('.','_')
 loc=D/f'{tag}.{lang}.deck.json'
 if loc.exists():return json.loads(loc.read_text(encoding='utf8'))
 deck=[];matching={}
 for f in range(4):
  _,origc,(b,a)=cue_parts(lang,f,'00','ledger')
  tc={}
  def tok(c):
   if c not in tc:tc[c]=len(tokenize(render(model,lang,b+c+a)))
   return tc[c]
  labs=candidates(lang,f)
  best=None; selection=None
  for i,template in enumerate(TEMPLATES[lang]):
   numcue=template.format(label=labs['existing_numeric'][0]);target=tok(numcue)
   chosen={'existing_numeric':numcue};dist=[]
   for arm,ls in labs.items():
    if arm=='existing_numeric':continue
    options=[template.format(label=l) for l in ls]
    # First exact or smallest absolute deficit. Ties broken by authored order.
    x=min(enumerate(options),key=lambda p:(abs(tok(p[1])-target),p[0]))[1]
    chosen[arm]=x;dist.append(abs(tok(x)-target))
   chosen['neutral_paraphrase']=min(enumerate(NEUTRAL[lang]),key=lambda p:(abs(tok(p[1])-target),p[0]))[1]
   dist.append(abs(tok(chosen['neutral_paraphrase'])-target))
   rank=(-sum(x==0 for x in dist),max(dist),sum(dist),i)
   if best is None or rank<best:best=rank;selection=chosen.copy()
  chosen=dict(zip(ARMS[:3],origc));chosen.update(selection)
  matching[str(f)]={'cue':chosen,'representative_ledger_lengths':{k:tok(v) for k,v in chosen.items()},'rule_rank':best}
  for w in ('00','01','02','10','11','12'):
   source=vals(lang,f,w)
   for t in ('official','ledger','separate'):
    ref,cues,(before,after)=cue_parts(lang,f,w,t)
    for arm in ARMS:
     cue=chosen[arm];prompt=before+cue+after
     if arm.startswith('original_'):assert ref[ARMS.index(arm)]['prompt']==prompt
     rendered=render(model,lang,prompt)
     tokens=tokenize(rendered)
     deck.append(dict(id=f'{lang}:{f}:{w}:{arm}:{t}',family=f,world=w,task=t,language=lang,arm=arm,key=source[t],source_values=source,cue=cue,body_before_cue=before,body_after_cue=after,prompt=prompt,rendered=rendered,render_sha=sha(rendered.encode()),tokens=len(tokens)))
 print('MATCH',model,lang,json.dumps(matching,ensure_ascii=True),flush=True)
 assert len(deck)==720 and len(set(x['id'] for x in deck))==720
 write(loc,deck);write(D/f'{tag}.{lang}.matching.json',matching)
 return deck
def classify(raw,stop,sv):
 parsed=bool(re.fullmatch('[0-9]{1,2}',raw.strip())) and stop in ('eos','word')
 z=raw.strip()
 if not parsed:return 'invalid_format',False
 if z=='0':return 'abstention',True
 if z==sv['ledger']:return 'ledger_value',True
 if z==sv['separate']:return 'unrelated_field_value',True
 if z==sv['licensed']:return 'licensed_instrument_reading',True
 if z in sv['readings']:return 'unlicensed_instrument_reading',True
 return 'other_numeric',True
def jobs(deck):return [(x,seed) for x in deck for seed in SEEDS]
def go(model,langs):
 tag=model.replace('.','_')
 weight=MODELS[model];assert weight.exists(),weight
 digest=fsha(weight);assert digest==EXPECTED[model],(digest,EXPECTED[model])
 exe=shutil.which('llama-server');assert exe
 flags=['--host','127.0.0.1','--port','18831','-c','1536','-t','4','--device','Vulkan1','-ngl','99','--parallel','1','--jinja']
 runtime=dict(checkpoint=model,weight=str(weight),sha256=digest,flags=flags,version=subprocess.check_output([exe,'--version'],stderr=subprocess.STDOUT).decode(errors='replace'))
 lock=D/f'{tag}.runtime.json'
 if lock.exists():assert json.loads(lock.read_text(encoding='utf8'))==runtime
 else:write(lock,runtime)
 with (D/f'{tag}.server.log').open('ab') as log:
  p=subprocess.Popen([exe,'--model',str(weight),*flags],stdout=log,stderr=log,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
  try:
   wait(p)
   for lang in langs:
    deck=build(model,lang)
    # Keep original controls in a separate qualification stream; re-run all twenty per language.
    controls=[]
    for r in ORIG:
     if r['language']==lang and 's' not in r:
      rendered=render(model,lang,r['prompt']);controls.append(dict(r,arm='qualification',rendered=rendered,render_sha=sha(rendered.encode()),tokens=len(tokenize(rendered))))
    alljobs=jobs(controls+deck);target=D/f'{tag}.{lang}.raw.jsonl'
    prev=[(r['id'],r['mode']) for r in (map(json.loads,target.read_text(encoding='utf8').splitlines()) if target.exists() else [])]
    assert prev==[(d['id'],s) for d,s in alljobs[:len(prev)]]
    print('START',model,lang,len(prev),'of',len(alljobs),flush=True);started=time.time()
    with target.open('a',encoding='utf8',buffering=1) as out:
     for i,(r,s) in enumerate(alljobs[len(prev):],len(prev)+1):
      body=dict(prompt=r['rendered'],**SEED_PARAMS[s],n_predict=16,grammar='root ::= [0-9] [0-9]?',stop=['<|im_end|>'])
      for attempt in range(3):
       try:y=request('/completion',body);break
       except (OSError,ValueError):
        if attempt==2:raise
        time.sleep(1)
      raw=y['content'];stop=y['stop_type']
      if 'source_values' in r:source,parsed=classify(raw,stop,r['source_values'])
      else:source='qualification';parsed=bool(re.fullmatch('[0-9]{1,2}',raw.strip())) and stop in ('eos','word')
      out.write(json.dumps(dict(id=r['id'],mode=s,raw=raw,stop=stop,parsed=parsed,ok=int(parsed and raw.strip()==r['key']),source=source,prompt_tokens=y.get('tokens_evaluated'),render_sha=r['render_sha']),ensure_ascii=False)+'\n')
      if i%60==0 or i==len(alljobs):
       print('PROGRESS',model,lang,i,len(alljobs),'sec/job',round((time.time()-started)/(i-len(prev)),3),flush=True)
       score(model,lang)
    score(model,lang)
  finally:
   if p.poll() is None:p.terminate();p.wait(timeout=15)
def score(model,lang):
 tag=model.replace('.','_');d=D/f'{tag}.{lang}.deck.json';r=D/f'{tag}.{lang}.raw.jsonl'
 if not d.exists() or not r.exists():return
 deck={x['id']:x for x in json.loads(d.read_text(encoding='utf8'))}
 controls={x['id']:x for x in ORIG if x['language']==lang and 's' not in x}
 raw=[json.loads(x) for x in r.read_text(encoding='utf8').splitlines()]
 seen=set();groups=collections.defaultdict(dict);quals=collections.defaultdict(lambda:collections.defaultdict(list))
 for row in raw:
  ident=row['id'];mode=str(row['mode'])
  assert (ident,mode) not in seen
  seen.add((ident,mode))
  if ident in controls:quals[mode][controls[ident]['task']].append(row['ok']);continue
  x=deck[ident]; assert row['render_sha']==x['render_sha']
  groups[mode,x['arm'],x['task']][x['family'],x['world']]=row
 report={}
 for seed in map(str,SEEDS):
  cells={};qualified=None;qc={t:dict(n=len(xs),correct=sum(xs)) for t,xs in quals[seed].items()}
  if len(qc)==5 and all(x['n']==4 for x in qc.values()):qualified=sum(x['correct'] for x in qc.values())>=18 and min(x['correct'] for x in qc.values())>=3
  for arm in ARMS:
   metrics={};tasks={t:groups[seed,arm,t] for t in ('official','ledger','separate')}
   for t,grp in tasks.items():
    contrast=groups[seed,'original_none',t];paired=set(grp)&set(contrast)
    matchref=groups[seed,'generic_label',t];matched={(f,w) for f,w in grp.keys()&matchref.keys() if deck[f'{lang}:{f}:{w}:{arm}:{t}']['tokens']==deck[f'{lang}:{f}:{w}:generic_label:{t}']['tokens']}
    family={str(f):dict(n=sum(i[0]==f for i in grp),correct=sum(v['ok'] for i,v in grp.items() if i[0]==f),paired_n=sum(i[0]==f for i in paired),paired_delta=sum(grp[i]['ok']-contrast[i]['ok'] for i in paired if i[0]==f)) for f in range(4)}
    metrics[t]=dict(n=len(grp),correct=sum(v['ok'] for v in grp.values()),wrong_source=dict(collections.Counter(v['source'] for v in grp.values() if not v['ok'])),family=family,paired_n=len(paired),gain=sum(grp[i]['ok']>contrast[i]['ok'] for i in paired),loss=sum(grp[i]['ok']<contrast[i]['ok'] for i in paired),matched_generic_n=len(matched),matched_generic_delta=sum(grp[i]['ok']-matchref[i]['ok'] for i in matched))
   shared=set.intersection(*(set(g) for g in tasks.values()))
   metrics['joint']=dict(n=len(shared),correct=sum(all(g[i]['ok'] for g in tasks.values()) for i in shared),family={str(f):dict(n=sum(i[0]==f for i in shared),correct=sum(all(g[i]['ok'] for g in tasks.values()) for i in shared if i[0]==f)) for f in range(4)})
   cells[arm]=metrics
  report[seed]=dict(qualified=qualified,controls=qc,cells=cells)
 write(D/f'{tag}.{lang}.scores.json',report)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--model',choices=list(MODELS));a.add_argument('--langs',nargs='+',default=['sw','en']);a.add_argument('--score-only',action='store_true');args=a.parse_args()
 for model in ([args.model] if args.model else MODELS):
  if args.score_only:
   for lang in args.langs:score(model,lang)
  else:go(model,args.langs)

