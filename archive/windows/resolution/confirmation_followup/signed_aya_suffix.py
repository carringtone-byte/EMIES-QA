"""Exact-token replay suffix parity against native Cohere2 prehooks (not a circuit test)."""
import argparse,json,time
from pathlib import Path
import torch
from transformers import AutoModelForCausalLM,AutoTokenizer
from transformers.masking_utils import create_causal_mask,create_sliding_window_causal_mask
from signed_panel_replay import EX,freeze
def cohere_suffix(m,x,start):
 cfg=m.model.config; layers=m.model.layers
 pos=torch.arange(x.shape[1],device=x.device)
 pids=pos.unsqueeze(0)
 kwargs=dict(config=cfg,input_embeds=x,attention_mask=None,cache_position=pos,past_key_values=None,position_ids=pids)
 masks={'full_attention':create_causal_mask(**kwargs),'sliding_attention':create_sliding_window_causal_mask(**kwargs)}
 rotary=m.model.rotary_emb(x,pids)
 for layer in layers[start:]:
  x=layer(x,attention_mask=masks[layer.attention_type],position_embeddings=rotary,
          cache_position=pos,past_key_values=None,use_cache=False)
  if isinstance(x,tuple):x=x[0]
 return (m.lm_head(m.model.norm(x)[:,-1:])*m.logit_scale)[:,-1].float()
@torch.inference_mode()
def main(args):
 torch.set_num_threads(4);torch.set_num_interop_threads(1)
 m=AutoModelForCausalLM.from_pretrained(args.model,local_files_only=True,trust_remote_code=False,dtype=torch.float32,attn_implementation='eager').eval()
 t=AutoTokenizer.from_pretrained(args.model,local_files_only=True,trust_remote_code=False)
 rows=freeze(json.loads(Path('kisw_fresh_digit_deck.json').read_text(encoding='utf8')))
 r=rows[0];assert r['id']=='en:0:01:0:0:ledger'
 def prep(s):
  txt=t.apply_chat_template([dict(role='user',content=EX['en']+s)],tokenize=False,add_generation_prompt=True,enable_thinking=False)+'Answer: '
  return t(txt,return_tensors='pt',add_special_tokens=False).input_ids
 ids=[prep(r[k]) for k in ('base','donor')]
 assert ids[0].shape==ids[1].shape
 emb=[m.get_input_embeddings()(i) for i in ids]
 cuts=[0,len(m.model.layers)//3,len(m.model.layers)//2,2*len(m.model.layers)//3,len(m.model.layers)-1]
 records=[]
 for cut in cuts:
  layer=m.model.layers[cut]
  states=[]
  for x in emb:
   def capture(_,args):states.append(args[0].clone())
   hook=layer.register_forward_pre_hook(capture)
   try:m(inputs_embeds=x,use_cache=False,logits_to_keep=1)
   finally:hook.remove()
  n=ids[0].shape[1]
  variants=[[],list(range(n)),[n-1],(ids[0]!=ids[1]).flatten().nonzero().flatten().tolist()]
  for direction in range(2):
   source=states[direction]
   donor=states[1-direction]
   mod=[]
   for loc in variants:
    q=source.clone();q[:,loc]=donor[:,loc];mod.append(q)
   y=cohere_suffix(m,torch.cat(mod,dim=0),cut)
   for i,q in enumerate(mod):
    def inject(_,args):return (q,*args[1:])
    hook=layer.register_forward_pre_hook(inject)
    try:ref=m(inputs_embeds=emb[direction],use_cache=False,logits_to_keep=1).logits[0,-1].float()
    finally:hook.remove()
    z=(y[i]-ref).abs()
    records.append(dict(cut=cut,direction=direction,variant=i,max_abs=float(z.max()),mean_abs=float(z.mean()),same_argmax=bool(y[i].argmax()==ref.argmax())))
   print('cut',cut,'direction',direction,'max error',max(x['max_abs'] for x in records[-4:]),flush=True)
  Path(args.out).write_text(json.dumps(dict(fixture=r['id'],backend='native Cohere2 CPU FP32',records=records),indent=2),encoding='utf8')
 print('CONTROL PASS' if all(x['max_abs']<.002 and x['same_argmax'] for x in records) else 'CONTROL FAILED',flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('model');p.add_argument('--out',default='signed_aya_suffix_parity.json');main(p.parse_args())
