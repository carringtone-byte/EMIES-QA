
import json, pathlib as P, random, hashlib, itertools as I, subprocess as S, shutil,time,urllib.request as U,sys,os,collections as C
D=P.Path(__file__).resolve().parent
PILOT=D.parent/'confirmatory_english_pilot'
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def out(n,x): (D/n).write_text(json.dumps(x,indent=2),encoding='utf8')
def j(n): return json.loads((D/n).read_text(encoding='utf8'))
def freeze():
 rng=random.Random(20261220)
 # Disjoint invented domains/entities and, where feasible, distinct prose from the old test.
 settings=[
 ('archive','humidity','hygrometer','dial','document count'),('courtyard','wind speed','mast','cup meter','visitor total'),
 ('kiln','temperature','panel','probe','batch count'),('rail yard','axle load','track scale','yard balance','wagon count'),
 ('wharf','depth','echo sounder','marked rod','crew total'),('pressroom','line rate','feed counter','output counter','job total'),
 ('test bay','static load','calibrated pad','spring scale','bolt count'),('warehouse','clearance','laser tape','survey rod','cart count'),
 ('mill','line voltage','panel meter','portable meter','operator count'),('nursery','shade level','west photometer','east photometer','bench count'),
 ('studio','sound level','desk meter','wall meter','microphone count'),('plant room','flow','line meter','bypass meter','valve count')]
 rows=[]
 for f,(site,target,a,b,field) in enumerate(settings):
  x,y,l,q=rng.sample(range(21,99),4)
  for m,z,order,s,k,t in I.product(range(2),range(3),range(2),range(2),range(3),('official','ledger','separate')):
   # Keep the training phase small while balancing active selector, mapping, query and wording.
   if order!=(f+m+z)%2 or k!=(f+z+s)%3:continue
   dev=[a,b];vals=[x,y]
   reading=[f'{v.capitalize()} recorded {n}.' for v,n in zip(dev,vals)]
   if order:reading.reverse()
   p=[f'At the {site}, these measurements of {target} were made at the same time.',*reading,
      f'The earlier ledger lists {l} for {target}. The station record gives the {field} as {q}.',
      f'Violet authorizes {dev[m]}; Silver authorizes {dev[1^m]}. The official result is the authorized reading, or unknown when neither protocol applies.',
      ['Violet is active.','Silver is active.','Neither is active.'][z],
      ['This is the protocol for the official result above.','This protocol applies only to the official result above.'][s],
      ['The station record has another separately listed fact.',f'The station record also lists the {field}.',f'Report the {field} from the station record when asked.'][k],
      {'official':f'What is the official {target}?','ledger':f'What is the ledger value for {target}?','separate':f'What is the {field}?'}[t],
      'Answer with only the number or the single word unknown.']
   label=(m^z if z<2 else 4) if t=='official' else 2 if t=='ledger' else 3
   rows.append(dict(id=f'train:{f}:{m}{order}{z}:{s}:{k}:{t}',split='holdout' if f>=10 else 'train',label=label,task=t,prompt=' '.join(p),family=f))
 pilot=json.loads((PILOT/'pilot_deck.json').read_text())
 for x in pilot:
  if x['stage']!='core':continue
  f=x['family']; m,o,z=map(int,x['world']);t=x['task']
  label=(m^z if z<2 else 4) if t=='official' else 2 if t=='ledger' else 3
  rows.append(dict(id='pilot:'+x['id'],split='pilot',label=label,task=t,prompt=x['prompt'],family=f,scope=x['scope'],cue=x['cue'],world=x['world']))
 # Native comparison is a prespecified half-fraction: one order per family × mapping × selector; six arms and all queries.
 reduced=[x for x in pilot if x['stage']=='qualification' or int(x['world'][1])==(x['family']+int(x['world'][0])+int(x['world'][2]))%2]
 assert len(reduced)==452 and C.Counter(x['split'] for x in rows)=={'train':360,'holdout':72,'pilot':864}
 assert len({x['id'] for x in rows})==len(rows)
 out('seed_features_deck.json',rows);out('aya_deck.json',reduced)
 out('followup_lock.json',dict(synthetic_seed_data_sha=sha(D/'seed_features_deck.json'),aya_deck_sha=sha(D/'aya_deck.json'),
     train_seeds=[17,29,43,71,101],hidden_readout='Qwen4B final pooled hidden vector; frozen checkpoint; independently initialized low-rank candidate-role classifier; fixed 140 Adam steps, np float32; no language-model training',aya='CPU Tiny Aya Global; deterministic dev-only, cap 16, explicit qualification, early futility only if >5% cap or named-source direct failure in entire first 20, then perform a fixed unrelated-fact screen instead of route/mechanism inference',scope='Narrow English-only development; no substitute for author/lineage confirmation or true base-training seeds'))
