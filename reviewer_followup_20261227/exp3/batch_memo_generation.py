"""Exact native Qwen3 constrained decoding across equal-length prompts and seed draws.
Deduplicate deterministic (prompt,prefix) branches, batch native incremental steps,
retain independent RNG streams. Depth-first chunks bound actual KV cache memory.
Verify actual backend batch greedy parity before treating outputs as scientific.
"""
import copy,time,re,torch
from collections import defaultdict
from batch_hybrid_scores import combine_caches
from native_padded_increment import padded_increment

def split_cache(cache):
    base=cache;out=[];B=cache.layers[0].keys.shape[0]
    for i in range(B):
        row=copy.copy(base);ls=[]
        for l in base.layers:
            z=copy.copy(l);z.keys=l.keys[i:i+1];z.values=l.values[i:i+1];ls.append(z)
        row.layers=ls;out.append(row)
    return out

@torch.no_grad()
def batch_memo_generate(r,es,prefixes,seeds,batch=3,verbose=False,query_pad=1,audit=None):
    assert len(es)==len(prefixes) and len({e['n'] for e in es})==1
    assert all(x.attention_type=='full_attention' for x in r.layers) and r.m.config.model_type=='qwen3'
    n=es[0]['n'];total={j:{} for j in range(len(es))}
    groups=[]
    for j,(e,(first,cache)) in enumerate(zip(es,prefixes)):
        members=[]
        for seed in seeds:
            g=torch.Generator(device=r.dev)
            if seed is not None:g.manual_seed(int(seed))
            members.append((seed,g))
        groups.append(dict(j=j,prefix=(),logits=first,cache=cache,members=members))
    def finish(j,prefix,seed):
        zz=list(prefix);term=bool(zz and zz[-1] in r.ends)
        raw=r.t.decode(zz[:-1] if term else zz,skip_special_tokens=False)
        parsed=term and bool(re.fullmatch('[0-9]{1,2}',raw.strip()))
        total[j][seed]=dict(raw=raw,ids=zz,terminated=term,parsed=parsed,correct=parsed and raw.strip()==es[j]['gold'],seed=seed)
        r.counts['generate']+=1
    def step(gr,depth):
        children=[]
        for q in gr:
            j=q['j'];pref=q['prefix'];logits=q['logits'];e=es[j];mapped=defaultdict(list)
            if audit is not None and j==0:audit[pref]=logits.detach().cpu().clone()
            valid=sorted(e['trie'].get(pref,r.ends));v=torch.tensor(valid,device=r.dev,dtype=torch.long);scores=logits[v]
            for seed,g in q['members']:
                idx=int(scores.argmax()) if seed is None else int(torch.multinomial(torch.softmax(scores/.35,0),1,generator=g))
                tok=valid[idx];new=pref+(tok,)
                if tok in r.ends or depth+1==6:finish(j,new,seed)
                else:mapped[tok].append((seed,g))
            for tok,members in mapped.items():children.append(dict(j=j,prefix=pref+(tok,),parent=q['cache'],tok=tok,members=members))
        for i in range(0,len(children),batch):
            ch=children[i:i+batch]
            if verbose:print('CONTINUATION START depth',depth+1,'unique branches',len(ch),'total active branches',len(children),flush=True)
            tic=time.monotonic();cache=combine_caches([x['parent'] for x in ch])
            logits,out_cache=padded_increment(r,cache,[x['tok'] for x in ch],n+depth+1,query_pad)
            r.counts['batch_memo_increment_batches']+=1;r.counts['batch_memo_increment_rows']+=len(ch)
            if verbose:print('CONTINUATION DONE depth',depth+1,'batch',len(ch),'query_pad',query_pad,'seconds',round(time.monotonic()-tic,2),flush=True)
            rows=split_cache(out_cache)
            nextgroups=[dict(j=x['j'],prefix=x['prefix'],logits=logits[ii],cache=rows[ii],members=x['members']) for ii,x in enumerate(ch)]
            step(nextgroups,depth+1)
    step(groups,0)
    assert all(set(x)==set(seeds) for x in total.values())
    return [[total[j][seed] for seed in seeds] for j in range(len(es))]


