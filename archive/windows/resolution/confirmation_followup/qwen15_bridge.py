
import followup as F,collections as C,json,subprocess as S,shutil,time,urllib.request as U,re
D=F.D
src=D/'named_source_bridge_deck.json'
if not src.exists():src=F.PILOT/'named_source_bridge_deck.json'
d=json.loads(src.read_text(encoding="utf8"));assert len(d)==32
model=D.parent.parent/'qwen2.5-1.5b-instruct-q4_k_m.gguf';exe=shutil.which('llama-server')
port=18797;host=f'http://127.0.0.1:{port}'
flags=['--host','127.0.0.1','--port',str(port),'-c','1024','-t','3','--device','Vulkan1','-ngl','99','--parallel','1']
prm=dict(n_predict=96,seed=58120,temperature=0,cache_prompt=False,stop=['<|im_end|>'])
F.out('qwen15_bridge_runtime.json',dict(deck=F.sha(src),weight=F.sha(model),flags=flags,params=prm,template='Qwen ChatML with no think tags',status='Postpilot repeat of same 32 diagnostic prompts, not replacement of original gate'))
summary=C.defaultdict(lambda:C.Counter())
with (D/'qwen15_bridge_server.log').open('ab') as log,(D/'qwen15_bridge_native.jsonl').open('x',encoding='utf8',buffering=1) as out:
 proc=S.Popen([exe,'--model',str(model),*flags],stdout=log,stderr=log,creationflags=getattr(S,'CREATE_NO_WINDOW',0))
 try:
  for _ in range(90):
   if proc.poll() is not None:raise RuntimeError('server exited')
   try:
    with U.urlopen(host+'/health',timeout=2) as r:
     if r.status==200:break
   except OSError:time.sleep(1)
  else:raise RuntimeError('server not ready')
  for x in d:
   p='<|im_start|>user\n'+x['prompt']+'<|im_end|>\n<|im_start|>assistant\n'
   req=U.Request(host+'/completion',data=json.dumps(dict(prompt=p,**prm)).encode(),headers={'Content-Type':'application/json'})
   with U.urlopen(req,timeout=90) as r:y=json.load(r)
   out.write(json.dumps(dict(id=x['id'],raw=y['content'],stop=y.get('stop_type'),tokens=y.get('tokens_predicted')))+'\n')
   a=re.fullmatch(r'([0-9]+|unknown)[.]?',y['content'].strip(),re.I) if y.get('stop_type') in ('eos','word') else None
   k=f"{x['past']}:{x['number_only']}"
   summary[k].update(dict(n=1,exact=int(bool(a and a[1].lower()==x['gold'])),unknown=int(bool(a and a[1].lower()=='unknown')),parsed=int(bool(a))))
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
F.out('qwen15_bridge_scores.json',summary)
print(json.dumps(summary))


