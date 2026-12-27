import torch
from transformers import Qwen2Config,Qwen2ForCausalLM
from transformers.cache_utils import DynamicCache
torch.set_num_threads(1);torch.manual_seed(77)
m=Qwen2ForCausalLM(Qwen2Config(vocab_size=37,hidden_size=32,intermediate_size=64,num_attention_heads=4,num_key_value_heads=2,num_hidden_layers=4,max_position_embeddings=128,attn_implementation='eager')).eval()
def cached(state,n,cut):
 ca=DynamicCache(config=m.config)
 def run(z,start):
  cp=torch.arange(start,start+z.shape[1]);pos=cp[None];key=torch.arange(start+z.shape[1])
  mask=torch.zeros((1,1,z.shape[1],len(key)),dtype=z.dtype).masked_fill(key[None,:]>cp[:,None],torch.finfo(z.dtype).min)
  pe=m.model.rotary_emb(z,pos)
  for layer in m.model.layers[cut:]:
   z=layer(z,attention_mask=mask,position_ids=pos,past_key_values=ca,use_cache=True,cache_position=cp,position_embeddings=pe)
  return z
 q=run(state[:1,:n],0)[:,-1:]
 for cl in ca.layers[cut:]:cl.batch_repeat_interleave(state.shape[0])
 tail=run(state[:,n:],n)
 return m.lm_head(m.model.norm(torch.cat([q.expand(state.shape[0],-1,-1),tail],1)))
with torch.no_grad():
 for cut in (0,2,3):
  for n in (5,13):
   state=torch.randn(5,n+2,32);state[:,:n]=state[:1,:n].clone()
   def hook(mod,args):return (state,*args[1:])
   hh=m.model.layers[cut].register_forward_pre_hook(hook)
   full=m(input_ids=torch.zeros(5,n+2,dtype=torch.long),use_cache=False).logits[:,n-1:]
   hh.remove()
   err=(cached(state,n,cut)-full).abs().max().item()
   assert err<2e-6,err
   print(cut,n,err)
