"""Bounded EXACT-WEIGHT UNQUANTIZED native HF inference feasibility.
No CUDA allocation unless explicit --gpu-window-authorized and GPU stage.
BF16 CPU official dtype primary. FP16 GPU+CPU offloaded weights are a distinct
precision/execution condition; require actual behavioral and numerical controls.
No quantization. No dispatched-model .to(device). No scientific mechanism claim.
"""
import argparse,copy,gc,hashlib,importlib.metadata as meta,json,math,time
from pathlib import Path
import psutil
import torch,transformers
from transformers import AutoModelForCausalLM,AutoTokenizer
from native_runner import NativeRunner,SEEDS,get_layers
from batch_memo_generation import native_greedy_logits,compare_greedy_logits
from run_exp3_optimized import prep
from collections import defaultdict
PIN='1cfa9a7208912126459214e8b04321603b3df60c'
DEFAULT_IDS=('sw:0:01:original_none:ledger','sw:0:01:original_mention:ledger')
GIB=1024**3
def digest(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,z):Path(p).write_text(json.dumps(z,ensure_ascii=False,indent=2),encoding='utf8')
def load(p):return json.loads(Path(p).read_text(encoding='utf8'))
def log(p,z):
 with Path(p).open('a',encoding='utf8') as f:f.write(json.dumps(z,ensure_ascii=False)+'\n');f.flush()
 print(json.dumps({k:v for k,v in z.items() if k in ('stage','id','status','seconds','gpu_peak_allocated_GiB','error','generated')},ensure_ascii=False),flush=True)
def verify_checkpoint(root):
 root=Path(root);pin=load(root/'download_verified.json')
 assert pin['repo']=='Qwen/Qwen3-4B' and pin['revision']==PIN,'unexpected publisher/revision'
 good=[]
 for m in pin['files']:
  f=root/m['rfilename'];assert f.is_file() and f.stat().st_size==m['size'],('missing/wrong-size',f.name)
  if m.get('lfs'):
   h=digest(f);assert h==m['lfs']['sha256'],('LFS hash mismatch',f.name)
  else:
   h=hashlib.sha1(f"blob {m['size']}\0".encode());h.update(f.read_bytes());h=h.hexdigest();assert h==m['blobId'],('Git blob mismatch',f.name)
  good.append(dict(name=f.name,bytes=f.stat().st_size,digest=h))
 config=load(root/'config.json');assert config['model_type']=='qwen3' and config['num_hidden_layers']==36
 official=config.get('torch_dtype',config.get('dtype'));assert official=='bfloat16',official
 return dict(repo=pin['repo'],revision=PIN,official_dtype=official,files=good,verified_manifest_sha=digest(root/'download_verified.json'),config_sha=digest(root/'config.json'))
def versions():
 return {k:meta.version(k) for k in ('torch','transformers','accelerate','safetensors','psutil')}
def mem(gpu=False):
 p=psutil.Process();z=dict(cpu_available_GiB=psutil.virtual_memory().available/GIB,process_RSS_GiB=p.memory_info().rss/GIB)
 if gpu:
  torch.cuda.synchronize()
  free,total=torch.cuda.mem_get_info(0)
  z.update(gpu_free_GiB=free/GIB,gpu_total_GiB=total/GIB,gpu_allocated_GiB=torch.cuda.memory_allocated(0)/GIB,gpu_reserved_GiB=torch.cuda.memory_reserved(0)/GIB,gpu_peak_allocated_GiB=torch.cuda.max_memory_allocated(0)/GIB,gpu_peak_reserved_GiB=torch.cuda.max_memory_reserved(0)/GIB)
 return z
def weight_cast_audit(root,chunk=2_000_000):
 """CPU streaming audit; pin data stays BF16. Quantify FP16 conversion, not assume exact."""
 from safetensors import safe_open
 by_dtype=defaultdict(lambda:dict(tensors=0,elements=0,roundtrip_changed=0,fp16_nonfinite=0,new_fp16_zero=0,max_finite_abs_error=0.,max_abs_weight=0.))
 for file in sorted(Path(root).glob('model*.safetensors')):
  with safe_open(str(file),framework='pt',device='cpu') as f:
   for k in f.keys():
    x=f.get_tensor(k)
    if not x.is_floating_point():continue
    z=by_dtype[str(x.dtype)];z['tensors']+=1;flat=x.reshape(-1);z['elements']+=flat.numel()
    for i in range(0,flat.numel(),chunk):
     s=flat[i:i+chunk];f16=s.to(torch.float16);rt=f16.to(s.dtype)
     z['roundtrip_changed']+=int((rt!=s).sum())
     z['fp16_nonfinite']+=int((torch.isfinite(s)&~torch.isfinite(f16)).sum())
     z['new_fp16_zero']+=int(((s!=0)&(f16==0)).sum())
     dif=(s.float()-rt.float()).abs()
     fin=dif[torch.isfinite(dif)]
     z['max_finite_abs_error']=max(z['max_finite_abs_error'],float(fin.max()) if fin.numel() else 0.)
     z['max_abs_weight']=max(z['max_abs_weight'],float(s.float().abs().max()) if s.numel() else 0.)
    del x,flat
  print('WEIGHT CAST AUDIT FILE COMPLETE',file.name,flush=True)
 return dict(by_dtype=dict(by_dtype),note='Actual checkpoint dtype unchanged; BF16->FP16 execution conversion is quantified, not assumed bitwise exact.')
