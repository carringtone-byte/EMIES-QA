
import json,pathlib as P,numpy as N,collections as C,sys,hashlib
ROOT=P.Path(__file__).resolve().parent
def load(s):return json.loads((ROOT/s).read_text())
lock=load('followup_lock.json')
d=load('seed_features_deck.json')
packed=ROOT/'qwen_frozen_features_fp32.npz'
if packed.exists():
 file=N.load(packed,allow_pickle=False)
 assert [x['id'] for x in d]==file['ids'].tolist()
 v=file['v']
else:
 r=[json.loads(l) for l in (ROOT/'qwen_frozen_features.jsonl').read_text().splitlines()]
 assert [x['id'] for x in d]==[x['id'] for x in r]
 v=N.array([y['v'] for y in r],dtype=N.float32)
 N.savez_compressed(packed,ids=N.array([x['id'] for x in d]),v=v)
assert v.dtype==N.float32 and N.isfinite(v).all()
y=N.array([x['label'] for x in d]); tr=N.array([i for i,x in enumerate(d) if x['split']=='train'])
ho=N.array([i for i,x in enumerate(d) if x['split']=='holdout'])
pi=N.array([i for i,x in enumerate(d) if x['split']=='pilot'])
assert set(d[i]['family'] for i in tr).isdisjoint(d[i]['family'] for i in ho)
def acc(p,ix):return [int((p[ix]==y[ix]).sum()),int(len(ix))]
def indexes(ix,name):return N.array([i for i in ix if d[i]['task']==name],dtype=int)
def measure(pred,ix):
 q={k:acc(pred,indexes(ix,k)) for k in ('official','ledger','separate')}
 q['all']=acc(pred,ix);return q
def scope(p):
 out={}
 for cue in (0,1,2):
  for s in (0,1):
   subset=N.array([i for i in pi if d[i]['scope']==s and d[i]['cue']==cue and d[i]['task']=='separate'],dtype=int)
   out[f'{s}:{cue}']=acc(p,subset)
 return out
def trained(seed,shuffled=False):
 rng=N.random.default_rng(seed)
 center=v[tr].mean(axis=0);scale=N.maximum(v[tr].std(axis=0),.01)
 X=N.clip((v-center)/scale,-6,6).astype(N.float32)
 # Independently initialized rank-four bottleneck above frozen features.
 a=(rng.normal(size=(X.shape[1],4))*.025).astype(N.float32)
 b=(rng.normal(size=(4,5))*.15).astype(N.float32)
 c=N.zeros(5,dtype=N.float32)
 params=[a,b,c]; mm=[N.zeros_like(t) for t in params]; vv=[N.zeros_like(t) for t in params]
 lab=y.copy()
 if shuffled:lab[tr]=rng.permutation(lab[tr])
 alpha=1/N.bincount(lab[tr],minlength=5)[lab[tr]]
 first_hash=hashlib.sha256(a.tobytes()+b.tobytes()+c.tobytes()).hexdigest()
 losses={}
 for step in range(1,141):
  ii=rng.choice(tr,size=48,replace=True,p=alpha/alpha.sum())
  Xb=X[ii];h=N.tanh(Xb@a);z=h@b+c
  z-=z.max(axis=1,keepdims=True);prob=N.exp(z);prob/=prob.sum(axis=1,keepdims=True)
  if step in (1,20,70,140): losses[step]=float(-N.log(prob[N.arange(len(ii)),lab[ii]]+1e-9).mean())
  prob[N.arange(len(ii)),lab[ii]]-=1; prob/=len(ii)
  gg=[Xb.T@((prob@b.T)*(1-h*h))+.0002*a,h.T@prob+.0002*b,prob.sum(axis=0)]
  for i,(w,g) in enumerate(zip(params,gg)):
   mm[i]=.9*mm[i]+.1*g; vv[i]=.999*vv[i]+.001*g*g
   w-=.003*(mm[i]/(1-.9**step))/(N.sqrt(vv[i]/(1-.999**step))+1e-8)
 prediction=N.argmax(N.tanh(X@a)@b+c,axis=1)
 tag=f'{seed}'+('_shuffled' if shuffled else '')
 N.savez_compressed(ROOT/f'readout_seed_{tag}.npz',a=a,b=b,c=c,center=center,scale=scale)
 return dict(seed=seed,shuffled_training_labels=shuffled,init_hash=first_hash,weight_hash=hashlib.sha256(a.tobytes()+b.tobytes()+c.tobytes()).hexdigest(),training_steps=140,batch_losses=losses,
             train=measure(prediction,tr),heldout_two_families=measure(prediction,ho),prior_pilot=measure(prediction,pi),prior_pilot_separate_by_arm=scope(prediction),predictions=prediction.tolist())
results=[]
for seed in lock['train_seeds']:
 rr=trained(seed);results.append(rr)
 print(seed,rr['heldout_two_families'],rr['prior_pilot'],flush=True)
null=[trained(seed,True) for seed in lock['train_seeds']]
base=N.array([{'official':4,'ledger':2,'separate':3}[x['task']] for x in d])
summary=dict(what='Frozen-Qwen external classifier over five oracle-indexed answer roles, not LM adapter or base-model training. Training randomness only. Role choice is mapped by the task fixture; do not compare exact text generation directly.',
 train_n=len(tr),test_n=len(ho),prior_pilot_n=len(pi),task_only_baseline=dict(heldout_two_families=measure(base,ho),prior_pilot=measure(base,pi)),trained=results,shuffled=null)
for split in ('heldout_two_families','prior_pilot'):
 summary[split+'_mean_sd']={k:[float(N.mean([r[split][k][0]/r[split][k][1] for r in results])),float(N.std([r[split][k][0]/r[split][k][1] for r in results],ddof=1))] for k in ('all','official','ledger','separate')}
(ROOT/'seed_readout_results.json').write_text(json.dumps(summary,indent=2))

