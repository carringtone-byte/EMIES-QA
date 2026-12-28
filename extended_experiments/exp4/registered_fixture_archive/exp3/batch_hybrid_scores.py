"""Native full-attention Qwen3 candidate/generation continuation minibatches.
Each row has its own exact prefix KV/first logits. Batch only equal native lengths,
no position shifts, no quantization. Actual backend parity must be checked before use.
"""
import copy, re, math
import torch
from collections import defaultdict
from native_padded_increment import padded_increment

def combine_caches(caches):
    base=copy.copy(caches[0]);ls=[]
    assert len({c.get_seq_length() for c in caches})==1
    assert len({len(c.layers) for c in caches})==1
    for j,l in enumerate(caches[0].layers):
        v=copy.copy(l)
        v.keys=torch.cat([z.layers[j].keys for z in caches],dim=0)
        v.values=torch.cat([z.layers[j].values for z in caches],dim=0)
        ls.append(v)
    base.layers=ls
    return base

@torch.no_grad()
def score_hybrid_requests(r,reqs,batch=3,generation_seeds=(None,),query_pad=1):
    """reqs [(id,e,first,cache),...] -> complete native LP and generated answers.
    Batch cut/direction/candidates together; cache contents are not approximated.
    """
    assert r.m.config.model_type=='qwen3' and all(z.attention_type=='full_attention' for z in r.layers)
    assert len(reqs)>0 and len({q[1]['n'] for q in reqs})==1
    n=reqs[0][1]['n'];out={k:dict(lp={},generated=[]) for k,e,z,c in reqs}
    lookup={k:(e,z,c) for k,e,z,c in reqs}
    assert len(lookup)==len(reqs)
    def advance(cache,toks,depth):
        z,ca=padded_increment(r,cache,toks,n+depth,query_pad)
        r.counts['hybrid_increment_batches']+=1;r.counts['hybrid_increment_rows']+=len(toks)
        return z,ca
    # Candidate complete answer log probabilities, including configured EOS mass.
    items=[(k,v) for k,e,z,c in reqs for v in e['values']]
    for j in range(0,len(items),batch):
        q=items[j:j+batch]
        labels=[lookup[k][0]['labels'][v] for k,v in q]
        logits=torch.stack([lookup[k][1] for k,v in q]);cache=combine_caches([lookup[k][2] for k,v in q])
        scores=[0.]*len(q)
        for depth in range(max(map(len,labels))):
            z=logits.log_softmax(-1)
            toks=[]
            for i,lab in enumerate(labels):
                if depth<len(lab):
                    tok=lab[depth];scores[i]+=float(z[i,tok]);toks.append(tok)
                else:toks.append(r.ends[0])
            logits,cache=advance(cache,toks,depth+1)
            lp=logits.log_softmax(-1)
            for i,lab in enumerate(labels):
                if depth+1==len(lab):scores[i]+=float(torch.logsumexp(lp[i,r.ends],0))
        for (k,v),score in zip(q,scores):out[k]['lp'][v]=score
    # Constrained answer generation, separate from full unconditioned candidate scoring.
    for seed in generation_seeds:
        for j in range(0,len(reqs),batch):
            q=reqs[j:j+batch];logits=torch.stack([z for k,e,z,c in q]);cache=combine_caches([c for k,e,z,c in q])
            toks=[[] for _ in q];finished=[False]*len(q);generators=[]
            for _ in q:
                g=torch.Generator(device=r.dev)
                if seed is not None:g.manual_seed(int(seed))
                generators.append(g)
            for depth in range(6):
                batch_tokens=[]
                for i,(k,e,z,c) in enumerate(q):
                    if finished[i]:batch_tokens.append(r.ends[0]);continue
                    valid=sorted(e['trie'].get(tuple(toks[i]),r.ends));values=torch.tensor(valid,dtype=torch.long,device=r.dev);scores=logits[i,values]
                    k0=int(scores.argmax()) if seed is None else int(torch.multinomial(torch.softmax(scores/.35,0),1,generator=generators[i]))
                    tok=valid[k0];toks[i].append(tok);batch_tokens.append(tok)
                    if tok in r.ends:finished[i]=True
                if all(finished) or depth==5:break
                logits,cache=advance(cache,batch_tokens,depth+1)
            for i,(k,e,z,c) in enumerate(q):
                zz=toks[i];term=bool(zz and zz[-1] in r.ends);raw=r.t.decode(zz[:-1] if term else zz,skip_special_tokens=False);parsed=term and bool(re.fullmatch('[0-9]{1,2}',raw.strip()))
                out[k]['generated'].append(dict(raw=raw,ids=zz,terminated=term,parsed=parsed,correct=parsed and raw.strip()==e['gold'],seed=seed));r.counts['generate']+=1
    for k,e,z,c in reqs:out[k]['score']=r.score_dict(e,out[k]['lp'])
    return out

