"""Standalone sample of the complete-answer reciprocal residual-patching assay.
Native HF FP32, one preselected held-out pair, exact complete answer + model EOS.
This is a readable demonstration, not a replacement for the archived native grids.
"""
import contextlib, math, re
def demonstrate(model, tok, deck, examples, pair_id='en:2:01:0:0:ledger', nodes=8, shortlist=8, k=3, tolerance=5e-4, wider_local_shortlist=10):
    import torch
    model.eval()
    for p in model.parameters():p.requires_grad_(False)
    device=model.get_input_embeddings().weight.device
    d={r['id']:r for r in deck}
    a=d[pair_id]
    b=d[pair_id.replace(':0:0:ledger',':0:1:ledger')]
    gold=a['key']; assert gold==b['key']
    candidates=[gold]+sorted(set(re.findall(r'\b[0-9]+\b',a['prompt']))-{gold},key=int)
    assert len(candidates)==5 and set(candidates)==set(re.findall(r'\b[0-9]+\b',b['prompt']))
    def text(p):
        return tok.apply_chat_template([{'role':'user','content':examples[p['language']]+p['prompt']}],tokenize=False,add_generation_prompt=True)+'Answer: '
    texts=[text(a),text(b)]
    ids=lambda s:tok(s,add_special_tokens=False).input_ids
    prompts=list(map(ids,texts))
    if len(prompts[0])!=len(prompts[1]):
        return {'status':'unaligned_lengths','pair':pair_id,'lengths':list(map(len,prompts))}
    n=len(prompts[0])
    labels={}
    for v in candidates:
        seq=[ids(s+v) for s in texts]
        if any(seq[i][:n]!=prompts[i] for i in (0,1)) or seq[0][n:]!=seq[1][n:] or not seq[0][n:]:
            return {'status':'unstable_answer_boundary','pair':pair_id,'candidate':v}
        labels[v]=seq[0][n:]
    if len(set(map(tuple,labels.values())))!=len(labels):return {'status':'candidate_alias','pair':pair_id}
    e=model.generation_config.eos_token_id or tok.eos_token_id
    eos=list(sorted(set(e if isinstance(e,(list,tuple)) else [e])))
    assert all(x is not None for x in eos)
    layer_index=len(model.model.layers)//2
    layer=model.model.layers[layer_index]
    tensors=[torch.tensor([x],device=device) for x in prompts]
    count={'capture':0,'score':0,'gradient':0}
    @contextlib.contextmanager
    def hooked(fn):
        handle=layer.register_forward_pre_hook(fn)
        try:yield
        finally:handle.remove()
    def inputs(i,v):
        y=torch.tensor(labels[v],device=device)
        return torch.cat((tensors[i],y[None]),dim=1),y
    def capture(i,v):
        x,y=inputs(i,v); hs=[]
        def hook(_,args):hs.append(args[0][0].detach().clone())
        with torch.no_grad(),hooked(hook):model(input_ids=x,use_cache=False,logits_to_keep=1)
        count['capture']+=1
        return hs[0].float()
    full=[{v:capture(i,v) for v in candidates} for i in (0,1)]
    H=[torch.stack([h[v][:n] for v in candidates]) for h in full]
    def cand(i,v,state=None,grad=False):
        x,y=inputs(i,v)
        leaf=state.detach().float().requires_grad_(grad) if state is not None else None
        def hook(_,args):
            z=args[0]; return (torch.cat((leaf.to(z.dtype)[None],z[:,leaf.shape[0]:]),dim=1),*args[1:])
        count['gradient' if grad else 'score']+=1
        with torch.set_grad_enabled(grad), (hooked(hook) if leaf is not None else contextlib.nullcontext()):
            logits=model(input_ids=x,use_cache=False,logits_to_keep=len(y)+1).logits[0,-(len(y)+1):].float().log_softmax(-1)
            lp=logits[:-1].gather(1,y[:,None]).sum()+torch.logsumexp(logits[-1,eos],dim=-1)
            g=torch.autograd.grad(lp,leaf)[0].detach() if grad else None
        return float(lp.detach()),g
    def score(i,h=None,grad=False,teacher_donor=None):
        v=[cand(i,c,full[teacher_donor][c] if teacher_donor is not None else (None if h is None else h[j]),grad) for j,c in enumerate(candidates)]
        lp=torch.tensor([a[0] for a in v],dtype=torch.float64)
        denom=float(torch.logsumexp(lp[1:],dim=0)); val=float(lp[0])-denom
        g=torch.stack([v[0][1]]+[v[j][1]*(-math.exp(v[j][0]-denom)) for j in range(1,len(v))]) if grad else None
        return val,g,{c:float(p) for c,p in zip(candidates,lp)}
    native=[score(i)[0] for i in (0,1)]
    selfswap=[score(i,H[i])[0] for i in (0,1)]
    full_tf=[score(i,teacher_donor=1-i)[0] for i in (0,1)]
    target=[score(i,H[1-i])[0] for i in (0,1)]
    err=max([abs(native[i]-selfswap[i]) for i in (0,1)]+[abs(full_tf[i]-native[1-i]) for i in (0,1)])
    result={'status':'measured' if err<=tolerance else 'failed_controls','pair':pair_id,'prompt_tokens':n,'cut':layer_index,'gold':gold,'candidate_values':candidates,'eos_token_ids':eos,'native':native,'identity':selfswap,'full_teacher_forced_swap':full_tf,'full_prompt_swap':target,'control_error':err,'token_text':[tok.convert_ids_to_tokens(x) for x in prompts]}
    print('Native/full/identity controls checked:',err,flush=True)
    if err>tolerance:return result
    directions=[]
    for i in (0,1):
        print('Direction',i,'of 2; estimating signed path credit',flush=True)
        h=H[i]; delta=H[1-i]-h; effect=target[i]-selfswap[i]
        g0=score(i,h,True)[1]; local=(g0*delta).sum((0,2))
        signed=torch.zeros_like(local)
        for j in range(nodes):
            grad=score(i,h+(j+.5)/nodes*delta,True)[1]
            signed+=(grad*delta).sum((0,2))/nodes
            if (j+1)%4==0 or j+1==nodes:print('  midpoint nodes',j+1,'/',nodes,flush=True)
        norm=delta.square().sum((0,2)).sqrt()
        sign=1 if effect>=0 else -1
        cache={}
        def exact(pos):
            key=tuple(sorted(pos))
            if key not in cache:
                p=h.clone();p[:,list(key),:]=H[1-i][:,list(key),:];cache[key]=score(i,p)[0]
            return cache[key]
        rankings={'signed':signed*sign,'local':local*sign,'norm':norm,'wider_local':local*sign}
        methods={}
        for name,credit in rankings.items():
            print('  exact replay:',name,flush=True)
            width=wider_local_shortlist if name=='wider_local' else shortlist
            pool=sorted(range(n),key=lambda x:(-float(credit[x]),x))[:width];chosen=[]
            queries=0
            for j in range(k):
                opts=[p for p in pool if p not in chosen]
                trial=[(abs(exact(chosen+[p])-target[i]),p) for p in opts]; queries+=len(opts)
                chosen.append(min(trial)[1])
            final=exact(chosen)
            methods[name]={'positions':chosen,'score':final,'abs_error':abs(final-target[i]),'logical_exact_mask_budget':queries}
        directions.append({'recipient':i,'donor':1-i,'full_effect':effect,'signed_sum':float(signed.sum()),'closure_residual':float(signed.sum())-effect,'methods':methods,'signed_credit':signed.detach().cpu().tolist(),'local_credit':local.detach().cpu().tolist()})
    result.update(directions=directions,cost=count,nodes=nodes,device=str(device),dtype=str(model.dtype))
    return result

