"""Resident exact late-suffix rank pilot (FP16 native checkpoint weights).
No claim of BF16 gradient equivalence. Full offload controls are prerequisite.
Fresh direct HF late-module replay compared against captured full-model LPs.
"""
import collections, gc, json, math, time
from pathlib import Path
import torch
from transformers import AutoConfig,AutoTokenizer,AutoModelForCausalLM,GenerationConfig
from accelerate import init_empty_weights
from accelerate.utils import set_module_tensor_to_device
from safetensors import safe_open
from native_runner import NativeRunner,get_layers,SEEDS
from run_exp3_optimized import prep

def resident_suffix(model_dir,cut,device='cuda:0',dtype='float16',threads=4):
    root=Path(model_dir);torch.set_num_threads(threads);dt=getattr(torch,dtype);dev=torch.device(device)
    cfg=AutoConfig.from_pretrained(root,local_files_only=True,trust_remote_code=False);cfg._attn_implementation='eager'
    with init_empty_weights(include_buffers=False):m=AutoModelForCausalLM.from_config(cfg,trust_remote_code=False,torch_dtype=dt,attn_implementation='eager')
    idx=root/'model.safetensors.index.json'
    if idx.exists():mapping=json.loads(idx.read_text(encoding='utf8'))['weight_map']
    else:
        mapping={}
        for fn in root.glob('model*.safetensors'):
            with safe_open(str(fn),framework='pt',device='cpu') as f:
                for key in f.keys():mapping[key]=fn.name
    n=cfg.num_hidden_layers;selected=[]
    for k in mapping:
        if k.startswith(('model.layers.',)):
            j=int(k.split('.')[2])
            if j>=cut:selected.append(k)
        elif k.startswith(('model.embed_tokens.','model.norm.','lm_head.')):selected.append(k)
    assert all(any(k.startswith(f'model.layers.{j}.') for k in selected) for j in range(cut,n))
    assert any(k.startswith('model.norm.') for k in selected) and any(k.startswith('model.embed_tokens.') for k in selected)
    by=collections.defaultdict(list)
    for k in selected:by[mapping[k]].append(k)
    for fn,keys in by.items():
        with safe_open(str(root/fn),framework='pt',device='cpu') as f:
            for k in keys:set_module_tensor_to_device(m,k,dev,value=f.get_tensor(k),dtype=dt)
    m.tie_weights()
    for j in range(cut,n):
        for name,p in m.model.layers[j].named_parameters():assert p.device==dev and p.dtype==dt,(j,name,p.device,p.dtype)
        m.model.layers[j].to(dev)
    m.model.rotary_emb.to(dev);m.model.norm.to(dev);m.lm_head.to(dev)
    assert m.lm_head.weight.device==dev and m.lm_head.weight.dtype==dt
    if cfg.tie_word_embeddings:assert m.lm_head.weight.data_ptr()==m.model.embed_tokens.weight.data_ptr()
    m.eval().requires_grad_(False)
    m.generation_config=GenerationConfig.from_pretrained(root,local_files_only=True)
    r=NativeRunner.__new__(NativeRunner);r.m=m;r.t=AutoTokenizer.from_pretrained(root,local_files_only=True,trust_remote_code=False);r.layers=get_layers(m);r.dev=dev;r.dtype=dtype
    e=m.generation_config.eos_token_id;r.ends=sorted(set(e if isinstance(e,(list,tuple)) else [e or r.t.eos_token_id]))
    r.counts=collections.defaultdict(int);r.fast=True;r.model_dir=str(root);r.candidate_batch=2;r.activation_dir=None;r.checkpoint_grad=False;r.weighted_gradient=True;r.serial=0
    resident=sum(p.numel()*p.element_size() for p in m.parameters() if p.device.type!='meta')
    return r,dict(cut=cut,loaded_parameters=len(selected),logical_resident_bytes=resident,device=str(dev),dtype=dtype,lower_layers_meta=True,weights_quantized=False)

def prepare_rank_payload(r,a,rows,es,pair_id,contrast,diagnostic,clock):
    from run_exp3_12h_budget import teacher,lp_error,log,write,TOL
    cut=31;out=Path(a.output);f=out/'rank_payload.pt'
    if f.exists():return
    allmask=list(range(es[0]['n']))
    states=[];lp=[];hs=[]
    for e in es:
        clock.check('teacher',12);t=time.monotonic();s,l=r.capture_candidates(e,[cut]);clock.add('teacher',time.monotonic()-t)
        clock.check('prefill',6);t=time.monotonic();h=r.capture_prompt(e,cut);clock.add('prefill',time.monotonic()-t)
        states.append(s);lp.append(l);hs.append(h)
    full=[];donor=[]
    for i,e in enumerate(es):
        full.append(teacher(r,e,clock,cut,hs[1-i],allmask))
        donor.append(teacher(r,e,clock,cut,full=states[1-i][cut]))
    err=[lp_error(donor[i],lp[1-i]) for i in (0,1)];good=max(err)<=TOL
    log(out/'rank_payload_controls.jsonl',dict(kind='rank_payload',id=pair_id,contrast=contrast,cut=cut,status='measured' if good else 'control_failed',diagnostic_only=diagnostic,baseline_lp=lp,prompt_full_lp=full,teacher_full_sequence_lp=donor,teacher_full_sequence_control_errors=err))
    if not good:return
    payload=dict(rows=list(rows),states=states,hs=hs,baseline_lp=lp,full_prompt_lp=full,cut=cut,pair_id=pair_id,contrast=contrast,diagnostic_only=diagnostic,scope='Fixed late cut=31, first structurally aligned one-space neutral/mention pair. No outcome-based choice.')
    tmp=out/'rank_payload.tmp';torch.save(payload,tmp);tmp.replace(f)