def init_offload(model_dir,cap_gib,cpu_cap_gib,dtype,threads):
 torch.set_num_threads(threads)
 r=NativeRunner.__new__(NativeRunner)
 r.t=AutoTokenizer.from_pretrained(model_dir,local_files_only=True,trust_remote_code=False)
 # Transformers/Accelerate dispatch. Device-map CPU modules are offloaded to
 # execution GPU by hooks, not manually moved or assumed resident.
 r.m=AutoModelForCausalLM.from_pretrained(model_dir,local_files_only=True,trust_remote_code=False,dtype=getattr(torch,dtype),
    device_map='auto',max_memory={0:int(cap_gib*GIB),'cpu':int(cpu_cap_gib*GIB)},low_cpu_mem_usage=True,
    offload_state_dict=False,offload_buffers=False,attn_implementation='eager')
 r.m.eval()
 for p in r.m.parameters():p.requires_grad_(False)
 # The dispatched embedding weight may be meta. Explicit execution GPU, no model.to.
 dm=r.m.hf_device_map
 def isgpu(v):return isinstance(v,int) and v==0 or isinstance(v,str) and v in ('cuda','cuda:0') or isinstance(v,torch.device) and v.type=='cuda' and v.index in (None,0)
 assert any(isgpu(v) for v in dm.values()) and any(v=='cpu' for v in dm.values()),dm
 assert not any(v=='disk' for v in dm.values()),'Disk offload not permitted in feasibility test'
 assert not getattr(r.m,'is_quantized',False) and not getattr(r.m,'is_loaded_in_4bit',False) and not getattr(r.m,'is_loaded_in_8bit',False)
 assert all(not hasattr(p,'quant_state') for p in r.m.parameters())
 r.layers=get_layers(r.m);r.dev=torch.device('cuda:0')
 ends=r.m.generation_config.eos_token_id
 r.ends=sorted(set(ends if isinstance(ends,(list,tuple)) else [ends or r.t.eos_token_id]))
 assert None not in r.ends
 r.counts=defaultdict(int)
 # Do NOT invoke manual direct layer suffix replay on dispatched modules.
 r.fast=False;r.model_dir=str(model_dir);r.dtype=dtype;r.candidate_batch=1;r.activation_dir=None;r.checkpoint_grad=False;r.weighted_gradient=True;r.serial=0
 pd=defaultdict(lambda:{'tensors':0,'logical_bytes':0})
 for p in r.m.parameters():
  k=f'{p.device}/{str(p.dtype)}';pd[k]['tensors']+=1;pd[k]['logical_bytes']+=p.numel()*p.element_size()
 return r,dict(hf_device_map={str(k):str(v) for k,v in dm.items()},params_by_device_dtype=dict(pd),execution_device=str(r.dev),manual_suffix_enabled=False,quantized=False,device_cap_GiB=cap_gib,cpu_cap_GiB=cpu_cap_gib)
