"""Adapters for the archived signed residual-cut method; no learned parameters."""
from pathlib import Path
from types import SimpleNamespace
from contextlib import contextmanager
import argparse,collections,hashlib,json,sys,time,math
import torch
import torch.nn.functional as F
from transformers import AutoTokenizer
from cloud_panel_replay import D,freeze,run
ROOT=D.parent
PANEL=D/'panel_original'
PATHS={'KW5':ROOT/'q2_general/models/kw5','MORENA':ROOT/'q2_general/models/morena'}
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

@contextmanager
def draw_attn(records,enabled):
 orig=F.scaled_dot_product_attention
 def trace(q,k,v,attn_mask=None,dropout_p=0.0,is_causal=False,*args,**kw):
  ans=orig(q,k,v,attn_mask,dropout_p,is_causal,*args,**kw)
  with torch.no_grad():
   s=(q.float() @ k.float().transpose(-2,-1))*float(kw.get('scale') or (q.shape[-1]**-.5))
   if is_causal:
    assert q.shape[-2]==k.shape[-2]
    s=s.masked_fill(~torch.ones(s.shape[-2:],dtype=torch.bool).tril(),float('-inf'))
   if attn_mask is not None:
    if attn_mask.dtype==torch.bool:s=s.masked_fill(~attn_mask,float('-inf'))
    else:s=s+attn_mask
   a=s.softmax(dim=-1)
   assert a.isfinite().all()
   records.append(a)
  return ans
 if enabled:F.scaled_dot_product_attention=trace
 try:yield
 finally:F.scaled_dot_product_attention=orig

class KW5Tok:
 """Pinned SentencePiece wrapper preserving official line-aware segmentation."""
 chat_template=True
 eos_token_id=7
 def __init__(self,model_path):
  sys.path[:0]=[str(model_path),str(ROOT/'q2_general/kw5_deps')]
  import sentencepiece as spm
  from kw5_tokenizer import make_encoder
  self.sp=spm.SentencePieceProcessor(model_file=str(model_path/'tokenizer.model'));self.enc=make_encoder(self.sp)
 def apply_chat_template(self,msg,**kw):
  assert len(msg)==1 and msg[0]['role']=='user'
  return '<|user|>\n'+msg[0]['content']+'<|end|>\n<|assistant|>\n'
 def __call__(self,t,**kw):
  return SimpleNamespace(input_ids=torch.tensor([[1]+self.enc(t)],dtype=torch.long))
 def decode(self,ids,skip_special_tokens=True):
  return self.sp.decode([int(x) for x in ids if int(x) not in (1,2,7)])

class Adapter(torch.nn.Module):
 def __init__(self,n,m):
  super().__init__();self.name=n;self.model=m
 def get_input_embeddings(self):return self.model.tok_embeddings if self.name=='KW5' else self.model.embed
 def forward(self,inputs_embeds,use_cache=False,output_attentions=False,logits_to_keep=1):
  assert not use_cache
  seen=[]
  source=self.get_input_embeddings()
  def substitute(_,args,out):return inputs_embeds
  h=source.register_forward_hook(substitute)
  try:
   with draw_attn(seen,output_attentions):
    x=torch.zeros(inputs_embeds.shape[:2],dtype=torch.long)
    if self.name=='KW5':
     z=self.model(x,use_cache=False)[0]
     if logits_to_keep:z=z[:,-logits_to_keep:]
    else:z=self.model(x,use_cache=False,logits_to_keep=logits_to_keep).logits
  finally:h.remove()
  if output_attentions:assert len(seen)==len(self.model.layers)
  return SimpleNamespace(logits=z,attentions=tuple(seen) if output_attentions else None)
 def generate(self,ids,do_sample=False,max_new_tokens=5,pad_token_id=None):
  assert not do_sample and ids.shape[0]==1
  if self.name=='KW5':
   return torch.tensor([self.model.generate(ids[0].tolist(),max_new_tokens=max_new_tokens,temperature=0.0,eos_id=7)])
  return self.model.generate(ids,max_new_tokens=max_new_tokens,pad_token_id=pad_token_id)

def load(name):
 w=PATHS[name]
 if name=='KW5':
  tok=KW5Tok(w)
  from modeling_kw5v2 import KW5V2ForCausalLM
  m=KW5V2ForCausalLM.from_pretrained(w)
 else:
  sys.path.insert(0,str(ROOT/'q2_general'))
  from morena_adapter import load_morena
  tok=AutoTokenizer.from_pretrained(w,local_files_only=True,trust_remote_code=False)
  m=load_morena(w)
 return Adapter(name,m.float().eval().requires_grad_(False)),tok

