"""Experimental exact prefix-sharing for complete-answer score gradients.

Uses the native residual cut, native transformer layers and a differentiable
DynamicCache. A common prompt state is evaluated once. Candidate-specific
teacher-forced continuation states at the cut are then replayed from their
captured native values, reusing prompt K/V. No approximation of the score or
gradient. Restricted to contexts shorter than any sliding window, and to
native Qwen3/Cohere2 residual architecture. Must pass real model parity gates
before scientific use; random-weight tests are only engineering validation.
"""
from __future__ import annotations
import copy
import time
import torch
from transformers.cache_utils import DynamicCache

def shared_prefix_evaluate(r,e,cut,states,h,grad=False,mask=None,base_atol=1e-5,query_pad=16):
    if query_pad>1 and (r.m.config.model_type!='qwen3' or any(getattr(l,'attention_type',None)!='full_attention' for l in r.layers[cut:])):
        raise NotImplementedError('Future residual query padding is restricted to Qwen3 full attention')
    if r.m.config.model_type not in ('qwen3','cohere2'):
        raise NotImplementedError('Unsupported architecture')
    n=e['n'];cfg=r.m.model.config
    lengths=[g['length'] for g in e['groups'].values()]
    window=getattr(cfg,'sliding_window',None)
    if window is not None and any(getattr(l,'attention_type',None)=='sliding_attention' for l in r.layers[cut:]):
        if n+max(lengths)>window:
            raise ValueError('Caching optimization excludes truncated sliding windows')
    # Prefix candidate states are identical by causal dependence in exact arithmetic.
    # Native numeric shape/kernel differences are not silently ignored when patching
    # a partial mask. For full-state interpolation, all groups receive the same h.
    leaf=h.detach().to(device=r.dev,dtype=torch.float32).requires_grad_(grad)
    first_group=next(iter(e['groups']))
    base_first=r.load_state(states[cut][first_group])
    prefix0=base_first[0,:n]
    if mask is not None:
        max_spread=0.
        for key,g in e['groups'].items():
            orig=r.load_state(states[cut][key])[:,:n]
            max_spread=max(max_spread,float((orig-prefix0[None]).abs().max()))
        if max_spread>base_atol:
            raise ValueError(f'Candidate-specific prompt state spread {max_spread} > {base_atol}')
    else:max_spread=None
    xx=leaf.to(prefix0.dtype)
    if mask is not None:
        m=torch.zeros(n,device=r.dev,dtype=torch.bool);m[list(mask)]=True
        xx=torch.where(m[:,None],xx,prefix0)
    cache=DynamicCache(config=cfg)
    t0=time.monotonic()
    def forward_layers(x,start,ca):
        q=x.shape[1]
        cp=torch.arange(start,start+q,device=x.device)
        keys=torch.arange(start+q,device=x.device)
        att=torch.zeros((1,1,q,start+q),device=x.device,dtype=x.dtype)
        att=att.masked_fill(keys[None,:]>cp[:,None],torch.finfo(x.dtype).min)
        pids=cp[None];rot=r.m.model.rotary_emb(x,pids)
        for layer in r.layers[cut:]:
            out=layer(x,attention_mask=att,position_embeddings=rot,position_ids=pids,
                      past_key_values=ca,cache_position=cp,use_cache=True)
            x=out[0] if isinstance(out,tuple) else out
        return x
    def project(x):
        logits=r.m.lm_head(r.m.model.norm(x))
        if r.m.config.model_type=='cohere2':logits=logits*r.m.logit_scale
        return logits.float()
    seq={}
    with torch.set_grad_enabled(grad):
        prompt_hidden=forward_layers(xx[None],0,cache)
        prefix_logit=project(prompt_hidden[:,-min(n,query_pad):,:])[:,-1:,:]
        for key,g in e['groups'].items():
            tail=r.load_state(states[cut][key])[:,n:,:]
            if tail.shape[1]!=g['length']:raise ValueError('Candidate tail state shape mismatch')
            # Cache update is out-of-place for DynamicLayer / DynamicSlidingWindowLayer.
            # Clone the Python containers and repeat tensors without detaching their graph.
            branch=copy.copy(cache);branch.layers=[copy.copy(c) for c in cache.layers]
            for j in range(cut,len(branch.layers)):
                if branch.layers[j].keys is None or branch.layers[j].keys.shape[-2]!=n:
                    raise ValueError('Unexpected prefix cache length')
                branch.layers[j].batch_repeat_interleave(tail.shape[0])
            real_l=tail.shape[1]
            if real_l<query_pad:
                # Future residual dummies at the same native cut. Causal mask
                # prevents any effect on actual answer-token queries. No dummy
                # score or continuation is retained; discard branch after use.
                dummy=torch.zeros((tail.shape[0],query_pad-real_l,tail.shape[2]),device=tail.device,dtype=tail.dtype)
                tail=torch.cat((tail,dummy),dim=1)
            out=forward_layers(tail,n,branch)
            logits=torch.cat((prefix_logit.expand(tail.shape[0],-1,-1),project(out)[:,:real_l]),dim=1)
            ps=r.complete_lp(logits,g['tail'])
            seq.update({v:ps[j] for j,v in enumerate(g['vals'])})
        margin=seq[e['gold']]-torch.logsumexp(torch.stack([seq[v] for v in e['values'] if v!=e['gold']]),dim=0)
        gradient=torch.autograd.grad(margin,leaf)[0].detach().cpu() if grad else None
    r.counts['shared_prefix_forward']+=1
    r.counts['shared_tail_group']+=len(e['groups'])
    if grad:r.counts['shared_margin_backward']+=1
    return {'score':float(margin.detach()),'lp':{k:float(v.detach()) for k,v in seq.items()},'grad':gradient,
            'prefix_spread':max_spread,'seconds':time.monotonic()-t0,
            'compute':{'prefix_forward_tokens':n,'tail_forward_tokens':sum(g['length']*len(g['vals']) for g in e['groups'].values()),'suffix_layers':len(r.layers)-cut,'margin_backward_calls':int(grad),'query_pad':query_pad}}

