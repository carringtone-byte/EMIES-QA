import argparse,json,re,hashlib,time
from pathlib import Path
import torch
from torch.utils.checkpoint import checkpoint
from transformers import AutoTokenizer,AutoModelForCausalLM
from signed_panel_replay import EX,get_layers,hooks
p=argparse.ArgumentParser()
p.add_argument('model');p.add_argument('output');p.add_argument('--sanity',action='store_true');p.add_argument('--threads',type=int,default=7)
o=p.parse_args()
torch.set_num_threads(o.threads);torch.set_num_interop_threads(1)
deck=Path('kisw_fresh_digit_deck.json').read_bytes()
assert hashlib.sha256(deck).hexdigest()=='a5f13f4febc0c9cb1a0d8c8f2bb426f20ab310c471d7ec463fd8377a930ee925'
rows={x['id']:x for x in json.loads(deck)}
custom=o.model in ('KW5','MORENA')
if custom:
 from native_signed_adapter import load
 m,t=load(o.model)
else:
 m=AutoModelForCausalLM.from_pretrained(o.model,local_files_only=True,dtype=torch.float32,attn_implementation='eager').eval().requires_grad_(False)
 t=AutoTokenizer.from_pretrained(o.model,local_files_only=True)
layers=get_layers(m);cut=len(layers)//2
def checked(old):
 def f(*args,**kw):
  return checkpoint(old,*args,use_reentrant=False,**kw) if torch.is_grad_enabled() else old(*args,**kw)
 return f
for layer in layers:layer.forward=checked(layer.forward)
eos=t.eos_token_id if custom else m.generation_config.eos_token_id
if not isinstance(eos,list):eos=[eos or t.eos_token_id]
assert all(isinstance(x,int) for x in eos)
def enc(x):return t(x,add_special_tokens=False).input_ids[0].tolist() if o.model=='KW5' else t(x,add_special_tokens=False).input_ids
def render(r,lang):
 body=EX[lang]+r['prompt']
 q=t.apply_chat_template([{'role':'user','content':body}],tokenize=False,add_generation_prompt=True,enable_thinking=False) if t.chat_template else body+'\n'
 return q+('Jibu: ' if lang=='sw' else 'Answer: ')