def main():
 p=argparse.ArgumentParser()
 p.add_argument('model',choices=tuple(PATHS))
 p.add_argument('--points',type=int,default=8)
 p.add_argument('--threads',type=int,default=4)
 p.add_argument('--out',type=Path,default=D/'replay_results')
 p.add_argument('--smoke',action='store_true')
 p.add_argument('--only',action='append',default=[])
 a=p.parse_args()
 torch.set_num_threads(a.threads);torch.set_num_interop_threads(1)
 a.out.mkdir(exist_ok=True,parents=True)
 deck=PANEL/'data/kisw_fresh_digit_deck.json';digest=sha(deck)
 assert digest=='a5f13f4febc0c9cb1a0d8c8f2bb426f20ab310c471d7ec463fd8377a930ee925'
 rows=freeze(json.loads(deck.read_text()))
 if a.only:
  assert set(a.only)<={r['id'] for r in rows}
  rows=[r for r in rows if r['id'] in a.only]
 panel=json.loads((PANEL/'cloud_panel_integration_scores.json').read_text())
 hist=panel['models'][a.model]['greedy']
 raw_hist_name='KW5_raw_combined.jsonl' if a.model=='KW5' else 'MORENA_raw.jsonl'
 archive={r['id']:r for l in (PANEL/raw_hist_name).open() if (r:=json.loads(l))['mode']=='greedy'}
 weight=sha(PATHS[a.model]/'model.safetensors')
 assert weight==panel['models'][a.model]['weight_sha256']
 meta=dict(model=a.model,frozen_checkpoint_sha256=weight,deck_sha256=digest,float_dtype='float32',inference_backend='PyTorch native CPU eager SDPA with a non-computational attention map trace; not GGUF and not the BF16 MORENA panel runtime',original_common_runner_sha256=sha(D/'signed_panel_replay.py'),corrected_common_runner_sha256=sha(D/'cloud_panel_replay.py'),points=a.points,eps_centered=.002,project_gate='both languages failed direct model qualification in the completed locked panel, so any effects here are method diagnostics, not evidence for a shared circuit',heldout_rule='families 2,3 frozen held-out; no outcome culling',historical_gate={l:hist[l]['qualification_by_category'] for l in ('en','sw')})
 f=a.out/f'{a.model}.midpoints{a.points}.jsonl';f.with_suffix('.meta.json').write_text(json.dumps(meta,indent=2)+'\n')
 done={r['id'] for l in f.open() if (r:=json.loads(l))} if f.exists() else set()
 if set(r['id'] for r in rows)<=done:return
 m,t=load(a.model)
 if a.smoke:
  x=t(t.apply_chat_template([{'role':'user','content':'The ledger records 42. What number is in the ledger?'}],tokenize=False,add_generation_prompt=True)+'Answer: ',return_tensors='pt',add_special_tokens=False).input_ids
  with torch.no_grad():
   base=m.model(x,use_cache=False) if a.model=='KW5' else m.model(x,use_cache=False,logits_to_keep=1)
   if a.model=='KW5':v=base[0][:,-1:]
   else:v=base.logits[:,-1:]
   e=m.get_input_embeddings()(x)
   z=m(e,output_attentions=True)
   assert torch.allclose(v,z.logits,rtol=1e-6,atol=1e-6)
   assert len(z.attentions)==len(m.model.layers)
  inp=e.detach().requires_grad_(True)
  z2=m(inp).logits[0,-1,1]-m(inp).logits[0,-1,2]
  grad=torch.autograd.grad(z2,inp)[0]
  assert grad.isfinite().all() and float(grad.norm())>0
  print('smoke',a.model,'embedding splice forward parity and finite gradient',float((v-z.logits).abs().max()),float(grad.norm()),flush=True)
  (a.out/f'{a.model}.smoke.json').write_text(json.dumps(dict(model=a.model,exact_forward_error=float((v-z.logits).abs().max()),gradient_norm=float(grad.norm()),attention_layers=len(z.attentions)),indent=2)+'\n')
 for r in rows:
  if r['id'] in done:continue
  st=time.monotonic()
  res=run(m,t,m.model.layers,r,a)
  res['seconds']=time.monotonic()-st
  res['historical_greedy_constrained_decoding']=[archive[r[z]]['raw'] for z in ('id','other_id')]
  res['panel_gate_both']=False
  with f.open('a') as o:o.write(json.dumps(res)+'\n')
  print(a.model,res['id'],res['status'],res.get('endpoint'),res['seconds'],flush=True)

if __name__=='__main__':main()