def verify_shared(r,e,cut,states,h,score_tol=.002,grad_atol=1e-5,grad_rtol=.01,query_pad=16):
    direct=r.evaluate(e,cut,states,h=h,grad=True)
    shared=shared_prefix_evaluate(r,e,cut,states,h,grad=True,query_pad=query_pad)
    err=max(abs(direct['lp'][k]-shared['lp'][k]) for k in direct['lp'])
    diff=direct['grad']-shared['grad']
    maxg=float(diff.abs().max());rel=float(diff.norm()/direct['grad'].norm().clamp_min(1e-12))
    ok=err<=score_tol and (maxg<=grad_atol or rel<=grad_rtol)
    return {'pass':ok,'max_candidate_score_error':err,'margin_error':abs(direct['score']-shared['score']),
            'max_gradient_error':maxg,'relative_gradient_error':rel,'score_tol':score_tol,'grad_atol':grad_atol,'grad_rtol':grad_rtol,
            'shared_compute':shared['compute'],'shared_seconds':shared['seconds'],'query_pad':query_pad}



@torch.no_grad()
def capture_candidates_shared(r,e,cuts):
    """Exact native model prefix+cached candidate tails; no gradient.

    Returns states compatible with NativeRunner.evaluate and exact candidate LP.
    Engineering optimisation: compare direct capture and native LP on actual
    checkpoints before adopting. Candidate tail batch uses native cache
    branch and exact suffix input IDs; no state reconstruction from text.
    """
    from collections import defaultdict
    from contextlib import contextmanager
    @contextmanager
    def install(pairs):
        hs=[layer.register_forward_pre_hook(h) for layer,h in pairs]
        try:yield
        finally:
            for h in reversed(hs):h.remove()
    cuts=[cuts] if isinstance(cuts,int) else list(cuts)
    cfg=r.m.model.config;n=e['n'];window=getattr(cfg,'sliding_window',None)
    if window and n+max(g['length'] for g in e['groups'].values())>window:
        raise ValueError('Capture optimization excludes truncated sliding windows')
    pre_states={}
    def mark_pre(c):
        def cb(_,ar):pre_states[c]=ar[0].detach().cpu().clone()
        return cb
    with install([(r.layers[c],mark_pre(c)) for c in cuts]):
        pre=r.m(input_ids=e['x'],attention_mask=torch.ones_like(e['x']),use_cache=True,logits_to_keep=1)
    if not isinstance(pre.past_key_values,DynamicCache):
        raise NotImplementedError('Expected native DynamicCache')
    first=pre.logits[:,-1:,:]
    states={c:{} for c in cuts};lp={}
    cache=pre.past_key_values
    r.counts['shared_capture_prefill']+=1
    for key,g in e['groups'].items():
        tail_states={}
        def mark_tail(c):
            def cb(_,ar):tail_states[c]=ar[0].detach().cpu().clone()
            return cb
        branch=copy.copy(cache);branch.layers=[copy.copy(layer) for layer in cache.layers]
        B=len(g['vals']);branch.batch_repeat_interleave(B)
        mask=torch.ones((B,n+g['length']),device=r.dev,dtype=torch.long)
        with install([(r.layers[c],mark_tail(c)) for c in cuts]):
            out=r.m(input_ids=g['tail'],attention_mask=mask,past_key_values=branch,use_cache=True,logits_to_keep=g['length'])
        pred=torch.cat((first.expand(B,-1,-1),out.logits),dim=1)
        lp.update(zip(g['vals'],r.complete_lp(pred,g['tail']).tolist()))
        for c in cuts:states[c][key]=torch.cat((pre_states[c].expand(B,-1,-1),tail_states[c]),dim=1)
        r.counts['shared_capture_tail_group']+=1
    return states,lp