def run_rank(a,clock):
    from run_exp3_12h_budget import lp_error,log,write,direct_pref,score_requests,public,TOL
    import benchmark_native_offload as bo
    import psutil
    out=Path(a.output);f=out/'rank_payload.pt';dest=out/'rank_fp16.jsonl'
    if not f.exists():log(dest,dict(kind='rank',id='payload',status='not_reached'));return
    assert a.gpu_window_authorized and psutil.virtual_memory().available/1024**3>=9 and torch.cuda.mem_get_info(0)[0]/1024**3>=4.5
    pin=bo.verify_checkpoint(a.model);x=torch.load(f,map_location='cpu',weights_only=True);cut=x['cut'];assert cut==31
    r,detail=resident_suffix(a.model,cut,threads=a.threads);r.candidate_batch=1;e,g=[prep(r,z) for z in x['rows']];es=[e,g];st=x['states'];hs=x['hs'];pid=x['pair_id'];diag=x['diagnostic_only']
    log(dest,dict(kind='rank_runtime',id=pid,status='loaded',details=detail,publisher=pin,diagnostic_only=diag))
    ctl=[]
    for i,u in enumerate(es):
        clock.check('rank_control',10);t=time.monotonic()
        own,other=st[i],st[1-i];h,don=hs[i],hs[1-i]
        replay=r.evaluate(u,cut,own);identity=r.evaluate(u,cut,own,h=h);empty=r.evaluate(u,cut,own,h=don,mask=[]);swap=r.evaluate(u,cut,own,full_source=other);full=r.evaluate(u,cut,own,h=don)
        err=dict(replay=lp_error(replay['lp'],x['baseline_lp'][i]),identity=lp_error(identity['lp'],x['baseline_lp'][i]),empty=lp_error(empty['lp'],x['baseline_lp'][i]),teacher_full_sequence=lp_error(swap['lp'],x['baseline_lp'][1-i]),prompt_full=lp_error(full['lp'],x['full_prompt_lp'][i]))
        ctl.append(dict(direction=i,errors=err,passed=max(err.values())<=TOL));clock.add('rank_control',time.monotonic()-t)
    good=all(z['passed'] for z in ctl)
    log(dest,dict(kind='rank_controls',id=pid,status='measured' if good else 'control_failed',cut=cut,controls=ctl,diagnostic_only=diag))
    if not good:return
    # Stop on time rather than falling through an unbounded rank call. Two
    # midpoint nodes is an explicitly coarse IG quadrature (not eight-node study).
    # Use exact complete-answer gradients from same resident HF suffix.
    clock.check('rank',60);t=time.monotonic()
    rank=r.rank(e,g,cut,st[0],st[1],hs[0],hs[1],nodes=2,k=3)
    clock.add('rank',time.monotonic()-t)
    assert all(math.isfinite(v) for key in ('signed','local') for q in rank[key] for v in q) and all(math.isfinite(v) for v in rank['norm'])
    base=[r.score_dict(u,x['baseline_lp'][i]) for i,u in enumerate(es)];full=[r.score_dict(u,x['full_prompt_lp'][i]) for i,u in enumerate(es)]
    truth=[f-b for f,b in zip(full,base)]
    log(dest,dict(kind='rank_selection',id=pid,status='measured',cut=cut,nodes=2,k=3,rank=rank,endpoints=base,full_effects=truth,closure=[i-t for i,t in zip(rank['integrated_sum'],truth)],diagnostic_only=diag,compute='same three-token intervention budget, signed 2-node IG costs more gradients than local/norm/random; not equal compute',seconds=time.monotonic()-t))
    measured={}
    for method,mask in rank['masks'].items():
        clock.check('mask_score',8);t=time.monotonic()
        z=[r.evaluate(u,cut,st[i],h=hs[1-i],mask=mask) for i,u in enumerate(es)];eff=[q['score']-base[i] for i,q in enumerate(z)];err=[abs(q-t) for q,t in zip(eff,truth)]
        v=dict(mask=mask,lp=[q['lp'] for q in z],effects=eff,absolute_error=err,normalized_error=[q/max(abs(t),1e-6) for q,t in zip(err,truth)])
        measured[method]=v;log(dest,dict(kind='rank_mask_score',id=pid,cut=cut,method=method,status='measured',diagnostic_only=diag,**v,seconds=time.monotonic()-t));clock.add('mask_score',time.monotonic()-t)
    # To get generated answers, reload actual full offloaded native runtime;
    # never synthesize outputs from the candidate pool or suffix score.
    del r,e,g,es;gc.collect();torch.cuda.empty_cache()
    clock.check('reload_full_for_generation',120)
    from run_exp3_12h_budget import teacher
    r,detail=bo.init_offload(a.model,a.cap_gib,12.,'float16',a.threads);r.candidate_batch=1;es=[prep(r,z) for z in x['rows']]
    for method,v in measured.items():
        clock.check('rank_decode',30);t=time.monotonic();mask=v['mask']
        tf=[teacher(r,u,clock,cut,hs[1-i],mask) for i,u in enumerate(es)]
        err=[lp_error(tf[i],v['lp'][i]) for i in (0,1)];ok=max(err)<=TOL
        gs=[[r.generate(u,cut,hs[1-i],mask,seed=s) for s in (None,)+SEEDS] for i,u in enumerate(es)]
        log(dest,dict(kind='rank_mask_decode',id=pid,cut=cut,method=method,status='measured' if ok else 'control_failed',mask=mask,lp_error=err,direct_teacher_lp=tf,generated=gs,diagnostic_only=True,seconds=time.monotonic()-t));clock.add('rank_decode',time.monotonic()-t)
