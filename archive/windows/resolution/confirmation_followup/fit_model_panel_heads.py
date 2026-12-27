import collections,hashlib,json,pathlib,shutil,subprocess,sys,os,traceback
import numpy as np
import run_primary_model_panel as P
D=P.D; O=P.O
records=json.loads((D/'seed_features_deck.json').read_text(encoding='utf8'))
records=[r for r in records if r['split'] in ('train','holdout')]
assert len(records)==432 and sum(r['split']=='train' for r in records)==360
p=O/'seed-training-protocol.json'
prot=dict(seeds=P.seeds,train_deck=P.sha(D/'seed_features_deck.json'),train_count=360,heldout_count=72,pooling='last token, unnormalized frozen features',target='five oracle-indexed roles, not free generation',preprocessing='z-score on train only, clip [-6,6]',fit='independent rank-four tanh heads, same Adam schedule, 140 updates, class-balanced bootstrap minibatches',test='two frozen English-only authored families; not a Kiswahili result or retraining base models',control='matched label permutation per seed')
if p.exists():assert json.loads(p.read_text(encoding='utf8'))==prot
else:P.write(p,prot)
target=np.array([x['label'] for x in records])
tr=np.array([i for i,r in enumerate(records) if r['split']=='train']);te=np.array([i for i,r in enumerate(records) if r['split']=='holdout'])
assert {records[i]['family'] for i in tr}.isdisjoint({records[i]['family'] for i in te})
def measure(pred,subset):
 ind={j:[i for i in subset if records[i]['task']==j] for j in ('official','ledger','separate')};ind['all']=subset
 return {j:[int((pred[idx]==target[idx]).sum()),int(len(idx))] for j,idx in ind.items()}
def fitmodel(model):
 w=P.model_paths[model];assert w.exists(),w.name
 key=model.replace('.','_')
 fold=O/f'{key}.heads';fold.mkdir(exist_ok=True)
 meta=O/f'{key}.runtime.json'
 h=P.sha(w)
 if meta.exists():assert json.loads(meta.read_text(encoding='utf8'))['sha256']==h
 feat=fold/'features.jsonl'
 cached=[json.loads(l) for l in feat.read_text(encoding='utf-8').splitlines()] if feat.exists() else []
 assert [r['id'] for r in cached]==[r['id'] for r in records[:len(cached)]]
 if len(cached)<len(records):
  flags=P.flags+['--embeddings','--pooling','last','--embd-normalize','-1']
  P.write(fold/'engine.json',dict(checkpoint=h,flags=flags))
  with (fold/'embedding_server.log').open('ab') as log,feat.open('a',encoding='utf-8',buffering=1) as f:
   proc=subprocess.Popen([P.exe,'--model',str(w),*flags],stdout=log,stderr=log,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   try:
    P.wait(proc)
    for ix,r in enumerate(records[len(cached):],1+len(cached)):
     prompt=P.render(model,r['prompt'],'')
     data=P.request('/v1/embeddings',dict(input=prompt,encoding_format='float'))
     vec=data['data'][0]['embedding']; assert len(vec)>100
     row=dict(id=r['id'],v=vec)
     f.write(json.dumps(row,separators=(',',':'))+'\n');cached.append(row)
     if ix%100==0:print(model,'features',ix,flush=True)
   finally:
    if proc.poll() is None:proc.terminate();proc.wait(timeout=15)
 V=np.array([r['v'] for r in cached],dtype=np.float32)
 assert len(V)==432 and np.isfinite(V).all() and np.mean(V.std(axis=0))>0
 np.savez_compressed(fold/'features.npz',ids=np.array([r['id'] for r in cached]),v=V)
 center=V[tr].mean(axis=0);scale=np.maximum(V[tr].std(axis=0),.01)
 X=np.clip((V-center)/scale,-6,6).astype(np.float32)
 rows=[]
 for shuffled in (False,True):
  for seed in P.seeds:
   rng=np.random.default_rng(seed)
   a=(rng.normal(size=(X.shape[1],4))*.025).astype(np.float32)
   b=(rng.normal(size=(4,5))*.15).astype(np.float32)
   c=np.zeros(5,dtype=np.float32)
   params=[a,b,c];m=[np.zeros_like(t) for t in params];v=[np.zeros_like(t) for t in params]
   init=hashlib.sha256(b''.join(p.tobytes() for p in params)).hexdigest()
   y=target.copy()
   if shuffled:y[tr]=rng.permutation(y[tr])
   prob=1/np.bincount(y[tr],minlength=5)[y[tr]]
   for step in range(1,141):
    ix=rng.choice(tr,size=48,replace=True,p=prob/prob.sum())
    q=X[ix]; j=np.tanh(q@a); u=j@b+c;u-=u.max(axis=1,keepdims=True)
    z=np.exp(u);z/=z.sum(axis=1,keepdims=True);z[np.arange(len(ix)),y[ix]]-=1;z/=len(ix)
    grads=[q.T@((z@b.T)*(1-j*j))+.0002*a,j.T@z+.0002*b,z.sum(axis=0)]
    for i,(wgt,g) in enumerate(zip(params,grads)):
     m[i]=.9*m[i]+.1*g;v[i]=.999*v[i]+.001*g*g
     wgt-=.003*(m[i]/(1-.9**step))/(np.sqrt(v[i]/(1-.999**step))+1e-8)
   p=np.argmax(np.tanh(X@a)@b+c,axis=1)
   np.savez_compressed(fold/(str(seed)+('-shuffle' if shuffled else '')+'.npz'),a=a,b=b,c=c,center=center,scale=scale)
   rows.append(dict(seed=seed,shuffled=shuffled,init=init,weight=hashlib.sha256(b''.join(p.tobytes() for p in params)).hexdigest(),train=measure(p,tr),heldout=measure(p,te),heldout_predictions=p[te].tolist()))
 baseline=np.array([{'official':4,'ledger':2,'separate':3}[x['task']] for x in records])
 def spread(task,shuffle):
  p=[r['heldout'][task][0]/r['heldout'][task][1] for r in rows if r['shuffled']==shuffle]
  return [float(np.mean(p)),float(np.std(p,ddof=1))]
 summary=dict(model=model,checkpoint=h,result=rows,baseline=measure(baseline,te),mean_sd={task:spread(task,False) for task in ('all','official','ledger','separate')},shuffle_mean_sd={task:spread(task,True) for task in ('all','official','ledger','separate')})
 P.write(fold/'fit_scores.json',summary)
 print(model,'DONE five new head fits',summary['mean_sd'],flush=True)
for model in (sys.argv[1:] or P.panel):
 try:fitmodel(model)
 except Exception as e: print('BLOCKED heads',model,repr(e),flush=True);traceback.print_exc()

