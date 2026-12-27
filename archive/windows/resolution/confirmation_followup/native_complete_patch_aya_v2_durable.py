"""Complete-answer, patch-space signed shortlist with budget-matched reciprocal replay."""
import argparse, contextlib, hashlib, itertools, json, math, time, re, sqlite3, zlib
from pathlib import Path
from torch.utils.checkpoint import checkpoint
import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from signed_panel_replay import EX, get_layers

def freeze(deck, assay):
    by={z["id"]:z for z in deck}
    if assay=="cross-world":
        return deck
    out=[]
    for l,f,w in itertools.product(("en","sw"),range(4),("01","11")):
        pre=f"{l}:{f}:{w}:0:"
        a,b=(by[pre+str(c)+":ledger"] for c in (0,1))
        u=by[pre+"0:official"]["key"]
        y=a["key"]; spectator=by[pre+"0:separate"]["key"]
        assert by[pre+"1:official"]["key"]==u and y==b["key"]
        exact_values=lambda s:set(re.findall(r"\b[0-9]+\b",s))
        va,vb=exact_values(a["prompt"]),exact_values(b["prompt"])
        assert va==vb and len(va)==5 and {"0",y,spectator,u}<=va, (a["id"],va)
        values=[y]+sorted(va-{y},key=int)
        out.append(dict(id=a["id"],lang=l,family=f,world=w,split="development" if f<2 else "heldout",
          a=a["prompt"],b=b["prompt"],golda=y,goldb=y,model_values=values,allowed_source=u))
    return out

@contextlib.contextmanager
def hooks(*pairs):
    hs=[layer.register_forward_pre_hook(fn) for layer,fn in pairs]
    try:yield
    finally:
        for h in hs[::-1]:h.remove()

def logmass(x):
    a=max(x);return a+math.log(sum(math.exp(z-a) for z in x))

