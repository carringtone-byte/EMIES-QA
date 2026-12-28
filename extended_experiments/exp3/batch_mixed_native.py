"""Optional masked-left-padding native Qwen3 generation over mixed logical lengths.
Physical cache lengths common; actual positions explicit per row and pad mask zero.
No text alteration; require actual singleton raw valid-token LP + exact output gate.
Not usable for activation patching across unequal native prompt lengths.
"""
import copy,time,re,torch
from collections import defaultdict
from batch_hybrid_scores import combine_caches
from batch_memo_generation import split_cache
@torch.no_grad()
def mixed_prefill(r,es):
 assert r.m.config.model_type=='qwen3' and all(z.attention_type=='full_attention' for z in r.layers)
 m=max(e['n'] for e in es);B=len(es)
 x=torch.full((B,m),r.ends[0],device=r.dev,dtype=torch.long);mask=torch.zeros_like(x);pos=torch.zeros_like(x)
 for j,e in enumerate(es):
  n=e['n'];x[j,-n:]=e['x'][0];mask[j,-n:]=1;pos[j,-n:]=torch.arange(n,device=r.dev)
 z=r.m(input_ids=x,attention_mask=mask,position_ids=pos,use_cache=True,logits_to_keep=1)
 ca=split_cache(z.past_key_values)
 assert all(c.get_seq_length()==m for c in ca)
 r.counts['mixed_masked_prefill_batches']+=1
 return [(z.logits[j,-1].float(),ca[j],m-e['n']) for j,e in enumerate(es)]
@torch.no_grad()
def mixed_increment(r,caches,tokens,left_pads,logical_lengths,depth,query_pad=16,full_head=False):
 ca=combine_caches(caches);B=len(tokens);q=query_pad
 # length before actual query includes masked left pad plus actual logical prefix.
 past=ca.get_seq_length();assert all(p+n+depth-1==past for p,n in zip(left_pads,logical_lengths))
 x=torch.full((B,q),r.ends[0],device=r.dev,dtype=torch.long);x[:,0]=torch.tensor(tokens,device=r.dev,dtype=torch.long)
 mask=torch.ones((B,past+q),device=r.dev,dtype=torch.long);pos=torch.empty((B,q),device=r.dev,dtype=torch.long)
 for j,(p,n) in enumerate(zip(left_pads,logical_lengths)):
  mask[j,:p]=0;pos[j]=torch.arange(n+depth-1,n+depth-1+q,device=r.dev)
 cp=torch.arange(past,past+q,device=r.dev)
 keep=0 if full_head else (1 if q==1 else torch.tensor([0],device=r.dev,dtype=torch.long))
 z=r.m(input_ids=x,attention_mask=mask,position_ids=pos,cache_position=cp,past_key_values=ca,use_cache=True,logits_to_keep=keep)
 pred=z.logits[:,0].float();out=z.past_key_values
 if q>1:out.crop(past+1)
 assert out.get_seq_length()==past+1 and all(l.get_seq_length()==past+1 for l in out.layers)
 r.counts['mixed_increment_batches']+=1;r.counts['mixed_increment_rows']+=B;r.counts['mixed_dummy_future_queries']+=B*(q-1)
 return pred,split_cache(out)
@torch.no_grad()
def mixed_memo_generate(r,es,prefixes,seeds,batch=3,verbose=False,query_pad=16,audit=None,full_head=False):
 assert len(es)==len(prefixes);groups=[];out={j:{} for j in range(len(es))}
 for j,(e,(first,cache,pad)) in enumerate(zip(es,prefixes)):
  mem=[]
  for seed in seeds:
   g=torch.Generator(device=r.dev)
   if seed is not None:g.manual_seed(int(seed))
   mem.append((seed,g))
  groups.append(dict(j=j,logits=first,cache=cache,pad=pad,prefix=(),members=mem))
 def step(gs,depth):
  children=[]
  for z in gs:
   j=z['j'];e=es[j];pref=z['prefix'];v=z['logits']
   if audit is not None and j==0:audit[pref]=v.detach().cpu().clone()
   valid=sorted(e['trie'].get(pref,r.ends));scores=v[torch.tensor(valid,device=r.dev,dtype=torch.long)];ch=defaultdict(list)
   for seed,g in z['members']:
    k=int(scores.argmax()) if seed is None else int(torch.multinomial(torch.softmax(scores/.35,0),1,generator=g))
    tok=valid[k];zz=pref+(tok,)
    if tok in r.ends or depth==5:
     term=tok in r.ends;raw=r.t.decode(zz[:-1] if term else zz,skip_special_tokens=False);parsed=term and bool(re.fullmatch('[0-9]{1,2}',raw.strip()))
     out[j][seed]=dict(raw=raw,ids=list(zz),terminated=term,parsed=parsed,correct=parsed and raw.strip()==e['gold'],seed=seed);r.counts['generate']+=1
    else:ch[tok].append((seed,g))
   for tok,mem in ch.items():children.append(dict(j=j,pad=z['pad'],prefix=pref+(tok,),tok=tok,cache=z['cache'],members=mem))
  for i in range(0,len(children),batch):
   q=children[i:i+batch];t0=time.monotonic()
   if verbose:print('MIXED MASKED CONTINUATION START depth',depth+1,'rows',len(q),'query_pad',query_pad,flush=True)
   logits,ca=mixed_increment(r,[x['cache'] for x in q],[x['tok'] for x in q],[x['pad'] for x in q],[es[x['j']]['n'] for x in q],depth+1,query_pad,full_head)
   if verbose:print('MIXED MASKED CONTINUATION DONE seconds',round(time.monotonic()-t0,2),flush=True)
   step([dict(j=x['j'],pad=x['pad'],prefix=x['prefix'],cache=ca[k],logits=logits[k],members=x['members']) for k,x in enumerate(q)],depth+1)
 step(groups,0)
 assert all(set(x)==set(seeds) for x in out.values())
 return [[out[j][s] for s in seeds] for j in range(len(es))]

