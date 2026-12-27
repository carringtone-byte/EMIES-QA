"""Original signed source-tagged rollout at residual cuts and prospective sparse replay."""
import argparse, hashlib, json, time, re
from pathlib import Path
from contextlib import contextmanager
import numpy as np
import torch
from transformers import AutoModelForCausalLM,AutoTokenizer
D=Path(__file__).resolve().parent
EX={'en':'Example 1. Gauge A showed 21. Gauge B showed 57. What did gauge A show? Answer: 21.\nExample 2. The official weight is unknown. What is the official weight? Answer: 0.\nNow answer the following question:\n','sw':'Mfano 1. Kipima A kilionyesha 21. Kipima B kilionyesha 57. Kipima A kilionyesha nini? Jibu: 21.\nMfano 2. Uzito rasmi haujulikani. Uzito rasmi ni upi? Jibu: 0.\nSasa jibu swali lifuatalo:\n'}
def freeze(deck, assay="cue"):
 by={r['id']:r for r in deck}; pairs=[]
 for lang in ('en','sw'):
  for fam in range(4):
   for world in ('01','11'):
    root=f'{lang}:{fam}:{world}:0:'
    a,b=[by[root+str(c)+':ledger'] for c in (0,1)]
    official=by[root+'0:official']['key']
    if official=='0' or official==a['key']:
     nums=[n for n in re.findall(r'\b[0-9]+\b',a['prompt']) if n not in (a['key'],'0')]
     official=nums[0]
    assert official!=a['key']
    if assay=='value-control':
     candidate=next(c for c in ('42','73','25','86','57','91','64','38') if c[0]!=a['key'][0] and not re.search(r'\b'+c+r'\b',a['prompt']))
     altered,n=re.subn(r'\b'+re.escape(a['key'])+r'\b',candidate,a['prompt'],count=1)
     assert n==1
     b=dict(id=a['id']+':value-control',prompt=altered)
     official=candidate
    # The consented main comparison is a cue-only pair. Preserve its exact prompt bodies.
    pairs.append(dict(id=a['id'],other_id=b['id'],lang=lang,family=fam,world=world,
      split='development' if fam in (0,1) else 'heldout',base=a['prompt'],donor=b['prompt'],
      gold=a['key'],rival=official))
 return pairs
def get_layers(m):
 for obj in (getattr(m,'model',None),m):
  for name in ('layers','h','blocks'):
   if obj is not None and hasattr(obj,name): return getattr(obj,name)
 raise ValueError(type(m).__name__+' has no supported layer wiring')
@contextmanager
def hooks(items):
 hs=[layer.register_forward_pre_hook(fn) for layer,fn in items]
 try:yield
 finally:
  for h in reversed(hs):h.remove()
def suffix_roll(att,idx,n):
 r=torch.zeros(n,dtype=torch.float64);r[-1]=1
 for a in reversed(att[idx:]):
  if a is None:raise RuntimeError('Attention matrix missing (hybrid or unsupported eager attention)')
  r=(r+r@a[0].detach().float().cpu().double().mean(0))*.5
 return r