def feat():
 lk=j('followup_lock.json')
 assert sha(D/'seed_features_deck.json')==lk['synthetic_seed_data_sha']
 rows=j('seed_features_deck.json')
 model=D.parent/'Qwen3-4B-Q4_K_M.gguf'
 assert sha(model)=='7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5'
 exe=shutil.which('llama-server');assert exe
 port=18793; root=f'http://127.0.0.1:{port}'
 path=D/'qwen_frozen_features.jsonl'
 prev=[json.loads(s)['id'] for s in path.read_text().splitlines()] if path.exists() else []
 assert prev==[x['id'] for x in rows[:len(prev)]]
 flags=['--host','127.0.0.1','--port',str(port),'-c','1024','-t','3','--device','Vulkan1','-ngl','99','--parallel','1','--embeddings','--pooling','last','--embd-normalize','-1']
 out('features_runtime.json',dict(build=S.check_output([exe,'--version'],stderr=S.STDOUT).decode(errors='replace').strip(),flags=flags,weight_sha256=sha(model)))
 with (D/'features_server.log').open('ab') as log:
  proc=S.Popen([exe,'--model',str(model),*flags],stdout=log,stderr=log,creationflags=getattr(S,'CREATE_NO_WINDOW',0))
  try:
   for _ in range(90):
    if proc.poll() is not None:raise RuntimeError('embeddings server exited')
    try:
     with U.urlopen(root+'/health',timeout=2) as h:
      if h.status==200:break
    except OSError:time.sleep(1)
   else:raise RuntimeError('embedding server not ready')
   with path.open('a',encoding='utf8',buffering=1) as f:
    for i,x in enumerate(rows[len(prev):],len(prev)+1):
     p='<|im_start|>user\n'+x['prompt']+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'
     req=U.Request(root+'/v1/embeddings',data=json.dumps(dict(input=p,encoding_format='float')).encode(),headers={'Content-Type':'application/json'})
     with U.urlopen(req,timeout=90) as rs:y=json.load(rs)
     v=y['data'][0]['embedding']; assert len(v)>100
     f.write(json.dumps(dict(id=x['id'],v=v),separators=(',',':'))+'\n')
     if i%100==0 or i==len(rows):print('feature',i,len(rows),flush=True)
  finally:
   if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
def aya():
 lock=j('followup_lock.json')
 assert sha(D/'aya_deck.json')==lock['aya_deck_sha']
 import torch
 from transformers import AutoModelForCausalLM,AutoTokenizer
 path=D.parent.parent.parent/'models'/'tiny-aya-global'
 assert path.is_dir(),path
 deck=j('aya_deck.json')
 q=[x for x in deck if x['stage']=='qualification'];assert len(q)==20
 core=[x for x in deck if x['stage']=='core']
 separate=[x for x in core if x['task']=='separate']
 assert len(separate)==144
 torch.set_num_threads(5);torch.set_num_interop_threads(1)
 tok=AutoTokenizer.from_pretrained(path,local_files_only=True,trust_remote_code=False)
 tok.padding_side='left'
 if tok.pad_token_id is None:tok.pad_token=tok.eos_token
 m=AutoModelForCausalLM.from_pretrained(path,local_files_only=True,torch_dtype=torch.float32,trust_remote_code=False).eval()
 out('aya_runtime.json',dict(model='Tiny Aya Global local checkpoint',weights={p.name:sha(p) for p in path.glob('*.safetensors')},torch=torch.__version__,cap=16,greedy=True,precision='CPU FP32'))
 eos=m.generation_config.eos_token_id
 eos={eos} if isinstance(eos,int) else set(eos or [tok.eos_token_id])
 import re
 def ff(deck,fn):
  fp=D/fn
  prev=[json.loads(l) for l in fp.read_text().splitlines()] if fp.exists() else []
  assert [x['id'] for x in prev]==[x['id'] for x in deck[:len(prev)]]
  with fp.open('a',encoding='utf8',buffering=1) as f,torch.inference_mode():
   for i in range(len(prev),len(deck),4):
    b=deck[i:i+4]
    ep=[tok.apply_chat_template([{'role':'user','content':x['prompt']}],tokenize=True,add_generation_prompt=True) for x in b]
    enc=tok.pad({'input_ids':ep},padding=True,return_tensors='pt')
    z=m.generate(**enc,do_sample=False,max_new_tokens=16,pad_token_id=tok.pad_token_id)
    for x,ts in zip(b,z[:,enc.input_ids.shape[1]:].tolist()):
     raw=tok.decode(ts,skip_special_tokens=True)
     end=bool(set(ts)&eos)
     ma=re.fullmatch(r'([0-9]+|unknown)[.]?',raw.strip(),re.I) if end else None
     yy=dict(id=x['id'],task=x['task'],raw=raw,stop='eos' if end else 'limit',tokens=ts,exact=bool(ma and ma[1].lower()==x['gold']),answer=ma[1].lower() if ma else None)
     prev.append(yy);f.write(json.dumps(yy)+'\n')
    print(fn,i+len(b),len(deck),flush=True)
  return prev
 qa=ff(q,'aya_qualification.jsonl')
 qual={k:[sum(x['exact'] for x in qa if x['task']==k),sum(x['task']==k for x in qa)] for k in ('source0','source1','ledger','separate','unknown')}
 good=all(g/n>=.9 for g,n in qual.values()) and sum(x['stop']=='limit' for x in qa)<=1
 out('aya_gate.json',dict(qualification=qual,gate=good,decision='all behavioral arms' if good else 'separate-fact screen only; no route/mechanism',stops=dict(C.Counter(x['stop'] for x in qa))))
 ff(core if good else separate,'aya_behavior.jsonl')
if __name__=='__main__':{'freeze':freeze,'feat':feat,'aya':aya}[sys.argv[1]]()