@torch.no_grad()
def greedy_from_prefix(r,e,pr):
 """Actual native incremental token generation, no dummy padding/other proxy."""
 first,base=pr;cache=copy.deepcopy(base);z=first;zz=[];audit={};n=e['n']
 for step in range(6):
  pref=tuple(zz);audit[pref]=z.detach().float().cpu().clone()
  valid=sorted(e['trie'].get(pref,r.ends));vv=torch.tensor(valid,device=r.dev,dtype=torch.long);tok=valid[int(z[vv].argmax())];zz.append(tok)
  if tok in r.ends:break
  q=torch.tensor([[tok]],device=r.dev,dtype=torch.long)
  out=r.m(input_ids=q,attention_mask=torch.ones((1,n+len(zz)),device=r.dev,dtype=torch.long),past_key_values=cache,use_cache=True,logits_to_keep=1)
  z=out.logits[0,-1].float();cache=out.past_key_values
 raw=r.t.decode(zz[:-1] if zz and zz[-1] in r.ends else zz,skip_special_tokens=False)
 term=bool(zz and zz[-1] in r.ends);parsed=term and raw.strip().isdigit() and 1<=len(raw.strip())<=2
 result=dict(raw=raw,ids=zz,terminated=term,parsed=parsed,correct=parsed and raw.strip()==e['gold'],seed=None)
 visible=[]
 for pref,q in audit.items():
  valid=sorted(e['trie'].get(pref,r.ends));lp=q.log_softmax(-1)
  visible.append(dict(prefix=list(pref),valid_tokens=valid,valid_logps=[float(lp[i]) for i in valid],valid_argmax=valid[int(lp[valid].argmax())]))
 return result,audit,visible
def bench(args):
 out=Path(args.output);out.mkdir(exist_ok=True,parents=True);p=out/f'{args.stage}.jsonl'
 if p.exists():raise SystemExit(f'Output {p} exists: preserve and choose distinct directory')
 pin=verify_checkpoint(args.model)
 gpu=args.stage=='fp16_offload'
 if gpu and not args.gpu_window_authorized:raise SystemExit('Parent must clear GPU after E1/E2; no GPU allocation')
 available=psutil.virtual_memory().available/GIB
 if args.stage=='bf16_cpu':
  assert available>=args.min_cpu_gib,('CPU RAM gate',available,args.min_cpu_gib)
 elif gpu:
  assert available>=args.min_offload_cpu_gib,('offload CPU RAM gate',available,args.min_offload_cpu_gib)
 if args.stage=='weight_audit':
  z=weight_cast_audit(args.model);write(out/'weight_cast_audit.json',dict(pin=pin,versions=versions(),audit=z));print('CAST AUDIT COMPLETE',flush=True);return
 if gpu:
  assert torch.cuda.is_available() and torch.cuda.device_count()>=1
  free,total=torch.cuda.mem_get_info(0)
  assert torch.cuda.get_device_capability(0)[0]>=7,'FP16 GPU required'
  assert free/GIB>=args.min_gpu_free_gib and free/GIB>=args.cap_gib+.8,('GPU memory gate',free/GIB,args.cap_gib)
  torch.cuda.reset_peak_memory_stats(0)
 start=time.monotonic()
 if gpu:r,details=init_offload(args.model,args.cap_gib,args.cpu_cap_gib,'float16',args.threads)
 else:
  r=NativeRunner(args.model,'cpu','bfloat16',args.threads)
  details=dict(execution_device='cpu',quantized=False,device_map=None,official_dtype_preserved=True)
 loaded=time.monotonic()-start
 run=dict(stage=args.stage,kind='runtime',status='loaded',publisher=pin,versions=versions(),execution_dtype='float16' if gpu else 'bfloat16',official_checkpoint_dtype='bfloat16',dtype_conversion=gpu,details=details,model_load_seconds=loaded,seconds=loaded,resources=mem(gpu))
 if gpu:run.update(gpu_name=torch.cuda.get_device_name(0),cuda_capability=list(torch.cuda.get_device_capability(0)))
 log(p,run)
 deck={x['id']:x for x in load(args.deck)}
 for j,id in enumerate(args.ids):
  t0=time.monotonic()
  try:
   e=prep(r,deck[id])
   q0=time.monotonic();pr=r.causal_prefix(e);prefill=time.monotonic()-q0
   if gpu:torch.cuda.synchronize();prefill=time.monotonic()-q0
   q0=time.monotonic();generated,audit,visible=greedy_from_prefix(r,e,pr);gen_time=time.monotonic()-q0
   if gpu:torch.cuda.synchronize();gen_time=time.monotonic()-q0
   row=dict(stage=args.stage,kind='endpoint',id=id,status='pending_singleton_control' if j==0 else 'pending',render_sha=e['prompt_sha'],tokens=e['n'],gold=e['gold'],generated=generated,valid_logit_path=visible,prefill_seconds=prefill,generation_increment_seconds=gen_time,seconds=time.monotonic()-t0,resources=mem(gpu))
   # Raw observed endpoint durable before expensive candidate controls.
   log(p,row)
   if j==0:
    q0=time.monotonic();ref,ref_logits=native_greedy_logits(r,e,use_cache=True)
    ctl=compare_greedy_logits(r,e,generated,ref,audit,ref_logits,args.logit_tol);row['singleton_control']=ctl;row['singleton_seconds']=time.monotonic()-q0
    if not ctl['passed']:
     row['status']='singleton_control_failed';log(p,row);break
   if not args.no_candidate_pool:
    q0=time.monotonic();z=r.score_from_prefix(e,*pr,());row.update(candidate_lp=z['lp'],complete_margin=z['score'],candidate_pool_seconds=time.monotonic()-q0)
   row.update(status='measured',seconds=time.monotonic()-t0,resources=mem(gpu));log(p,row)
  except Exception as ex:
   log(p,dict(stage=args.stage,kind='endpoint',id=id,status='failed',error=repr(ex),seconds=time.monotonic()-t0));raise
 del r;gc.collect()
 if gpu:torch.cuda.empty_cache()