@torch.no_grad()
def native_greedy_logits(r,e,use_cache=True):
    """Independent Hugging Face greedy generation retaining exact raw token logits."""
    n=e['n']
    def allowed(_,x):return sorted(e['trie'].get(tuple(x[n:].tolist()),r.ends))
    z=r.m.generate(input_ids=e['x'],attention_mask=torch.ones_like(e['x']),do_sample=False,
        eos_token_id=r.ends,pad_token_id=r.t.eos_token_id,max_new_tokens=6,prefix_allowed_tokens_fn=allowed,
        use_cache=use_cache,return_dict_in_generate=True,output_logits=True)
    zz=z.sequences[0,n:].tolist();term=bool(zz and zz[-1] in r.ends);raw=r.t.decode(zz[:-1] if term else zz,skip_special_tokens=False);parsed=term and bool(re.fullmatch('[0-9]{1,2}',raw.strip()))
    return dict(raw=raw,ids=zz,terminated=term,parsed=parsed,correct=parsed and raw.strip()==e['gold'],seed=None),[x[0].float().cpu() for x in z.logits]

def compare_greedy_logits(r,e,observed,reference,audit,ref_logits,tol=.06):
    """Check no-future-leakage/backend rounding on each actual generated prefix."""
    details=[]
    for i,z in enumerate(ref_logits):
        prefix=tuple(reference['ids'][:i])
        if prefix not in audit:break
        q=audit[prefix]
        valid=sorted(e['trie'].get(prefix,r.ends));p0=z.log_softmax(-1);p1=q.log_softmax(-1)
        details.append(dict(prefix=list(prefix),valid_tokens=valid,valid_logp_max_abs=float((p0[valid]-p1[valid]).abs().max()),full_vocab_logp_max_abs=float((p0-p1).abs().max()),full_raw_logit_max_abs=float((z-q).abs().max())))
    generation_ok=observed['ids']==reference['ids'] and observed['terminated']==reference['terminated']
    return dict(generation_exact=generation_ok,complete_logit_prefixes=len(details)==len(ref_logits),valid_logp_tolerance=tol,details=details,passed=generation_ok and len(details)==len(ref_logits) and max((x['valid_logp_max_abs'] for x in details),default=float('inf'))<=tol)

@torch.no_grad()
def batch_recompute_generate(r,es,seeds,batch=3,verbose=False,audit=None):
    """Canonical native autoregressive generation with whole-context recomputation
    on actual prefix at every step; no one-token KV/GEMV and no dummy inputs.
    """
    assert len({e['n'] for e in es})==1
    out={j:{} for j in range(len(es))};groups=[]
    for j,e in enumerate(es):
        mm=[]
        for seed in seeds:
            g=torch.Generator(device=r.dev)
            if seed is not None:g.manual_seed(int(seed))
            mm.append((seed,g))
        groups.append((j,(),mm))
    for depth in range(6):
        nextgroups=[]
        for off in range(0,len(groups),batch):
            qq=groups[off:off+batch]
            if not qq:continue
            t0=time.monotonic()
            x=torch.tensor([es[j]['ids']+pref for j,pref,mem in qq],device=r.dev,dtype=torch.long)
            if verbose:print('RECOMPUTE START depth',depth,'rows',len(qq),'tokens',x.shape[-1],flush=True)
            z=r.m(input_ids=x,attention_mask=torch.ones_like(x),use_cache=False,logits_to_keep=1).logits[:,-1].float()
            r.counts['recompute_generation_forward_batches']+=1;r.counts['recompute_generation_forward_rows']+=len(qq)
            if verbose:print('RECOMPUTE DONE depth',depth,'seconds',round(time.monotonic()-t0,2),flush=True)
            for i,(j,pref,mem) in enumerate(qq):
                if audit is not None and j==0:audit[pref]=z[i].detach().cpu().clone()
                e=es[j];valid=sorted(e['trie'].get(pref,r.ends));scores=z[i,torch.tensor(valid,device=r.dev,dtype=torch.long)];ch=defaultdict(list)
                for seed,g in mem:
                    k=int(scores.argmax()) if seed is None else int(torch.multinomial(torch.softmax(scores/.35,0),1,generator=g))
                    tok=valid[k];zz=pref+(tok,)
                    if tok in r.ends or depth==5:
                        term=tok in r.ends;raw=r.t.decode(zz[:-1] if term else zz,skip_special_tokens=False);parsed=term and bool(re.fullmatch('[0-9]{1,2}',raw.strip()))
                        out[j][seed]=dict(raw=raw,ids=list(zz),terminated=term,parsed=parsed,correct=parsed and raw.strip()==e['gold'],seed=seed);r.counts['generate']+=1
                    else:ch[tok].append((seed,g))
                nextgroups.extend((j,pref+(tok,),mms) for tok,mms in ch.items())
        groups=nextgroups
        if not groups:break
    assert all(set(v)==set(seeds) for v in out.values())
    return [[out[j][s] for s in seeds] for j in range(len(es))]
