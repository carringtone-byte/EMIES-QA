import sys,hashlib,json,pathlib,time,os
import numpy as np
import torch
from run_cloud_digit_panel import D, Engine, sha, dump, SEEDS
name=sys.argv[1]; threads=int(sys.argv[2])
torch.set_num_threads(threads); torch.set_num_interop_threads(1)
p=D/'data'/'seed_features_deck.json'
prot=json.loads((D/'data'/'followup_lock.json').read_text())
d=[r for r in json.loads(p.read_text()) if r['split'] in ('train','holdout')]
assert len(d)==432
assert prot['train_seeds']==SEEDS
assert sha(p)==prot['synthetic_seed_data_sha']
tr=np.array([i for i,x in enumerate(d) if x['split']=='train'])
te=np.array([i for i,x in enumerate(d) if x['split']=='holdout'])
assert len(tr)==360 and len(te)==72
assert set(d[i]['family'] for i in tr).isdisjoint(d[i]['family'] for i in te)
o=D/f'{name}_heads';o.mkdir(exist_ok=True)
cached=o/'features.jsonl'; feat=[json.loads(l) for l in cached.read_text().splitlines()] if cached.exists() else []
assert [r['id'] for r in feat]==[x['id'] for x in d[:len(feat)]]
dump(o/'run_lock.json',dict(seed_deck_sha256=sha(p),tuning='none; existing frozen splits; 140 steps 48/case class-balanced per-step draws; rank-four tanh bottleneck; fixed Adam plus L2 recipe',seeds=SEEDS,training_target='five role indices; external head above frozen final-token normalized states; not LM training, not Kiswahili data',controls='same seeds with labels shuffled on train only; retain task type baseline'))
@torch.inference_mode()
def extract():
 e=Engine(name,persist=False)
 if name=='KW5': norm=e.m.final_norm
 elif name=='MORENA': norm=e.m.norm
 else: norm=e.m.model.norm
 last=[None]
 def tap(_,nn,y):
  last[0]=y[0,-1].float().cpu().numpy().tolist()
 anchor=norm.register_forward_hook(tap)
 start=time.monotonic()
 with cached.open('a',buffering=1,encoding='utf-8') as f:
  for i,r in enumerate(d[len(feat):],len(feat)+1):
   body=r['prompt']
   if name=='KW5': ids=[1]+e.encode(f'<|user|>\n{body}<|end|>\n<|assistant|>\n')
   else:
    t=e.tk.apply_chat_template([dict(role='user',content=body)],add_generation_prompt=True,tokenize=False)
    ids=e.tk.encode(t,add_special_tokens=False)
   e.forward(ids)
   assert last[0] is not None and len(last[0])>100
   x=dict(id=r['id'],v=last[0]);f.write(json.dumps(x,separators=(',',':'))+'\n');f.flush();feat.append(x);last[0]=None
   if i%20==0 or i==432:print(name,'head features',i,round(time.monotonic()-start,2),flush=True)
 anchor.remove()
if len(feat)<len(d):extract()
v=np.array([x['v'] for x in feat],dtype=np.float32)
assert np.isfinite(v).all() and np.mean(v.std(0))>0
y=np.array([x['label'] for x in d])
np.savez_compressed(o/'features.npz',ids=np.array([r['id'] for r in feat]),v=v)
center=v[tr].mean(0); scale=np.maximum(v[tr].std(0),.01)
X=np.clip((v-center)/scale,-6,6).astype(np.float32)
def measure(p,ix):
 ids={k:np.array([i for i in ix if d[i]['task']==k],dtype=np.int64) for k in ('official','ledger','separate')}
 ids['all']=ix
 return {k:[int((p[i]==y[i]).sum()),len(i)] for k,i in ids.items()}
rows=[]
for shuffle in (False,True):
 for seed in SEEDS:
  rng=np.random.default_rng(seed)
  a=(rng.normal(size=(X.shape[1],4))*.025).astype(np.float32)
  b=(rng.normal(size=(4,5))*.15).astype(np.float32)
  c=np.zeros(5,dtype=np.float32)
  ps=[a,b,c];m=[np.zeros_like(t) for t in ps];V=[np.zeros_like(t) for t in ps]
  hd=lambda:hashlib.sha256(b''.join(t.tobytes() for t in ps)).hexdigest()
  before=hd(); lab=y.copy()
  if shuffle:lab[tr]=rng.permutation(lab[tr])
  alpha=1/np.bincount(lab[tr],minlength=5)[lab[tr]]
  for step in range(1,141):
   ix=rng.choice(tr,size=48,replace=True,p=alpha/alpha.sum())
   q=X[ix];j=np.tanh(q@a);u=j@b+c;u-=u.max(axis=1,keepdims=True)
   z=np.exp(u);z/=z.sum(axis=1,keepdims=True);z[np.arange(len(ix)),lab[ix]]-=1;z/=len(ix)
   for k,(w,g) in enumerate(zip(ps,[q.T@((z@b.T)*(1-j*j))+.0002*a,j.T@z+.0002*b,z.sum(axis=0)])):
    m[k]=.9*m[k]+.1*g;V[k]=.999*V[k]+.001*g*g
    w-=.003*(m[k]/(1-.9**step))/(np.sqrt(V[k]/(1-.999**step))+1e-8)
  pred=np.argmax(np.tanh(X@a)@b+c,axis=1)
  np.savez_compressed(o/(str(seed)+('-shuffle' if shuffle else '')+'.npz'),a=a,b=b,c=c,center=center,scale=scale)
  rows.append(dict(seed=seed,shuffled=shuffle,init_hash=before,weight_hash=hd(),train=measure(pred,tr),heldout=measure(pred,te),heldout_predictions=pred[te].tolist()))
baseline=np.array([{'official':4,'ledger':2,'separate':3}[r['task']] for r in d])
def summary(shuffle):
 out={}
 for k in ('all','official','ledger','separate'):
  z=[r['heldout'][k][0]/r['heldout'][k][1] for r in rows if r['shuffled']==shuffle]
  out[k]=[float(np.mean(z)),float(np.std(z,ddof=1))]
 return out
report=dict(model=name,rows=rows,task_baseline=measure(baseline,te),holdout_mean_sd=summary(False),permuted_mean_sd=summary(True))
dump(o/'scores.json',report)
print(name,'HEAD RESULTS',json.dumps(report['holdout_mean_sd']),flush=True)