def patch_smoke(args):
    """Offload execution feasibility only, not cross-dtype mechanism parity."""
    out=Path(args.output);comparison=load(out/'offload_comparison.json')
    assert comparison['numerical_score_sentinel_pass'],'Endpoint numerical sentinels must pass before patch feasibility'
    assert args.gpu_window_authorized,'No GPU until parent-cleared window'
    pin=verify_checkpoint(args.model);assert psutil.virtual_memory().available/GIB>=args.min_offload_cpu_gib
    free,total=torch.cuda.mem_get_info(0);assert free/GIB>=args.min_gpu_free_gib and free/GIB>=args.cap_gib+.8
    torch.cuda.reset_peak_memory_stats(0)
    start=time.monotonic()
    r,details=init_offload(args.model,args.cap_gib,args.cpu_cap_gib,'float16',args.threads)
    p=out/'fp16_patch_smoke.jsonl'
    if p.exists():raise SystemExit('Preserve existing patch feasibility log; distinct output required')
    log(p,dict(stage='fp16_patch_smoke',kind='runtime',status='loaded',publisher=pin,details=details,seconds=time.monotonic()-start,resources=mem(True)))
    deck={x['id']:x for x in load(args.deck)}
    assert len(args.ids)==2
    e1,e2=[prep(r,deck[x]) for x in args.ids];assert e1['n']==e2['n'] and e1['regions']==e2['regions']
    cut=args.patch_cut;assert 0<=cut<len(r.layers)
    allmask=list(range(e1['n']))
    base1=r.causal_prefix(e1);base2=r.causal_prefix(e2);h1=r.capture_prompt(e1,cut);h2=r.capture_prompt(e2,cut)
    ref1=r.score_from_prefix(e1,*base1,(None,));ref2=r.score_from_prefix(e2,*base2,(None,))
    controls=[]
    for label,e,own,donor,ownh,donorh,ref in [('a',e1,base1,base2,h1,h2,ref1),('b',e2,base2,base1,h2,h1,ref2)]:
        t0=time.monotonic()
        ident=r.causal_prefix(e,cut,ownh,allmask);empty=r.causal_prefix(e,cut,donorh,[])
        full=r.causal_prefix(e,cut,donorh,allmask)
        si=r.score_from_prefix(e,*ident,(None,));se=r.score_from_prefix(e,*empty,(None,));sf=r.score_from_prefix(e,*full,(None,))
        diff=lambda a,b:max(abs(a['lp'][k]-b['lp'][k]) for k in a['lp'])
        ie=diff(si,ref);ee=diff(se,ref);first=float((full[0]-donor[0]).abs().max())
        generation_ok=si['generated']==se['generated']==ref['generated']
        check=ie<=args.logit_tol and ee<=args.logit_tol and first<=args.logit_tol and generation_ok
        c=dict(stage='fp16_patch_smoke',kind='execution_control',id=label,status='passed' if check else 'failed',cut=cut,mask_n=len(allmask),identity_complete_candidate_LP_error=ie,empty_complete_candidate_LP_error=ee,full_prompt_first_raw_logit_donor_error=first,identity_empty_generation_exact=generation_ok,baseline=ref,full_prompt_swap=sf,seconds=time.monotonic()-t0,resources=mem(True),scope='FP16 dispatched execution only; no BF16 activation/gradient equivalence claim; future candidate tails need not match donor after full prompt-only swap.')
        controls.append(c);log(p,c)
    write(out/'fp16_patch_execution_feasibility.json',dict(passed=all(x['status']=='passed' for x in controls),controls=controls,note='This only checks offloaded-model forward-hook feasibility. Native BF16 model activation and gradient equivalence are NOT established.'))
    del r;gc.collect();torch.cuda.empty_cache()