def run(root):
 lang,fam,*_=root.split(':'); rr=[rows[root+str(c)+':ledger'] for c in range(2)]
 prompts=[render(r,lang) for r in rr]; xx=list(map(enc,prompts))
 gold=str(rr[0]['key']); vals=[gold]+sorted(set(re.findall(r'(?<!\d)\d+(?!\d)',rr[0]['prompt']))|{'0'}-{gold})
 vals=[gold]+sorted(set(vals)-{gold},key=int)
 assert len(vals)==5,(root,vals)
 out=dict(root=root,family=int(fam),lang=lang,split='heldout' if int(fam)>=2 else 'development',gold=gold,candidates=vals,eos=eos,lengths=list(map(len,xx)),cut=cut)
 inputs=[]
 for q,x in zip(prompts,xx):
  seqs=[enc(q+v) for v in vals]
  if any(s[:len(x)]!=x or len(s)<=len(x) for s in seqs):return dict(out,status='unstable_boundary')
  labs=[s[len(x):] for s in seqs]
  pad=getattr(t,'pad_token_id',None) or eos[0]
  ns=max(map(len,seqs))
  batch=torch.tensor([s+[pad]*(ns-len(s)) for s in seqs])
  inputs.append((x,labs,batch))
 has_suffix=o.model=='MORENA' or (not custom and m.config.model_type=='qwen2')
 validated=set()
 def forward(i,state=None,grad=False,force_native=False,candidate=None):
  x,labs,batch=inputs[i];n=len(x); captures=[]
  if candidate is not None:batch=batch[candidate:candidate+1];labs=labs[candidate:candidate+1]
  def inject(mod,args):
   h=args[0];captures.append(h.detach().clone())
   if state is not None: return (state,)+args[1:]
  with torch.set_grad_enabled(grad),hooks([] if state is not None and has_suffix and not force_native else [(layers[cut],inject)]):
   if state is not None and o.model=='MORENA' and not force_native:
    mo=m.model; d=mo.cfg.d_model//mo.cfg.n_head
    inv=1.0/(mo.cfg.rope_theta**(torch.arange(0,d,2).float()/d))
    def cs(st,ln):
     f=torch.arange(st,st+ln)[None,:,None].float()*inv[None,None,:]
     return f.cos()[:,:,None,:],f.sin()[:,:,None,:]
    if not grad and state.shape[0]>1:
     z=state[:1,:n];u=state[:,n:];b=u.shape[0]; k=u.shape[1]
     cp,sp=cs(0,n);ct,st=cs(n,k)
     mask=(torch.arange(n,n+k)[:,None]>=torch.arange(n+k)[None,:])[None,None]
     for layer in layers[cut:]:
      z,kv=layer(z,cp,sp,None)
      u,_=layer(u,ct,st,mask,tuple(v.expand(b,-1,-1,-1) for v in kv))
     z=torch.cat([z[:,-1:].expand(b,-1,-1),u],dim=1)
    else:
     z=state;c,si=cs(0,z.shape[1])
     for layer in layers[cut:]:z,_=layer(z,c,si,None)
     z=z[:,n-1:]
    import torch.nn.functional as F
    logits=F.linear(mo.norm(z),mo.embed.weight if mo.cfg.tie_embeddings else mo.lm_head.weight).float().log_softmax(-1)
   elif state is not None and has_suffix and not force_native:
    from transformers.models.qwen2.modeling_qwen2 import create_causal_mask,create_sliding_window_causal_mask
    from transformers.cache_utils import DynamicCache
    if not grad and not m.model.has_sliding_layers and state.shape[0]>1:
     ca=DynamicCache(config=m.config)
     def cached_pass(z,start):
      cp=torch.arange(start,start+z.shape[1]);pos=cp[None]
      key=torch.arange(start+z.shape[1])
      mask=torch.zeros((1,1,z.shape[1],len(key)),dtype=z.dtype).masked_fill(key[None,:]>cp[:,None],torch.finfo(z.dtype).min)
      pe=m.model.rotary_emb(z,pos)
      for layer in layers[cut:]:
       z=layer(z,attention_mask=mask,position_ids=pos,past_key_values=ca,use_cache=True,cache_position=cp,position_embeddings=pe)
      return z
     q=cached_pass(state[:1,:n],0)[:,-1:]
     for cl in ca.layers[cut:]:cl.batch_repeat_interleave(state.shape[0])
     tail=cached_pass(state[:,n:],n)
     z=torch.cat([q.expand(state.shape[0],-1,-1),tail],1)
     logits=m.lm_head(m.model.norm(z)).float().log_softmax(-1)
    else:
     z=state;cp=torch.arange(z.shape[1]);pos=cp[None]
     kw=dict(config=m.config,input_embeds=z,attention_mask=None,cache_position=cp,past_key_values=None,position_ids=pos)
     masks={'full_attention':create_causal_mask(**kw)}
     if m.model.has_sliding_layers:masks['sliding_attention']=create_sliding_window_causal_mask(**kw)
     pe=m.model.rotary_emb(z,pos)
     for layer in layers[cut:]:
      z=layer(z,attention_mask=masks[layer.attention_type],position_ids=pos,past_key_values=None,use_cache=False,cache_position=cp,position_embeddings=pe)
     logits=m.lm_head(m.model.norm(z)[:,n-1:,:]).float().log_softmax(-1)
   elif custom:logits=m(m.get_input_embeddings()(batch),use_cache=False,logits_to_keep=batch.shape[1]-n+1).logits.float().log_softmax(-1)
   else:logits=m(input_ids=batch,use_cache=False,logits_to_keep=batch.shape[1]-n+1).logits.float().log_softmax(-1)
   probs=torch.stack([sum(logits[j,k,tid] for k,tid in enumerate(lab))+torch.logsumexp(logits[j,len(lab),eos],0) for j,lab in enumerate(labs)])
   score=probs[0]-torch.logsumexp(probs[1:],0) if candidate is None else probs[0]
  if grad:return torch.autograd.grad(score,state)[0].detach()
  return float(score),probs.tolist(),captures[0] if captures else None
 y=[forward(i) for i in range(2)]
 out.update(score=[v[0] for v in y],candidate_logp=[dict(zip(vals,v[1])) for v in y],candidate_map=[vals[max(range(len(vals)),key=lambda j:v[1][j])] for v in y])
 if len(xx[0])!=len(xx[1]):return dict(out,status='unaligned_lengths')
 if o.sanity:return dict(out,status='endpoint_only')
 print('endpoint',root,out['score'],out['candidate_map'],flush=True)
 hs=[v[2] for v in y]; replays=[]
 for i in range(2):
  a,full=hs[i],hs[1-i]; n=len(xx[i]); b=a.clone(); b[:,:n]=full[:,:n]; delta=b-a; orig=y[i][0]; ident=forward(i,a)[0]; target=forward(i,b)[0]; expected=y[1-i][0]; full_score=forward(i,full)[0]
  if max(abs(ident-orig),abs(full_score-expected))>.002:return dict(out,status='failed_identity_or_full',controls=[orig,ident,full_score,expected],direction=i)
  parity={}
  if has_suffix:
   for name,test in [('identity',a),('full-tailed',full),('prompt-only-full',b)]:
    sv,nv=forward(i,test)[0],forward(i,test,force_native=True)[0]
    parity[name]=abs(sv-nv)
   if max(parity.values())>.002:raise RuntimeError(('suffix parity',root,i,parity))
  def gradient(s):
   _,lp,_=forward(i,s)
   w=[1.]+(-torch.softmax(torch.tensor(lp[1:]),0)).tolist()
   return torch.cat([w[j]*forward(i,s[j:j+1].detach().requires_grad_(True),True,candidate=j) for j in range(len(vals))],0)
  signed=(sum(gradient(a+((j+.5)/8)*delta) for j in range(8))*delta).sum((0,2))/8
  local=(gradient(a)*delta).sum((0,2));norm=delta.square().sum((0,2)).sqrt();effect=target-orig; orient=1 if effect>=0 else -1
  results={}; exact_cache={}
  for method,rank in [('signed',orient*signed),('local',orient*local),('norm',norm),('local_compute_sensitivity',orient*local)]:
   width=10 if method=='local_compute_sensitivity' else 8
   shortlist=torch.argsort(rank[:n],descending=True,stable=True)[:width].tolist();tested={};selected=[]
   for k in range(3):
    def evaluate(j):
     idx=selected+[j];key=tuple(sorted(idx))
     if key not in exact_cache:
      s=a.clone();s[:,idx]=b[:,idx];exact_cache[key]=forward(i,s)[0]
     v=exact_cache[key];tested[str(idx)]=v;return (abs(v-target),j)
    _,winner=min(evaluate(j) for j in shortlist if j not in selected);selected.append(winner)
   assert len(tested)==3*width-3
   v=tested[str(selected)]
   if has_suffix:
    ss=a.clone();ss[:,selected]=b[:,selected]
    parity[method]=abs(v-forward(i,ss,force_native=True)[0])
    if parity[method]>.002:raise RuntimeError(('suffix patch parity',root,i,method,parity[method]))
   results[method]=dict(shortlist=shortlist,selected=selected,margin=v,error=abs(v-target),unique_exact_patches=len(tested),attribution_backward={'signed':8,'local':1,'norm':0,'local_compute_sensitivity':1}[method],tested=tested)
  replays.append(dict(physical_unique_exact_calls=len(exact_cache),suffix_parity=parity,direction=i,identity=ident,full=full_score,full_expected=expected,prompt_only_full=target,absolute_closure=abs(float(signed.sum())-effect),results=results))
 return dict(out,status='measured',replays=replays)
roots=['en:3:01:0:'] if o.sanity else [f'{l}:{f}:{w}:0:' for l in ('en','sw') for f in range(4) for w in ('01','11')]
path=Path(o.output)
done=set()
if path.exists():done={json.loads(line)['root'] for line in path.read_text().splitlines()}
with path.open('a',buffering=1) as dst:
 for root in roots:
  if root in done:continue
  start=time.monotonic();r=run(root);r['seconds']=time.monotonic()-start
  s=json.dumps(r);dst.write(s+'\n');print(root,r['status'],[round(v,5) for v in r.get('score',[])],r['seconds'],flush=True)
