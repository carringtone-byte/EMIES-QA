"""Re-fit published external heads from archived float32 frozen embeddings, no base-model inference."""
import os
for name in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[name]='1'
import argparse, json, hashlib
from pathlib import Path
import numpy as np
from reproduce import C, P, CLOUD, SEEDS
records=[r for r in json.loads((C/'seed_features_deck.json').read_text(encoding='utf8')) if r['split'] in ('train','holdout')]
tr=np.array([i for i,r in enumerate(records) if r['split']=='train'])
te=np.array([i for i,r in enumerate(records) if r['split']=='holdout'])
target=np.array([r['label'] for r in records])
assert len(tr)==360 and len(te)==72 and {records[i]['family'] for i in tr}.isdisjoint({records[i]['family'] for i in te})
def fit(V,seed,shuffle):
    center=V[tr].mean(axis=0); scale=np.maximum(V[tr].std(axis=0),.01)
    X=np.clip((V-center)/scale,-6,6).astype(np.float32)
    rng=np.random.default_rng(seed)
    a=(rng.normal(size=(X.shape[1],4))*.025).astype(np.float32)
    b=(rng.normal(size=(4,5))*.15).astype(np.float32)
    c=np.zeros(5,dtype=np.float32)
    params=[a,b,c];m=[np.zeros_like(t) for t in params];v=[np.zeros_like(t) for t in params]
    init=hashlib.sha256(b''.join(p.tobytes() for p in params)).hexdigest()
    y=target.copy()
    if shuffle:y[tr]=rng.permutation(y[tr])
    prob=1/np.bincount(y[tr],minlength=5)[y[tr]]
    for step in range(1,141):
        ix=rng.choice(tr,size=48,replace=True,p=prob/prob.sum())
        q=X[ix]; j=np.tanh(q@a); u=j@b+c;u-=u.max(axis=1,keepdims=True)
        z=np.exp(u);z/=z.sum(axis=1,keepdims=True);z[np.arange(len(ix)),y[ix]]-=1;z/=len(ix)
        grads=[q.T@((z@b.T)*(1-j*j))+.0002*a,j.T@z+.0002*b,z.sum(axis=0)]
        for i,(wgt,g) in enumerate(zip(params,grads)):
            m[i]=.9*m[i]+.1*g;v[i]=.999*v[i]+.001*g*g
            wgt-=.003*(m[i]/(1-.9**step))/(np.sqrt(v[i]/(1-.999**step))+1e-8)
    pred=np.argmax(np.tanh(X@a)@b+c,axis=1)
    return init,pred[te].tolist(),int((pred[te]==target[te]).sum()),hashlib.sha256(b''.join(p.tobytes() for p in params)).hexdigest()
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--model',default='Qwen2_5-0_5B');args=ap.parse_args()
    dirs=(sorted(P.glob('*.heads'))+sorted(CLOUD.glob('*_heads'))) if args.model=='all' else [P/(args.model+'.heads')]
    for d in dirs:
        z=np.load(d/'features.npz',allow_pickle=False)
        assert z['ids'].tolist()==[r['id'] for r in records],d.name
        cloud=d.name.endswith('_heads')
        archive=json.loads((d/('scores.json' if cloud else 'fit_scores.json')).read_text(encoding='utf8'))['rows' if cloud else 'result']
        result=[]
        for shuffle in (False,True):
            for seed in SEEDS:
                init,pred,num,h=fit(z['v'].astype(np.float32),seed,shuffle)
                orig=next(x for x in archive if x['seed']==seed and x['shuffled']==shuffle)
                assert init==orig['init_hash' if cloud else 'init']
                fitted=np.load(d/(str(seed)+('-shuffle' if shuffle else '')+'.npz'),allow_pickle=False)
                saved_pred=np.argmax(np.tanh(np.clip((z['v']-fitted['center'])/fitted['scale'],-6,6)@fitted['a'])@fitted['b']+fitted['c'],axis=1)[te].tolist()
                result.append({'seed':seed,'shuffled':shuffle,'correct':num,'archived_correct':orig['heldout']['all'][0],'predictions_identical':pred==orig['heldout_predictions'],'weights_identical':h==orig['weight_hash' if cloud else 'weight'],'saved_head_predictions_identical':saved_pred==orig['heldout_predictions']})
        print(d.name,json.dumps(result,indent=2))
if __name__=='__main__':main()