def run(m,t,layers,r,opts):
 cut_ids=sorted(set([0,len(layers)//3,len(layers)//2,(2*len(layers))//3,len(layers)-1]))
 kwargs=dict(tokenize=False,add_generation_prompt=True,enable_thinking=False)
 def render(s):
  body=EX[r['lang']]+s
  tail='Jibu: ' if r['lang']=='sw' else 'Answer: '
  q=t.apply_chat_template([{'role':'user','content':body}],**kwargs) if t.chat_template else body+'\n'
  if q.endswith('<think>\n'):q+='\n</think>\n\n'
  return q+tail
 def encode(p):return t(p,return_tensors='pt',add_special_tokens=False).input_ids.to(m.get_input_embeddings().weight.device)
 txt=[render(r[k]) for k in ('base','donor')]
 xs=[encode(x) for x in txt]
 summary={k:r[k] for k in ('id','other_id','lang','family','world','split','gold','rival')}
 summary.update(lengths=[int(x.shape[1]) for x in xs],cuts=cut_ids,penultimate=False)
 if xs[0].shape!=xs[1].shape:
  return dict(summary,status='unaligned_lengths')
 positions=(xs[0]!=xs[1]).flatten().nonzero().flatten().tolist()
 if not positions or len(positions)>18 or positions[-1]>=xs[0].shape[1]-5:
  return dict(summary,status='unaligned_span', positions=positions)
 labels=[]
 for value in (r['gold'],r['rival']):
  continuations=[]
  for full,x in zip(txt,xs):
   y=encode(full+value)
   if y.shape[1]<=x.shape[1] or not torch.equal(y[:,:x.shape[1]],x):return dict(summary,status='unstable_label_boundary')
   continuations.append(y[0,x.shape[1]:].tolist())
  if continuations[0]!=continuations[1]:return dict(summary,status='unstable_label_boundary')
  labels.append(continuations[0])
 if labels[0][0]==labels[1][0]:return dict(summary,status='same_first_label_token',labels=labels)
 # First-token margin is separate from full continuation qualification.
 a,b=[m.get_input_embeddings()(x).detach() for x in xs];delta=b-a
 costs=dict(ordinary=0,gradient=0,generation=0)
 def pref(e,grad=False,att=False,patch=None):
  costs['gradient' if grad else 'ordinary']+=1
  states={}
  def capture(k):
   def hook(mod,args):
    states[k]=args[0]
   return hook
  with torch.set_grad_enabled(grad),hooks(([(layers[patch[0]],patch[1])] if patch else [])+[(layers[k],capture(k)) for k in cut_ids]):
   zz=m(inputs_embeds=e.detach().requires_grad_(grad),use_cache=False,output_attentions=att,logits_to_keep=1)
   z=zz.logits[0,-1].float()
   u=z[labels[0][0]]-z[labels[1][0]]
   h=[states[k] for k in cut_ids]
   gs=torch.autograd.grad(u,h) if grad else None
  return float(u.detach()),[x[0].detach() for x in h],[x[0].detach() for x in gs] if gs else None,zz.attentions if att else None,int(z.argmax())
 with torch.no_grad():
  base= pref(a,att=True); end=pref(b,att=True)
  pred=[]
  for x in xs:
   y=m.generate(x,do_sample=False,max_new_tokens=5,pad_token_id=t.eos_token_id or 0,attention_mask=torch.ones_like(x))
   pred.append(t.decode(y[0,x.shape[1]:],skip_special_tokens=True).strip())
   costs['generation']+=1
 endpoint=end[0]-base[0]
 estimates={}; actuals={}
 # Original code uses central differences at interior midpoints and signed conductance.
 pts=opts.points; eps=opts.eps
 cred=np.zeros((len(cut_ids),a.shape[1]))
 # Separate numerical sensitivity test: Riemann--Stieltjes midpoint using
 # adjacent residual differences, avoiding an independently chosen tiny epsilon.
 # Each interval contributes g(midpoint) dot [H(right)-H(left)], with no
 # further division by points. We never renormalize credits to the observed Δ.
 if opts.tangent=='adjacent_secants':
  def shape(t):
   if t==0:return a
   if t==1:return b
   return torch.lerp(a.float(),b.float(),t).to(a.dtype)
  previous=base[1]
  for j in range(pts):
   upper=end[1] if j+1==pts else pref(shape((j+1)/pts))[1]
   _,_,g,_,_=pref(shape((j+.5)/pts),grad=True)
   for i in range(len(cut_ids)):
    cred[i]+=(g[i].double()*(upper[i].double()-previous[i].double())).sum(-1).cpu().numpy()
   previous=upper
 else:
  for j in range(pts):
   alpha=(j+.5)/pts
   _,_,g,_,_=pref(a+alpha*delta,grad=True)
   up=pref(a+(alpha+eps)*delta)[1];dn=pref(a+(alpha-eps)*delta)[1]
   for i in range(len(cut_ids)):
    cred[i]+=((g[i].double()*(up[i].double()-dn[i].double())/(2*eps)).sum(-1)/pts).cpu().numpy()
 g0=pref(a,grad=True)[2];g1=pref(b,grad=True)[2]
 for i,k in enumerate(cut_ids):
  da=end[1][i]-base[1][i]; pool=(da.norm(dim=-1)>1e-7).nonzero().flatten().tolist()
  if not pool:continue
  def top(v):return sorted(pool,key=lambda j:(-abs(float(v[j])),j))[:3]
  cache={}
  def patch(e,donor,mask):
   ck=(e is a,tuple(mask))
   if ck in cache:return cache[ck]
   def fn(_,args):
    aa=args[0].clone();aa[0,mask]=donor[mask];return (aa,*args[1:])
   cache[ck]=pref(e,patch=(k,fn))[0]
   return cache[ck]
  forward={'signed':top(cred[i]),'linear':top((g0[i]*da).sum(-1)),'norm':top(da.norm(dim=-1)),
    'random':np.random.default_rng(713+k).choice(pool,size=min(3,len(pool)),replace=False).tolist(),
    'query_only':[a.shape[1]-1],'full':list(range(a.shape[1])),'no_op':[]}
  reverse=dict(forward,linear=top((g1[i]*da).sum(-1)))
  try:
   forward['rollout']=top(suffix_roll(base[3],k,a.shape[1])); reverse['rollout']=top(suffix_roll(end[3],k,a.shape[1]))
  except RuntimeError:pass
  vals={name:[patch(a,end[1][i],forward[name])-base[0],patch(b,base[1][i],reverse[name])-end[0]] for name in forward}
  verified=max(abs(vals['full'][0]-endpoint),abs(vals['full'][1]+endpoint),abs(vals['no_op'][0]),abs(vals['no_op'][1]))<=2e-3
  actuals[str(k)]=dict(credit_sum=float(sum(cred[i])),credit_defect=float(sum(cred[i])-endpoint),top=forward,reverse_top=reverse,replay=vals,full_and_no_op_verified=verified)
 return dict(summary,status='measured',positions=positions,labels=labels,native=pred,endpoint=endpoint,
  base_margin=base[0],donor_margin=end[0],selected_cut_results=actuals,cost=costs,credits=cred.tolist())
def main():
 p=argparse.ArgumentParser();p.add_argument('model',type=Path);p.add_argument('name');p.add_argument('--deck',type=Path,default=D/'kisw_fresh_digit_deck.json');p.add_argument('--assay',choices=('cue','value-control'),default='cue');p.add_argument('--out',type=Path,default=D/'signed_panel_results');p.add_argument('--points',type=int,default=8);p.add_argument('--threads',type=int,default=4);p.add_argument('--device',choices=('cpu','cuda'),default='cpu');p.add_argument('--dtype',choices=('fp32','fp16'),default='fp32');p.add_argument('--eps',type=float,default=.002);p.add_argument('--tangent',choices=('central_difference','adjacent_secants'),default='central_difference');p.add_argument('--checkpoint-grad',action='store_true');p.add_argument('--screen',action='store_true');p.add_argument('--limit',type=int,default=0);a=p.parse_args()
 a.out.mkdir(exist_ok=True,parents=True);torch.set_num_threads(a.threads);torch.set_num_interop_threads(1)
 t=AutoTokenizer.from_pretrained(a.model,local_files_only=True,trust_remote_code=False)
 pairs=freeze(json.loads(a.deck.read_text(encoding='utf8')),a.assay)
 if a.limit:pairs=pairs[:a.limit]
 m=AutoModelForCausalLM.from_pretrained(a.model,local_files_only=True,trust_remote_code=False,dtype={'fp32':torch.float32,'fp16':torch.float16}[a.dtype],attn_implementation='eager').to(a.device).eval().requires_grad_(False)
 layers=get_layers(m)
 if a.checkpoint_grad:
  from torch.utils.checkpoint import checkpoint
  def wrap(old):
   def f(*args,**kw):
    return checkpoint(old,*args,use_reentrant=False,**kw) if torch.is_grad_enabled() else old(*args,**kw)
   return f
  for b in layers:b.forward=wrap(b.forward)
 outf=a.out/(a.name+('.valuecontrol' if a.assay!='cue' else '')+('.screen' if a.screen else f'.m{a.points}.{a.device}.{a.dtype}.eps{a.eps}')+('.secant' if a.tangent=='adjacent_secants' else '')+'.jsonl')
 done={x['id'] for x in map(json.loads,outf.read_text(encoding='utf8').splitlines())} if outf.exists() else set()
 meta=dict(name=a.name,assay=a.assay,deck_sha=hashlib.sha256(a.deck.read_bytes()).hexdigest(),model_path=a.model.name,num_layers=len(layers),torch=torch.__version__,points=a.points,eps=a.eps,tangent=a.tangent,device=a.device,dtype=a.dtype,checkpoint_grad=a.checkpoint_grad,screen=a.screen,split='fixed first two families development; last two held out',seed_random=713)
 outf.with_suffix('.meta.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
 with outf.open('a',encoding='utf8',buffering=1) as out:
  for r in pairs:
   if r['id'] in done:continue
   start=time.perf_counter()
   row=run(m,t,layers,r,a)
   row['seconds']=time.perf_counter()-start
   out.write(json.dumps(row)+'\n');print(a.name,row['id'],row['status'],row.get('native'),row['seconds'],flush=True)
if __name__=='__main__':main()