def run(m,t,layer,r,args):
    dev=m.get_input_embeddings().weight.device
    end_id=t.eos_token_id
    eos_decl=m.generation_config.eos_token_id
    end_ids=tuple(sorted(set(eos_decl if isinstance(eos_decl,(list,tuple)) else [eos_decl or end_id])))
    if end_id is None or any(x is None for x in end_ids):raise ValueError("No exact EOS declared")
    lang=r["lang"]
    def txt(s):
        b=EX[lang]+s
        z=t.apply_chat_template([{"role":"user","content":b}],tokenize=False,add_generation_prompt=True,enable_thinking=False) if t.chat_template else b+"\n"
        if z.endswith("<think>\n"):z+="\n</think>\n\n"
        return z+("Jibu: " if lang=="sw" else "Answer: ")
    def ids(s):
        return t(s,add_special_tokens=False).input_ids
    xa,xb=[txt(r[k]) for k in ("a","b")]
    a,b=map(ids,(xa,xb))
    public={k:v for k,v in r.items() if k not in ("a","b")}
    if len(a)!=len(b):return dict(public,status="unaligned_lengths",lengths=[len(a),len(b)])
    n=len(a); lens=[len(a),len(b)]; public["lengths"]=lens
    rr={val:ids(xa+val) for val in r["model_values"]}; twin={val:ids(xb+val) for val in r["model_values"]}
    if any(rr[v][:n]!=a or twin[v][:n]!=b or rr[v][n:]!=twin[v][n:] or not rr[v][n:] for v in rr):return dict(public,status="unstable_answer_boundary")
    labels={v:rr[v][n:] for v in rr}
    if len(set(map(tuple,labels.values())))!=len(labels):return dict(public,status="candidate_alias")
    A=torch.tensor([a],device=dev);B=torch.tensor([b],device=dev)
    cost=dict(capture=0,score=0,gradient=0,decode=0)
    def capture(x,prompt_only=False):
        batch=[]
        def get(_,arg):batch.append(arg[0][0,:n].detach().clone())
        for lab in ([[]] if prompt_only else labels.values()):
            tail=torch.tensor(lab,device=dev,dtype=torch.long).unsqueeze(0)
            with torch.no_grad(),hooks((layer,get)):
                m(input_ids=torch.cat((x,tail),dim=1),use_cache=False,logits_to_keep=len(lab)+1)
            cost["capture"]+=1
        return torch.stack(batch)
    def phase(msg):
        if args.trace_phases: print(r["id"],msg,flush=True)
    phase("native candidate activation capture")
    ha,hb=capture(A),capture(B)
    phase("native candidate activation capture complete")
    delta=hb.float()-ha.float()
    cached={}
    suffix_diffs=[]
    # Durable exact candidate-level continuation, not a new scoring method.
    # Each hit repeats native suffix parity and uses the exact residual-state bytes.
    db=sqlite3.connect(str(args.out.with_suffix(".candidate_cache.sqlite")), timeout=30)
    db.execute("PRAGMA synchronous=FULL")
    db.execute("CREATE TABLE IF NOT EXISTS candidates (key TEXT PRIMARY KEY, value REAL NOT NULL, gradient BLOB)")
    db.commit()
    cache_hits=0
    def cache_key(x,y,h,grad,source):
        digest=hashlib.sha256()
        digest.update(json.dumps([args.cache_signature,r["id"],"A" if x is A else "B",y.tolist(),bool(grad),None if source is None else ("A" if source is A else "B")],sort_keys=True).encode())
        if h is not None:
            arr=h.detach().cpu().contiguous().numpy()
            digest.update(str(arr.shape).encode()); digest.update(str(arr.dtype).encode()); digest.update(arr.tobytes())
        return digest.hexdigest()
    def pull(key,leaf,grad):
        nonlocal cache_hits
        row=db.execute("SELECT value,gradient FROM candidates WHERE key=?",(key,)).fetchone()
        if row is None:return None
        cache_hits+=1
        if grad:
            assert leaf is not None and row[1] is not None
            q=np.frombuffer(zlib.decompress(row[1]),dtype=np.float32).copy().reshape(tuple(leaf.shape))
            return float(row[0]),torch.from_numpy(q).to(dev)
        assert row[1] is None
        return float(row[0]),None
    def push(key,p,g):
        blob=None if g is None else zlib.compress(g.detach().cpu().contiguous().numpy().tobytes(),1)
        db.execute("INSERT INTO candidates VALUES (?,?,?)",(key,p,blob))
        db.commit()
        return p,g
    def fast_cohere(h,keep):
        from transformers.masking_utils import create_causal_mask,create_sliding_window_causal_mask
        x=h.unsqueeze(0)
        cfg=m.model.config
        pos=torch.arange(x.shape[1],device=dev)
        pids=pos.unsqueeze(0)
        kwargs=dict(config=cfg,input_embeds=x,attention_mask=None,cache_position=pos,past_key_values=None,position_ids=pids)
        masks={"full_attention":create_causal_mask(**kwargs),"sliding_attention":create_sliding_window_causal_mask(**kwargs)}
        rotary=m.model.rotary_emb(x,pids)
        ll=get_layers(m);start=next(i for i,k in enumerate(ll) if k is layer)
        for bl in ll[start:]:
            def step(z, block=bl):
                o=block(z,attention_mask=masks[block.attention_type],position_embeddings=rotary,cache_position=pos,past_key_values=None,use_cache=False)
                return o[0] if isinstance(o,tuple) else o
            # Frozen weights; recompute one block during backward rather than
            # retain every block's activations. No numerical tolerance change.
            x=checkpoint(step,x,use_reentrant=False,preserve_rng_state=False) if torch.is_grad_enabled() and x.requires_grad else step(x)
        return (m.lm_head(m.model.norm(x)[:,-keep:])*m.logit_scale)[0].float()
    def cached_tail(x,y,k):
        name=(x is A,tuple(y.tolist()))
        if name not in cached:
            zsrc=torch.cat((x,y.unsqueeze(0)),dim=1)
            memo=[]
            def cap(_,ar):memo.append(ar[0][0].detach().clone())
            with torch.no_grad(),hooks((layer,cap)):
                observed=m(input_ids=zsrc,use_cache=False,logits_to_keep=k).logits[0,-k:].float()
            cost["capture"]+=1
            with torch.no_grad():
                predicted=fast_cohere(memo[0],k)
            p0=predicted.log_softmax(-1);p1=observed.log_softmax(-1)
            term=lambda p:p[:-1].gather(1,y[:,None]).sum()+torch.logsumexp(p[-1,list(end_ids)],dim=-1)
            err=float((term(p0)-term(p1)).abs())
            suffix_diffs.append(err)
            phase(f"native suffix parity candidate {len(suffix_diffs)} error={err:.8g}")
            if err>args.control_tol:
                raise RuntimeError("native fast suffix parity failed at exact candidate sequence: "+str(err))
            cached[name]=memo[0]
        return cached[name]
    def logits(x,y,h,grad=False,source=None):
        y=torch.tensor(y,device=dev)
        yz=torch.cat((x,y.unsqueeze(0)),dim=1)
        k=len(y)+1
        if args.suffix_cohere:
            base=cached_tail(x if source is None else source,y,k)
            leaf=h.detach().float().requires_grad_(grad) if h is not None else None
            cost["gradient" if grad else "score"]+=1
            key=cache_key(x,y,h,grad,source)
            hit=pull(key,leaf,grad)
            if hit is not None:return hit
            with torch.set_grad_enabled(grad):
                state=base if leaf is None else torch.cat((leaf.to(base.dtype),base[leaf.shape[0]:]),dim=0)
                ls=fast_cohere(state,k).log_softmax(-1)
                p=ls[:-1].gather(1,y[:,None]).sum()+torch.logsumexp(ls[-1,list(end_ids)],dim=-1)
                result=(float(p.detach()),torch.autograd.grad(p,leaf)[0].detach()) if grad else (float(p),None)
            return push(key,*result)
        if source is not None:
            assert h is None and not grad
            memo=[]
            zsrc=torch.cat((source,y.unsqueeze(0)),dim=1)
            def cap(_,ar):memo.append(ar[0][0].detach().clone())
            with torch.no_grad(),hooks((layer,cap)):
                m(input_ids=zsrc,use_cache=False,logits_to_keep=1)
            cost["capture"]+=1;h=memo[0]
        leaf=h.detach().float().requires_grad_(grad) if h is not None else None
        def patch(_,arg):
            z=arg[0]
            return (torch.cat((leaf.to(z.dtype).unsqueeze(0),z[:,leaf.shape[0]:]),dim=1),*arg[1:])
        cost["gradient" if grad else "score"]+=1
        with torch.set_grad_enabled(grad),hooks(*([(layer,patch)] if leaf is not None else [])):
            out=m(input_ids=yz,use_cache=False,logits_to_keep=k).logits[0,-k:].float()
            ls=out.log_softmax(-1)
            p=ls[:-1].gather(1,y[:,None]).sum()+torch.logsumexp(ls[-1,list(end_ids)],dim=-1)
            return (float(p.detach()),torch.autograd.grad(p,leaf)[0].detach()) if grad else (float(p),None)
    def score(x,h,ref,grad=False,source=None):
        rs={v:logits(x,c,None if h is None else h[j],grad,source=source) for j,(v,c) in enumerate(labels.items())}
        rivals=[v for v in labels if v!=ref]
        lz=logmass([rs[v][0] for v in rivals])
        tan=torch.stack([rs[v][1]*(1 if v==ref else -math.exp(rs[v][0]-lz)) for v in labels]) if grad else None
        return rs[ref][0]-lz,tan,{v:rs[v][0] for v in labels}
    # Cue-only arm gold never changes. Cross-world source-switch assay can use distinct
    # recipients' gold; separate objectives align authorized-role transfer.
    ya,yb=r["golda"],r["goldb"]
    oa,_,lp_a=score(A,None,ya);ob,_,lp_b=score(B,None,yb)
    aa,_,_=score(A,ha,ya);bb,_,_=score(B,hb,yb)
    ab,_,_=score(A,hb,ya);ba,_,_=score(B,ha,yb)
    tf_ab=score(A,None,ya,source=B)[0];tf_ba=score(B,None,yb,source=A)[0]
    tgt_ab=lp_b[ya]-logmass([v for k,v in lp_b.items() if k!=ya])
    tgt_ba=lp_a[yb]-logmass([v for k,v in lp_a.items() if k!=yb])
    full_err=max(abs(tf_ab-tgt_ab),abs(tf_ba-tgt_ba),abs(aa-oa),abs(bb-ob))
    public.update(endpoint=[oa,ob],full_targets=[ab,ba],full_score_error=full_err,fast_suffix_native_candidate_parity_max=max(suffix_diffs,default=None),teacher_forced_full_targets=[tgt_ab,tgt_ba],teacher_forced_full_replay=[tf_ab,tf_ba],eos_token_ids=end_ids,endpoint_candidate_logp=[lp_a,lp_b])
    if full_err>args.control_tol:return dict(public,status="full_identity_failed",cost=cost)
    phase(f"endpoint/full replay checks complete error={full_err:.8g}; starting checkpointed local gradients")
    ga=score(A,ha,ya,True)[1];gb=score(B,hb,yb,True)[1]
    phase("local gradients complete")
    epochs={}
    for q in sorted(set((args.nodes,args.check_nodes))):
        if q<=0:continue
        accum=[torch.zeros(n,device=dev),torch.zeros(n,device=dev)]
        for j in range(q):
            phase(f"midpoint integration {j+1}/{q}")
            h=ha.float()+((j+.5)/q)*delta
            g=score(A,h,ya,True)[1]
            accum[0]+=(g*delta).sum(dim=(0,2))/q
            accum[1]-=(score(B,h,yb,True)[1]*delta).sum(dim=(0,2))/q
        c0=accum[0].tolist();c1=accum[1].tolist()
        epochs[str(q)]=dict(a=c0,b=c1,defects=[sum(c0)-(ab-aa),sum(c1)-(ba-bb)])
    patch_credit=epochs[str(args.nodes)]
    dn=torch.linalg.vector_norm(delta,dim=(0,2))
    elig=(dn>1e-7).nonzero().flatten().tolist()
    if args.assay=="cross-world":
        import itertools
        def safe_cutoff(nested):
            observed=[ids(txt(x)) for x in nested.values()]
            return sum(1 for _ in itertools.takewhile(lambda zz:len(set(zz))==1,zip(*observed)))
        boundary=min(safe_cutoff(r["variants"][k]) for k in ("K","M"))
        # The target selector may not manipulate positions in the answer prefix
        # or any question-specific token. Exclude prompted numeric values themselves.
        lex=set()
        text_raw=xa
        for val in r["model_values"]:
            for hit in re.finditer(r"\b"+re.escape(val)+r"\b",text_raw):
                z=t(text_raw[:hit.start()],add_special_tokens=False).input_ids
                zz=t(text_raw[:hit.end()],add_special_tokens=False).input_ids
                lex.update(range(max(0,len(z)-1),len(zz)+1))
        elig=[i for i in elig if i<boundary and i not in lex]
        public["shared_context_boundary"]=boundary
        public["numeric_neighbor_exclusions"]=sorted(lex)
    if len(elig)<args.shortlist:return dict(public,status="shortlist_too_small",size=len(elig))
    def rank(x,k=None):return sorted(elig,key=lambda j:(-abs(float(x[j])),j))[:(args.shortlist if k is None else k)]
    embedding_rank=None
    if args.embedding_nodes:
        if args.assay!="cue" or ya!=yb or args.suffix_cohere:
            raise ValueError("Original embedding-path comparison is only defined for native same-gold cue rows here")
        pts=args.embedding_nodes
        ea=m.get_input_embeddings()(A)[0].detach().float()
        eb=m.get_input_embeddings()(B)[0].detach().float()
        def ep(alpha,grad):
            values={};states=[];grads=[]
            for val,lab in labels.items():
                y=torch.tensor(lab,device=dev,dtype=torch.long)
                e=((1-alpha)*ea+alpha*eb).to(m.get_input_embeddings().weight.dtype)
                fused=torch.cat((e,m.get_input_embeddings()(y).detach()),dim=0)[None]
                leaf=[]
                def tag(_,ar):
                    x=ar[0].detach().requires_grad_(grad);leaf.append(x)
                    return (x,*ar[1:])
                with torch.set_grad_enabled(grad),hooks((layer,tag)):
                    ls=m(inputs_embeds=fused,use_cache=False,logits_to_keep=len(lab)+1).logits[0].float().log_softmax(-1)
                    lp=ls[:-1].gather(1,y[:,None]).sum()+torch.logsumexp(ls[-1,list(end_ids)],dim=0)
                    values[val]=float(lp.detach())
                    states.append(leaf[0].detach()[0].float())
                    if grad:grads.append(torch.autograd.grad(lp,leaf[0])[0][0].detach().float())
                cost["gradient" if grad else "score"]+=1
            rvs=[x for x in labels if x!=ya]
            rsum=logmass([values[x] for x in rvs])
            if grad:grads=[g*(1 if key==ya else -math.exp(values[key]-rsum)) for key,g in zip(labels,grads)]
            return values[ya]-rsum,states,grads
        emb_a,prev,_=ep(0,False)
        C=torch.zeros(n,device=dev)
        outside=0.
        for j in range(pts):
            emb_b,right,_=ep((j+1)/pts,False)
            _,_,g=ep((j+.5)/pts,True)
            for x,y,z in zip(prev,right,g):
                v=(z*(y-x)).sum(-1)
                C+=v[:n];outside+=float(v[n:].sum())
            prev=right
        embedding_rank=rank(C)
        public["embedding_path"]=dict(nodes=pts,method="adjacent_secants",
          full_cut_defect=float(C.sum())+outside-(emb_b-emb_a),continuation_credit=outside,
          exact_endpoint_parity=max(abs(emb_a-oa),abs(emb_b-ob)))
    rankmap={"signed_patchspace":rank(np.abs(patch_credit["a"])+np.abs(patch_credit["b"])),
             "local_gradient":rank((ga*delta).sum(dim=(0,2)).abs()+(gb*delta).sum(dim=(0,2)).abs()),
             "activation_norm":rank(dn),
             "random":np.random.default_rng(args.seed).choice(elig,size=args.shortlist,replace=False).tolist()}
    if embedding_rank is not None:rankmap["signed_embedding_path"]=embedding_rank
    local_raw=(ga*delta).sum(dim=(0,2)).abs()+(gb*delta).sum(dim=(0,2)).abs()
    if args.compute_challenge:
        # Lower-bound compute challenge: count one backward no cheaper than one
        # score forward. Spend the saved (nodes-1) direction-specific gradients
        # on at most that many additional exact reciprocal candidate evaluations.
        wider=args.shortlist+(args.nodes-1)//args.k
        rankmap["local_gradient_compute_challenge"]=rank(local_raw,wider)
    if args.check_nodes:
        z=epochs[str(args.check_nodes)]
        public["signed_shortlist_agreement"]=len(set(rankmap["signed_patchspace"]) & set(rank(np.abs(z["a"])+np.abs(z["b"]))))
    def modified(x,y,S):
        t=x.clone();t[:,S]=y[:,S];return t
    cache={}
    def evalpatch(u):
        k=tuple(sorted(u))
        if k not in cache:
            f=score(A,modified(ha,hb,list(k)),ya)[0];rev=score(B,modified(hb,ha,list(k)),yb)[0]
            cache[k]=dict(forward=f,reverse=rev,error=(abs(f-ab)+abs(rev-ba))/2)
        return cache[k]
    winners={}
    for name,ranked in rankmap.items():
        S=[]; calls=set()
        for _ in range(args.k):
            options=[]
            for k in ranked:
                if k in S:continue
                c=tuple(sorted(S+[k]));calls.add(c)
                options.append((evalpatch(c)["error"],k))
            S.append(min(options)[1])
        winners[name]=dict(shortlist=ranked,mask=S,unique_reciprocal_evaluations=len(calls),**evalpatch(S))
    assert len({x["unique_reciprocal_evaluations"] for k,x in winners.items() if k!="local_gradient_compute_challenge"})==1
    public["attribution_candidate_forward_backward_calls"]={"signed_patchspace":2*args.nodes*len(labels),"local_gradient":2*len(labels),"local_gradient_compute_challenge":2*len(labels),"activation_norm":0,"random":0}
    phase("reciprocal sparse score comparisons complete")
    if args.decode:
        # Explicit greedy grammar for one to two digits plus EOS. Use exact stable tokenized
        # continuations, not a restriction to scenario-provided candidate numbers.
        import itertools
        def trie(prefix,x):
            out={}
            for k in (1,2):
                for sym in itertools.product("0123456789",repeat=k):
                    u=ids(prefix+"".join(sym))
                    if u[:len(x)]!=x or len(u)<=len(x):return None
                    seq=u[len(x):]
                    for j,v in enumerate(seq):out.setdefault(tuple(seq[:j]),set()).add(v)
                    out.setdefault(tuple(seq),set()).update(end_ids)
            return out
        ts=[trie(xa,a),trie(xb,b)]
        if all(z is not None for z in ts):
            def decode(x,h,tries):
                def hp(_,ar):
                    z=ar[0]
                    if z.shape[1]!=n:return None
                    return (h.to(z.dtype).unsqueeze(0),*ar[1:])
                def valid(_,xx):
                    return sorted(tries.get(tuple(xx[n:].tolist()),set(end_ids)))
                with torch.no_grad(),hooks(*([(layer,hp)] if h is not None else [])):
                    ys=m.generate(x,attention_mask=torch.ones_like(x),do_sample=False,max_new_tokens=6,pad_token_id=end_id,eos_token_id=list(end_ids),prefix_allowed_tokens_fn=valid)
                cost["decode"]+=1
                z=ys[0,n:].tolist()
                return t.decode(z[:-1],skip_special_tokens=True) if z and z[-1] in end_ids else "INVALID"
            pa,pb=capture(A,True),capture(B,True)
            orig=[decode(A,None,ts[0]),decode(B,None,ts[1])]
            self=[decode(A,pa[0],ts[0]),decode(B,pb[0],ts[1])]
            full=[decode(A,pb[0],ts[0]),decode(B,pa[0],ts[1])]
            gate=orig==self and "INVALID" not in orig
            public["generation"]=dict(endpoint=orig,self=self,full_prompt=full,full_prompt_matches_donor=(full==orig[::-1]),identity_controls_pass=gate)
            if gate:
                for v in winners.values():
                    S=v["mask"]
                    v["complete_outputs"]=[decode(A,modified(pa,pb,S)[0],ts[0]),decode(B,modified(pb,pa,S)[0],ts[1])]
    db.close()
    return dict(public,status="measured",positions_eligible=len(elig),durable_candidate_cache_hits=cache_hits,
        integration={q:{"defects":x["defects"]} for q,x in epochs.items()}, finalists=winners,cost=cost)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("model",type=Path);p.add_argument("out",type=Path)
    p.add_argument("--deck",type=Path,default=Path("kisw_fresh_digit_deck.json"))
    p.add_argument("--assay",choices=("cue","cross-world"),default="cue")
    p.add_argument("--device",choices=("cuda","cpu"),default="cuda")
    p.add_argument("--fp32",action="store_true");p.add_argument("--threads",type=int,default=2)
    p.add_argument("--nodes",type=int,default=8);p.add_argument("--check-nodes",type=int,default=0)
    p.add_argument("--shortlist",type=int,default=4);p.add_argument("--k",type=int,default=3)
    p.add_argument("--seed",type=int,default=713);p.add_argument("--control-tol",type=float,default=0.02)
    p.add_argument("--only",nargs="*");p.add_argument("--decode",action="store_true");p.add_argument("--compute-challenge",action="store_true");p.add_argument("--suffix-cohere",action="store_true");p.add_argument("--embedding-nodes",type=int,default=0)
    p.add_argument("--trace-phases",action="store_true")
    a=p.parse_args()
    # Pin model bytes, numerical environment, original and continuation runner.
    def filehash(p):
        h=hashlib.sha256()
        with p.open("rb") as f:
            for block in iter(lambda:f.read(8*1024*1024),b""):h.update(block)
        return h.hexdigest()
    files={x.name:filehash(x) for x in sorted(a.model.iterdir()) if x.is_file()}
    sig=dict(model_files=files,deck_sha=filehash(a.deck),runner_sha=filehash(Path(__file__)),
             original_runner_sha=filehash(Path("native_complete_patch_aya_v2_restart.py")),torch=torch.__version__,
             config={k:str(v) for k,v in vars(a).items() if k!="out"})
    a.cache_signature=hashlib.sha256(json.dumps(sig,sort_keys=True).encode()).hexdigest()
    a.cache_model_files=files
    assert a.shortlist>=a.k>=1 and a.nodes>0
    deck=a.deck.read_bytes()
    arr=freeze(json.loads(deck),a.assay)
    if a.only:
        aoi=set(a.only); arr=[r for r in arr if r["id"] in aoi];assert len(arr)==len(aoi)
    torch.set_num_threads(a.threads);torch.set_num_interop_threads(1)
    t=AutoTokenizer.from_pretrained(a.model,local_files_only=True,trust_remote_code=False)
    m=AutoModelForCausalLM.from_pretrained(a.model,local_files_only=True,trust_remote_code=False,dtype=torch.float32 if a.fp32 else torch.float16,attn_implementation="eager").to(a.device).eval().requires_grad_(False)
    L=get_layers(m);mid=len(L)//2
    if a.suffix_cohere and m.config.model_type!="cohere2":raise ValueError("Cohere2-only suffix adapter")
    a.out.parent.mkdir(parents=True,exist_ok=True)
    meta={**vars(a),"deck_sha256":hashlib.sha256(deck).hexdigest(),"cut":mid,"torch":torch.__version__,"runner_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    existing=set()
    if a.out.exists():
        old=json.loads(a.out.with_suffix(".meta.json").read_text())
        if json.loads(json.dumps(meta,default=str))!=old:raise ValueError("Run configuration drift, use a new output file")
        existing={x["id"] for x in map(json.loads,a.out.read_text().splitlines())}
    else:a.out.with_suffix(".meta.json").write_text(json.dumps(meta,default=str,indent=2))
    with a.out.open("a",encoding="utf8",buffering=1) as f:
        for r in arr:
            if r["id"] in existing:continue
            ti=time.monotonic()
            row=run(m,t,L[mid],r,a)
            row["seconds"]=time.monotonic()-ti
            f.write(json.dumps(row)+"\n");print(row["id"],row["status"],row.get("endpoint"),row["seconds"],flush=True)
if __name__=="__main__":main()
