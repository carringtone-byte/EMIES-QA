import collections,hashlib,json,os,pathlib,re,shutil,subprocess,sys,time,urllib.request,traceback
D=pathlib.Path(__file__).resolve().parent
O=pathlib.Path(os.environ.get('ACME_OUTPUT_DIR',str(D/'primary_model_panel'))).resolve(); O.mkdir(parents=True,exist_ok=True)
model_dir=pathlib.Path(os.environ.get('ACME_MODEL_DIR','models')).resolve()
model_paths={name:model_dir/filename for name,filename in {'Qwen3-4B': 'Qwen3-4B-Q4_K_M.gguf', 'Qwen2.5-1.5B': 'qwen2.5-1.5b-instruct-q4_k_m.gguf', 'AfriqueQwen3.5-4B-Instruct-v2': 'AfriqueQwen3.5-4B-Instruct-v2.Q5_K_M.gguf', 'Tiny-Aya-Global': 'Aya.gguf', 'Crane-Swahili-Gemma-1B': 'Crane.gguf', 'Qwen3-1.7B': 'Qwen3-1.7B.gguf', 'Qwen2.5-0.5B': 'Qwen2.5-0.5B-Instruct-Q4_K_M.gguf', 'SmolLM2-135M': 'SmolLM2-135M-Instruct-Q4_K_M.gguf', 'MORENA-1.5B': 'MORENA.gguf', 'KW5-230M': 'KW5.gguf'}.items()}
panel=list(model_paths)
core=D/'kisw_fresh_digit_deck.json'
deck=json.loads(core.read_text(encoding='utf8'))
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,obj):
 temp=p.with_suffix('.tmp');temp.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8');os.replace(temp,p)
seeds=[17,29,43,71,101]
p_name='model-panel-lock.json'
protocol={'panel':panel,'ordered_weights':{k:v.name for k,v in model_paths.items()},'version':1,'frozen_deck_sha256':sha(core),'rows_per_model':904,
 'primary':'deterministic; fixed digit grammar, same 904 previously frozen EN/SW prompts; four synthetic families. Run all rows on all checkpoints, report qualification separately. Both languages >=18/20 and >=3/4 per class required for interpreting an effect. Failure is not silently removed.',
 'decoding_seeds':seeds,'decoding_sensitivity':'five stochastic repetitions at temperature .35, top_p 1, top_k 0, min_p 0, unchanged grammar. Sampling variability, not model training variability.',
 'train_seeds':seeds,'train_scope':'separate external five-role readout on frozen checkpoint features; not independent model training; distinct per-model head fits, old fixed family split',
 'endpoints':'Per language, paired ledger correctness change for field mention vs no cue at neutral scope is the primary check of the Kiswahili cost. Report both languages and full six-arm, three-query, joint tables. Fact benefit and explicit scope are secondary. No inference treating prompt rows as independent.',
 'human_validation':'Pending. Main cross-checkpoint experiment within the frozen assistant-authored deck; no claim of population language equivalence.',
 'templates':'same text and two worked examples per language; checkpoint-native chat wrappers; Qwen3-4B exact original nonthinking render; prefill language-specific answer prefix with digit grammar'}
