"""Qwen3 exact partial prompt-state intervention: native lower K/V and recomputed
upper suffix prefix. No position mapping, no approximation. Verify direct prehook.
"""
import copy,inspect
from pathlib import Path
import torch
from transformers.cache_utils import DynamicCache
from native_runner import hooks

@torch.no_grad()
def capture_prefix_states(r,e,cuts=None,disk=None):
    cuts=list(range(len(r.layers))) if cuts is None else sorted(set(cuts));states={}
    def hook(j):
        def f(_,ar):
            h=ar[0][0].detach().cpu()
            if disk:
                p=Path(disk)/f'cut{j}.pt';p.parent.mkdir(parents=True,exist_ok=True);torch.save(h,p);states[j]=p
            else:states[j]=h.clone()
        return f
    with hooks(*[(r.layers[j],hook(j)) for j in cuts]):
        pre=r.causal_prefix(e)
    return pre,states

@torch.no_grad()
def suffix_prefix(r,e,recipient_prefix,recipient_state,donor_state,cut,mask):
    from transformers.masking_utils import create_causal_mask
    assert r.m.config.model_type=='qwen3' and all(z.attention_type=='full_attention' for z in r.layers)
    assert recipient_state.shape==donor_state.shape and recipient_state.shape[0]==e['n']
    idx=list(mask);rf,rc=recipient_prefix
    # Native bitwise identity is a certificate; no fabricated additional forward.
    if not idx or torch.equal(recipient_state[idx],donor_state[idx]):
        return (rf,rc),dict(identity=True,changed_positions=0)
    h=recipient_state.clone();h[idx]=donor_state[idx]
    x=h.to(device=r.dev,dtype=r.m.get_input_embeddings().weight.dtype).unsqueeze(0)
    cfg=r.m.model.config;pos=torch.arange(x.shape[1],device=x.device);pids=pos[None]
    kw=dict(config=cfg,attention_mask=None,cache_position=pos,past_key_values=None,position_ids=pids)
    kw['inputs_embeds' if 'inputs_embeds' in inspect.signature(create_causal_mask).parameters else 'input_embeds']=x
    causal=create_causal_mask(**kw);rotary=r.m.model.rotary_emb(x,pids)
    upper=DynamicCache(config=cfg)
    for layer in r.layers[cut:]:
        x=layer(x,attention_mask=causal,position_embeddings=rotary,position_ids=pids,cache_position=pos,past_key_values=upper,use_cache=True)
        if isinstance(x,tuple):x=x[0]
    first=r.m.lm_head(r.m.model.norm(x)[:,-1:])[0,-1].float()
    mixed=copy.copy(rc)
    mixed.layers=list(rc.layers[:cut])+list(upper.layers[cut:])
    assert mixed.get_seq_length()==e['n'] and all(z.get_seq_length()==e['n'] for z in mixed.layers)
    r.counts['partial_suffix_prefix']+=1
    return (first,mixed),dict(identity=False,changed_positions=int((recipient_state[idx]!=donor_state[idx]).any(dim=-1).sum()))