def verify_capture_shared(r,e,cuts,score_tol=.002,state_tol=1e-4):
    t0=time.monotonic();direct,lp0=r.capture_candidates(e,cuts);t_direct=time.monotonic()-t0
    t0=time.monotonic();shared,lp1=capture_candidates_shared(r,e,cuts);t_shared=time.monotonic()-t0
    errs={};relative={}
    for c in direct:
        errs[str(c)]=max(float((r.load_state(direct[c][k]).float()-r.load_state(shared[c][k]).float()).abs().max()) for k in direct[c])
        relative[str(c)]=max(float((r.load_state(direct[c][k]).float()-r.load_state(shared[c][k]).float()).norm()/r.load_state(direct[c][k]).float().norm().clamp_min(1e-12)) for k in direct[c])
    err=max(abs(lp0[k]-lp1[k]) for k in lp0)
    return {'pass':err<=score_tol and all(x<=state_tol for x in errs.values()),
        'max_candidate_lp_error':err,'state_max_errors':errs,'state_relative_L2_errors':relative,'score_tol':score_tol,'state_tol':state_tol,
        'direct_seconds':t_direct,'shared_seconds':t_shared},(direct,lp0),(shared,lp1)


def verify_capture_one(r,e,cuts,shared_states,shared_lp,score_tol=.002,state_tol=1e-4,relative_tol=1e-5):
    """Direct native replay of recipient gold candidate, all requested cuts;
    confirms real pair-specific shared-prefix captures without direct replay
    of every candidate. Selection of this candidate is prespecified, not
    based on observed outputs. Shared logp for all candidates remains stored.
    """
    gold=e['gold'];key=next(k for k,g in e['groups'].items() if gold in g['vals']);g=e['groups'][key]
    j=g['vals'].index(gold)
    sub={**e,'groups':{key:{**g,'vals':[gold],'input':g['input'][j:j+1],'tail':g['tail'][j:j+1]}}}
    t0=time.monotonic();direct,lp=r.capture_candidates(sub,cuts)
    maxes=[];rels=[]
    for c in cuts:
        a=r.load_state(direct[c][key]).float();b=r.load_state(shared_states[c][key])[j:j+1].float();d=a-b
        maxes.append(float(d.abs().max()));rels.append(float(d.norm()/a.norm().clamp_min(1e-12)))
    err=abs(lp[gold]-shared_lp[gold])
    return {'pass':err<=score_tol and (max(maxes)<=state_tol or max(rels)<=relative_tol),
      'candidate':gold,'lp_error':err,'state_max_error':max(maxes),'state_rel_L2_error':max(rels),
      'direct_one_seconds':time.monotonic()-t0,'score_tol':score_tol,'state_tol':state_tol,'relative_tol':relative_tol}
