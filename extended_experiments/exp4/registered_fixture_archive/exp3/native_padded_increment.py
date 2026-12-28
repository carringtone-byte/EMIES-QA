"""Exact causal future-query padding for pathological single-token native BF16 kernels.
Only Qwen3 ordinary full attention. Future dummy queries are never considered model
outputs; take first actual query logit and crop all dummy K/V. Verify against direct
actual native single-token continuation and report any numerical difference.
"""
import torch

@torch.no_grad()
def padded_increment(r,cache,tokens,expected_length,query_pad=16):
    assert r.m.config.model_type=='qwen3' and all(z.attention_type=='full_attention' for z in r.layers)
    assert cache.get_seq_length()==expected_length-1
    q=int(query_pad);assert q>=1
    B=len(tokens);x=torch.full((B,q),r.ends[0],device=r.dev,dtype=torch.long);x[:,0]=torch.tensor(tokens,device=r.dev,dtype=torch.long)
    # Actual first query's causal mask forbids every appended future dummy.
    total=expected_length-1+q
    keep=1 if q==1 else torch.tensor([0],device=r.dev,dtype=torch.long)
    zz=r.m(input_ids=x,attention_mask=torch.ones((B,total),device=r.dev,dtype=torch.long),past_key_values=cache,use_cache=True,logits_to_keep=keep)
    assert zz.logits.shape[1]==1
    out=zz.logits[:,0].float();ca=zz.past_key_values
    if q>1:ca.crop(expected_length)
    assert ca.get_seq_length()==expected_length and all(z.get_seq_length()==expected_length for z in ca.layers)
    r.counts['padded_native_increment_batches']+=1;r.counts['padded_native_increment_actual_rows']+=B;r.counts['padded_native_increment_dummy_rows']+=B*(q-1)
    return out,ca