def compare(args):
 out=Path(args.output);result={}
 def rows(stage):return [json.loads(l) for l in (out/f'{stage}.jsonl').read_text(encoding='utf8').splitlines() if l.strip()]
 cpu=rows('bf16_cpu');off=rows('fp16_offload')
 rc=next(x for x in cpu if x['kind']=='runtime');rg=next(x for x in off if x['kind']=='runtime')
 assert rc['publisher']['revision']==rg['publisher']['revision']==PIN and rc['publisher']['files']==rg['publisher']['files']
 a={r['id']:r for r in cpu if r['kind']=='endpoint' and r['status']=='measured'};b={r['id']:r for r in off if r['kind']=='endpoint' and r['status']=='measured'}
 per=[]
 for id in sorted(set(a)&set(b)):
  x,y=a[id],b[id];assert x['render_sha']==y['render_sha'] and x['tokens']==y['tokens'] and x['gold']==y['gold']
  generated_exact=x['generated']['ids']==y['generated']['ids'] and x['generated']['terminated']==y['generated']['terminated']
  pa={tuple(z['prefix']):z for z in x['valid_logit_path']};pb={tuple(z['prefix']):z for z in y['valid_logit_path']};same_prefixes=pa.keys()==pb.keys();errs=[]
  for k in set(pa)&set(pb):
   assert pa[k]['valid_tokens']==pb[k]['valid_tokens'];errs.append(max(abs(u-v) for u,v in zip(pa[k]['valid_logps'],pb[k]['valid_logps'])))
  mx=max(errs,default=float('inf'));vp=same_prefixes and mx<=args.logit_tol
  lp_err=None;margin_err=None
  if 'candidate_lp' in x and 'candidate_lp' in y:
   assert x['candidate_lp'].keys()==y['candidate_lp'].keys();lp_err=max(abs(x['candidate_lp'][k]-y['candidate_lp'][k]) for k in x['candidate_lp']);margin_err=abs(x['complete_margin']-y['complete_margin'])
  per.append(dict(id=id,exact_greedy_ids=generated_exact,same_actual_generated_prefixes=same_prefixes,valid_lp_max_abs=mx,valid_lp_pass=vp,candidate_lp_max_abs=lp_err,complete_margin_abs_diff=margin_err,behavior_gate=generated_exact,numerical_score_gate=generated_exact and vp and lp_err is not None and lp_err<=args.logit_tol and margin_err<=2*args.logit_tol,CPU_greedy=x['generated'],GPU_greedy=y['generated'],cpu_seconds=x['seconds'],gpu_seconds=y['seconds'],speedup=x['seconds']/max(y['seconds'],1e-9),cpu_prefill_seconds=x['prefill_seconds'],gpu_prefill_seconds=y['prefill_seconds']))
 complete=set(a)==set(b)==set(args.ids)
 result=dict(complete=complete,behavioral_sentinel_pass=complete and all(x['behavior_gate'] for x in per),numerical_score_sentinel_pass=complete and all(x['numerical_score_gate'] for x in per),rows=per,valid_LP_and_candidate_tolerance_nats=args.logit_tol,margin_tolerance_nats=2*args.logit_tol,scope='Only these measured sentinels; FP16 GPU/CPU offload remains distinct from official BF16 CPU. Never pool mechanism outcomes or claim activation equivalence from endpoint controls.')
 write(out/'offload_comparison.json',result);print(json.dumps(result,indent=2),flush=True)
def main():
 p=argparse.ArgumentParser();p.add_argument('--stage',required=True,choices=['bf16_cpu','fp16_offload','weight_audit','compare','fp16_patch_smoke'])
 p.add_argument('--model');p.add_argument('--deck');p.add_argument('--output',required=True);p.add_argument('--ids',nargs='+',default=list(DEFAULT_IDS));p.add_argument('--threads',type=int,default=6);p.add_argument('--cap-gib',type=float,default=4.0);p.add_argument('--cpu-cap-gib',type=float,default=12.0)
 p.add_argument('--min-cpu-gib',type=float,default=12.0);p.add_argument('--min-offload-cpu-gib',type=float,default=9.0);p.add_argument('--min-gpu-free-gib',type=float,default=5.0);p.add_argument('--gpu-window-authorized',action='store_true');p.add_argument('--logit-tol',type=float,default=.06);p.add_argument('--no-candidate-pool',action='store_true');p.add_argument('--patch-cut',type=int,default=18)
 args=p.parse_args()
 if args.stage=='compare':compare(args)
 elif args.stage=='fp16_patch_smoke':
  assert args.model and args.deck;patch_smoke(args)
 else:
  assert args.model and (args.deck or args.stage=='weight_audit')
  bench(args)
if __name__=='__main__':main()

