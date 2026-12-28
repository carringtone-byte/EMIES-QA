"""Actual native direct full-prefix recomputation after prompt-state intervention.
Independent no-cache greedy control; no future dummy queries. Patches selected
prompt positions on every recomputed full context, leaves generated tail untouched.
"""
import torch,re
from native_runner import hooks
@torch.no_grad()
def patched_recompute_generate(r,e,cut,h,mask,seed=None):
    n=e['n'];zz=[];audit=[];g=torch.Generator(device=r.dev)
    if seed is not None:g.manual_seed(int(seed))
    idx=list(mask)
    def patch(_,ar):
        x=ar[0]
        assert x.shape[1]>=n
        y=x.clone();y[:,idx]=h.to(device=x.device,dtype=x.dtype)[idx]
        return (y,*ar[1:])
    for _ in range(6):
        x=torch.tensor([e['ids']+tuple(zz)],device=r.dev,dtype=torch.long)
        with hooks((r.layers[cut],patch)):
            z=r.m(input_ids=x,attention_mask=torch.ones_like(x),use_cache=False,logits_to_keep=1).logits[0,-1].float()
        audit.append(z.detach().cpu());r.counts['patched_recompute_forward']+=1
        valid=sorted(e['trie'].get(tuple(zz),r.ends));v=torch.tensor(valid,device=r.dev,dtype=torch.long);scores=z[v]
        j=int(scores.argmax()) if seed is None else int(torch.multinomial(torch.softmax(scores/.35,0),1,generator=g))
        tok=valid[j];zz.append(tok)
        if tok in r.ends:break
    term=bool(zz and zz[-1] in r.ends);raw=r.t.decode(zz[:-1] if term else zz,skip_special_tokens=False);parsed=term and bool(re.fullmatch('[0-9]{1,2}',raw.strip()))
    return dict(raw=raw,ids=zz,terminated=term,parsed=parsed,correct=parsed and raw.strip()==e['gold'],seed=seed),audit

