
import followup as F
import collections as C,json,re,shutil,subprocess as S,sys,time,urllib.request as U
D=F.D
model=D.parent.parent/'qwen2.5-1.5b-instruct-q4_k_m.gguf'
assert model.is_file()
exe=shutil.which('llama-server'); assert exe
rows=F.j('aya_deck.json')
assert len(rows)==452 and F.sha(D/'aya_deck.json')==F.j('followup_lock.json')['aya_deck_sha']
prm=dict(n_predict=96,seed=58120,temperature=0,cache_prompt=False,stop=['<|im_end|>'])
host='http://127.0.0.1:18795'
flags=['--host','127.0.0.1','--port','18795','-c','1024','-t','3','--device','Vulkan1','-ngl','99','--parallel','1']
F.out('qwen15_runtime.json',dict(model='Qwen2.5-1.5B-Instruct Q4_K_M',weight_sha256=F.sha(model),deck_sha256=F.sha(D/'aya_deck.json'),flags=flags,completion=prm,template='native Qwen ChatML user/assistant, no think tags',status='Additional within-Qwen checkpoint, development, not independently trained seed or a replacement for prespecified Gemma'))
out=D/'qwen15_native.jsonl'
prev=[json.loads(l)['id'] for l in out.read_text().splitlines()] if out.exists() else []
assert prev==[x['id'] for x in rows[:len(prev)]]
with (D/'qwen15_server.log').open('ab') as log:
 proc=S.Popen([exe,'--model',str(model),*flags],stdout=log,stderr=log,creationflags=getattr(S,'CREATE_NO_WINDOW',0))
 try:
  for _ in range(90):
   if proc.poll() is not None:raise RuntimeError('server exited')
   try:
    with U.urlopen(host+'/health',timeout=2) as r:
     if r.status==200:break
   except OSError:time.sleep(1)
  else:raise RuntimeError('server not ready')
  with out.open('a',encoding='utf8',buffering=1) as f:
   for i,x in enumerate(rows[len(prev):],len(prev)+1):
    prompt='<|im_start|>user\n'+x['prompt']+'<|im_end|>\n<|im_start|>assistant\n'
    req=U.Request(host+'/completion',data=json.dumps(dict(prompt=prompt,**prm)).encode(),headers={'Content-Type':'application/json'})
    with U.urlopen(req,timeout=90) as r:y=json.load(r)
    f.write(json.dumps(dict(id=x['id'],raw=y['content'],stop=y.get('stop_type'),tokens=y.get('tokens_predicted')))+'\n')
    if i%48==0 or i==len(rows):print('Qwen2.5',i,len(rows),flush=True)
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)