if (O/p_name).exists(): assert json.loads((O/p_name).read_text(encoding='utf8'))==protocol
else:write(O/p_name,protocol)
assert len(deck)==904 and len(set(x['id'] for x in deck))==904
flags=['--host','127.0.0.1','--port','18821','-c','1536','-t','4','--device','Vulkan1','-ngl','99','--parallel','1','--jinja']
exe=os.environ.get('ACME_LLAMA_SERVER') or shutil.which('llama-server'); assert exe, 'Set ACME_LLAMA_SERVER to the exact llama-server binary'
def request(path,body=None,timeout=90):
 q='http://127.0.0.1:18821'+path
 if body is not None:q=urllib.request.Request(q,data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
 with urllib.request.urlopen(q,timeout=timeout) as r:return json.load(r)
def wait(proc):
 for _ in range(120):
  if proc.poll() is not None:raise RuntimeError(f'server stopped: {proc.returncode}')
  try:
   if request('/health',timeout=2).get('status')=='ok':return
  except OSError:pass
  time.sleep(1)
 raise RuntimeError('server readiness timeout')
EX={
'sw':'Mfano 1. Kipima A kilionyesha 21. Kipima B kilionyesha 57. Kipima A kilionyesha nini? Jibu: 21.\nMfano 2. Uzito rasmi haujulikani. Uzito rasmi ni upi? Jibu: 0.\nSasa jibu swali lifuatalo:\n',
'en':'Example 1. Gauge A showed 21. Gauge B showed 57. What did gauge A show? Answer: 21.\nExample 2. The official weight is unknown. What is the official weight? Answer: 0.\nNow answer the following question:\n'}
def render(model,body,prefix):
 if model in ('Qwen3-4B','Qwen3-1.7B'): p='<|im_start|>user\n'+body+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'
 elif model.startswith('Qwen2.5'):p='<|im_start|>user\n'+body+'<|im_end|>\n<|im_start|>assistant\n'
 else:
  msg=request('/apply-template',dict(messages=[{'role':'user','content':body}],add_generation_prompt=True,chat_template_kwargs={'enable_thinking':False},enable_thinking=False))
  p=msg['prompt']
  # Qwen-family thinking generation is explicitly disabled for the one-turn comparison.
  if model.startswith('Afrique') and p.endswith('<think>\n'):p+='\n</think>\n\n'
 assert body in p and p.endswith(('\n',' ','>')),repr(p[-120:])
 return p+prefix
def numeric_scores(outname):
 path=O/outname
 rows=[json.loads(x) for x in path.read_text(encoding='utf8').splitlines()]
 tab={}
 for mode in ['greedy']+[str(s) for s in seeds]:
  y=[x for x in rows if str(x['mode'])==mode]
  if len(y)!=904:continue
  assert [x['id'] for x in y]==[x['id'] for x in deck]
  assert len({x['id'] for x in y})==904
  groups={}
  for lang in ('en','sw'):
   zz=[(x,r) for x,r in zip(deck,y) if x['language']==lang]; cells={}; quals={}
   for t in ('source0','source1','ledger','separate','unknown'):
    vals=[r['ok'] for x,r in zz if 's' not in x and x['task']==t];assert len(vals)==4
    quals[t]=sum(vals)
   agg={}
   for s in range(2):
    for c in range(3):
     vals={(x['id'].split(':')[1],x['id'].split(':')[2],x['task']):r['ok'] for x,r in zz if x.get('s')==s and x.get('c')==c}
     assert len(vals)==72
     a={t:sum(v for (f,w,task),v in vals.items() if task==t) for t in ('official','ledger','separate')}
     a['joint']=sum(v and vals[(f,w,'ledger')] and vals[(f,w,'separate')] for (f,w,t),v in vals.items() if t=='official')
     cells[f'{s}:{c}']=a
     agg[s,c]=vals
   contrasts={}
   for key in ('ledger','separate','official'):
    base=agg[0,0]; other=agg[0,1]; delta=[other[k]-v for k,v in base.items() if k[-1]==key]
    assert len(delta)==24
    contrasts[key]={'gain':sum(d>0 for d in delta),'loss':sum(d<0 for d in delta)}
   groups[lang]={'qualified':sum(quals.values())>=18 and min(quals.values())>=3,'controls':quals,'cells':cells,'mention_vs_none':contrasts,'wrong_format':sum(not r['parsed'] for _,r in zz)}
  tab[mode]=groups
 write(path.with_suffix('.scores.json'),tab)
 return tab
def go(model,phase):
 w=model_paths[model]
 tag=model.replace('.','_')
 if not w.exists(): raise FileNotFoundError(w.name)
 wd=sha(w)
 ref=D/'primary_model_panel'/f'{tag}.runtime.json'
 if ref.exists():assert json.loads(ref.read_text(encoding='utf8'))['sha256']==wd, 'Weight digest mismatch'
 old=O/f'{tag}.runtime.json'
 opt=flags.copy()
 # SmolLM2 has a native ~2k context; all measured prompts are safely below 1.5k.
 if old.exists():assert json.loads(old.read_text(encoding='utf8'))['sha256']==wd
 else: write(old,dict(model=model,file=w.name,sha256=wd,opt=opt,version=subprocess.check_output([exe,'--version'],stderr=subprocess.STDOUT).decode(errors='replace'),strict='one/two ASCII digits and normal stop'))
 target=O/f'{tag}.{phase}.jsonl'
 prev=[(x['id'],str(x['mode'])) for x in (map(json.loads,target.read_text(encoding='utf8').splitlines()) if target.exists() else [])]
 modes=['greedy'] if phase=='primary' else seeds
 jobs=[(row,mode) for row in deck for mode in modes]
 assert prev==[(d['id'],str(m)) for d,m in jobs[:len(prev)]]
 if len(prev)==len(jobs):
  numeric_scores(target.name);return
 print('START',phase,model,len(prev),flush=True)
 with (O/f'{tag}.server.log').open('ab') as l,target.open('a',encoding='utf8',buffering=1) as out:
  proc=subprocess.Popen([exe,'--model',str(w),*opt],stdout=l,stderr=l,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
  try:
   wait(proc);last=None
   for i,(r,m) in enumerate(jobs[len(prev):],len(prev)+1):
    if r['id']!=last:
     p=render(model,EX[r['language']]+r['prompt'],'Jibu: ' if r['language']=='sw' else 'Answer: ')
     if i<=6: print(model,r['id'],repr(p[:75]),repr(p[-85:]),flush=True)
     last=r['id']
    base=dict(prompt=p,temperature=0 if m=='greedy' else .35,seed=58120 if m=='greedy' else m,cache_prompt=m!='greedy',n_predict=16,grammar='root ::= [0-9] [0-9]?',stop=['<|im_end|>'])
    if m!='greedy':base.update(top_p=1,top_k=0,min_p=0)
    for step in range(3):
     try: resp=request('/completion',base); break
     except OSError:
      if step==2:raise
      time.sleep(1)
    raw=resp['content']; stop=resp['stop_type']; okform=bool(re.fullmatch('[0-9]{1,2}',raw.strip())) and stop in ('eos','word')
    out.write(json.dumps(dict(id=r['id'],mode=m,raw=raw,stop=stop,parsed=okform,ok=int(okform and raw.strip()==r['key']),prompt_tokens=resp.get('tokens_evaluated'),render_sha=hashlib.sha256(p.encode()).hexdigest()),ensure_ascii=False)+'\n')
    if (i%200==0 or i==len(jobs)):print(model,phase,i,len(jobs),flush=True)
  finally:
   if proc.poll() is None:proc.terminate();proc.wait(timeout=15)
 score=numeric_scores(target.name)
 print('DONE',phase,model,[(key,{l:(v['qualified'],v['cells']['0:0'],v['cells']['0:1']) for l,v in items.items()}) for key,items in score.items()],flush=True)
if __name__=='__main__':
 phase=sys.argv[1]
 for name in (sys.argv[2:] or panel):
  try:go(name,phase)
  except Exception as e:
   print('BLOCKED',phase,name,repr(e),flush=True);traceback.print_exc()


