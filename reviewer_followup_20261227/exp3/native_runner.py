"""Native residual-state replay for Qwen3 and compatible HF causal LMs.
No model training: seeds only control generation/random position selection.
Candidate metric is log P(gold, EOS) minus logsumexp P(rival, EOS).
The teacher-forced full-state control swaps prompt AND candidate continuation.
All interventions of scientific interest swap ONLY prompt residual states.
"""
from pathlib import Path
from collections import defaultdict
import contextlib, inspect, hashlib, json, math, re, time
import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

SEEDS=(17,29,43,71,101)
EX={'en':'Example 1. Gauge A showed 21. Gauge B showed 57. What did gauge A show? Answer: 21.\nExample 2. The official weight is unknown. What is the official weight? Answer: 0.\nNow answer the following question:\n','sw':'Mfano 1. Kipima A kilionyesha 21. Kipima B kilionyesha 57. Kipima A kilionyesha nini? Jibu: 21.\nMfano 2. Uzito rasmi haujulikani. Uzito rasmi ni upi? Jibu: 0.\nSasa jibu swali lifuatalo:\n'}
def get_layers(m):
    for ob in (getattr(m,'model',None),m):
        for key in ('layers','h','blocks'):
            if ob is not None and hasattr(ob,key): return getattr(ob,key)
    raise ValueError('Unsupported model layer structure')

@contextlib.contextmanager
def hooks(*args):
    hh=[mod.register_forward_pre_hook(fn) for mod,fn in args]
    try: yield
    finally:
        for h in reversed(hh): h.remove()

class NativeRunner:
    def __init__(self,model_dir,device='cpu',dtype='float32',threads=4,candidate_batch=1,activation_dir=None,checkpoint_grad=False,weighted_gradient=True):
        torch.set_num_threads(threads)
        self.t=AutoTokenizer.from_pretrained(model_dir,local_files_only=True,trust_remote_code=False)
        self.m=AutoModelForCausalLM.from_pretrained(model_dir,local_files_only=True,trust_remote_code=False,dtype=getattr(torch,dtype),attn_implementation='eager',low_cpu_mem_usage=True).to(device).eval().requires_grad_(False)
        self.layers=get_layers(self.m);self.dev=self.m.get_input_embeddings().weight.device
        ends=self.m.generation_config.eos_token_id
        self.ends=sorted(set(ends if isinstance(ends,(list,tuple)) else [ends or self.t.eos_token_id]))
        assert None not in self.ends
        self.counts=defaultdict(int);self.fast=self.m.config.model_type in ('qwen3','cohere2')
        self.model_dir=str(model_dir); self.dtype=dtype; self.candidate_batch=candidate_batch; self.activation_dir=Path(activation_dir) if activation_dir else None; self.checkpoint_grad=checkpoint_grad; self.weighted_gradient=weighted_gradient; self.serial=0
    def render(self,body,lang):
        body=EX[lang]+body
        if self.m.config.model_type=='qwen3':
            q='<|im_start|>user\n'+body+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'
        elif self.t.chat_template:
            q=self.t.apply_chat_template([{'role':'user','content':body}],tokenize=False,add_generation_prompt=True,enable_thinking=False)
            if q.endswith('<think>\n'):q+='\n</think>\n\n'
        else: q=body+'\n'
        return q+('Jibu: ' if lang=='sw' else 'Answer: ')
    def encode(self,text):return tuple(self.t(text,add_special_tokens=False).input_ids)
    def prepare(self,body,lang,values,gold,regions=None):
        p=self.render(body,lang);x=self.encode(p);n=len(x)
        values=list(dict.fromkeys(map(str,values)));gold=str(gold)
        assert gold in values and len(values)>1
        labels={v:self.encode(p+v)[n:] for v in values}
        if any(not q or self.encode(p+v)[:n]!=x for v,q in labels.items()):raise ValueError('unstable candidate boundary')
        if len(set(labels.values()))!=len(values):raise ValueError('candidate aliases')
        groups={}
        for v,y in labels.items(): groups.setdefault(len(y),[]).append(v)
        groups={(l,i):dict(length=l,vals=vv,tail=torch.tensor([labels[v] for v in vv],device=self.dev,dtype=torch.long),input=torch.tensor([x+labels[v] for v in vv],device=self.dev,dtype=torch.long)) for l,vs in groups.items() for i in range(0,len(vs),self.candidate_batch) for vv in [vs[i:i+self.candidate_batch]]}
        # Candidate grammar permits 1 or 2 ASCII digits, matching archived llama.cpp grammar.
        trie={}
        for v in [str(i) for i in range(10)]+[f'{i:02d}' for i in range(100)]:
            q=self.encode(p+v)
            if q[:n]!=x or len(q)==n:raise ValueError('unstable numeric grammar boundary')
            y=q[n:]
            for j,k in enumerate(y):trie.setdefault(y[:j],set()).add(k)
            trie.setdefault(y,set()).update(self.ends)
        rg={}
        if regions:
            z=self.t(p,add_special_tokens=False,return_offsets_mapping=True)
            pos=p.index(body,p.index(EX[lang])+len(EX[lang]))
            for name,(a,b) in regions.items():
                start,stop=pos+a,pos+b
                rg[name]=[i for i,(u,v) in enumerate(z.offset_mapping) if u<stop and v>start and v>u]
        rg['final']=[n-1];rg['whole']=list(range(n));rg['empty']=[]
        return dict(body=body,lang=lang,prompt=p,prompt_sha=hashlib.sha256(p.encode()).hexdigest(),ids=x,n=n,
          x=torch.tensor([x],device=self.dev),labels=labels,groups=groups,trie=trie,values=values,gold=gold,regions=rg)
    @torch.no_grad()
    def capture_prompt(self,e,cut=None):
        chosen=list(range(len(self.layers))) if cut is None else [cut] if isinstance(cut,int) else sorted(set(cut))
        ds={}
        def f(j):
            def mark(_,arg):ds[j]=arg[0][0].detach().cpu().clone()
            return mark
        with hooks(*[(self.layers[j],f(j)) for j in chosen]):
            self.m(input_ids=e['x'],use_cache=False,logits_to_keep=1)
        self.counts['capture_prompt']+=1
        return ds[cut] if isinstance(cut,int) else ds
    def complete_lp(self,logits,tail):
        p=logits.float().log_softmax(-1)
        return p[:,:-1].gather(2,tail[:,:,None]).squeeze(-1).sum(-1)+torch.logsumexp(p[:,-1,self.ends],-1)
    @torch.no_grad()
    def capture_candidates(self,e,cut=None):
        chosen=list(range(len(self.layers))) if cut is None else [cut] if isinstance(cut,int) else sorted(set(cut))
        states={j:{} for j in chosen};lp={}; runfolder=None
        if self.activation_dir:
            self.serial+=1;runfolder=self.activation_dir/f'{self.serial}_{e["prompt_sha"][:12]}'
            runfolder.mkdir(parents=True,exist_ok=True)
        for key,g in e['groups'].items():
            l=g['length']
            def f(j):
                def mark(_,ar):
                    h=ar[0].detach().cpu()
                    if runfolder:
                        dest=runfolder/f'cut{j}_len{l}_batch{key[1]}.pt'; torch.save(h,dest); states[j][key]=dest
                    else: states[j][key]=h.clone()
                return mark
            with hooks(*[(self.layers[j],f(j)) for j in chosen]):
                zz=self.m(input_ids=g['input'],use_cache=False,logits_to_keep=l+1).logits
            v=self.complete_lp(zz,g['tail']).tolist();lp.update(zip(g['vals'],v))
            self.counts['capture_candidate']+=1
        return states,lp
    def load_state(self,v):
        return torch.load(v,weights_only=True,map_location=self.dev,mmap=True) if isinstance(v,Path) else v.to(self.dev)
    def score_dict(self,e,lp):
        gold=e['gold'];return float(lp[gold])-float(torch.logsumexp(torch.tensor([lp[v] for v in e['values'] if v!=gold],dtype=torch.float64),dim=0))
    def suffix(self,x,cut,l):
        from transformers.masking_utils import create_causal_mask,create_sliding_window_causal_mask
        cfg=self.m.model.config
        pos=torch.arange(x.shape[1],device=x.device);pids=pos.unsqueeze(0)
        kw=dict(config=cfg,attention_mask=None,cache_position=pos,past_key_values=None,position_ids=pids)
        # Transformers releases spell this argument differently.
        kw['inputs_embeds' if 'inputs_embeds' in inspect.signature(create_causal_mask).parameters else 'input_embeds']=x
        mask={'full_attention':create_causal_mask(**kw)}
        if any(getattr(z,'attention_type',None)=='sliding_attention' for z in self.layers[cut:]):
            mask['sliding_attention']=create_sliding_window_causal_mask(**kw)
        rotary=self.m.model.rotary_emb(x,pids)
        for layer in self.layers[cut:]:
            def go(xx,layer=layer):return layer(xx,attention_mask=mask[layer.attention_type],position_embeddings=rotary,position_ids=pids,cache_position=pos,past_key_values=None,use_cache=False)
            if torch.is_grad_enabled() and self.checkpoint_grad:
                from torch.utils.checkpoint import checkpoint
                x=checkpoint(go,x,use_reentrant=False)
            else:x=go(x)
            if isinstance(x,tuple):x=x[0]
        return (self.m.lm_head(self.m.model.norm(x)[:,-l-1:])*getattr(self.m,'logit_scale',1.0)).float()
    def evaluate(self,e,cut,states,h=None,mask=None,grad=False,full_source=None):
        """Score e under fixed prompt-state intervention; h is LxD tensor (CPU or device).
        states: capture_candidates(e)[0]. full_source: aligned other sequence full states, control only.
        When grad, returns gradient of exact terminated margin w.r.t. one shared prompt state.
        """
        n=e['n'];lp={};gradmap={};weighted_sum=None;weights=None
        if grad and self.weighted_gradient and self.candidate_batch>1:
            # Chain rule exact: rival logsumexp derivative weights are softmax of
            # the rival logPs at this same state, detached for one batched VJP.
            before=self.evaluate(e,cut,states,h=h,mask=mask,grad=False)['lp']
            rivals=[v for v in e['values'] if v!=e['gold']]
            ww=torch.softmax(torch.tensor([before[v] for v in rivals],dtype=torch.float64),dim=0).tolist()
            weights={e['gold']:1.,**{v:-w for v,w in zip(rivals,ww)}}
            self.counts['gradient_weight_prepass']+=1
        for key,g in e['groups'].items():
            l=g['length']
            base=self.load_state(states[cut][key])
            leaf=None
            if h is not None:
                leaf=h.detach().to(device=self.dev,dtype=torch.float32).requires_grad_(grad)
                repl=leaf.to(base.dtype).unsqueeze(0).expand(base.shape[0],-1,-1)
                if mask is None:xx=torch.cat([repl,base[:,n:]],dim=1)
                else:
                    mm=torch.zeros(n,device=self.dev,dtype=torch.bool);mm[list(mask)]=True
                    xx=torch.cat([torch.where(mm[None,:,None],repl,base[:,:n]),base[:,n:]],dim=1)
            elif full_source is not None:xx=self.load_state(full_source[cut][key])
            else:xx=base
            def patch(_,ar): return (xx,*ar[1:])
            with torch.set_grad_enabled(grad):
                # Reconstruct suffix from exactly captured native residuals, checked against original logits.
                if self.fast:z=self.suffix(xx,cut,l)
                else:
                    with hooks((self.layers[cut],patch)):
                        z=self.m(input_ids=g['input'],use_cache=False,logits_to_keep=l+1).logits
                ps=self.complete_lp(z,g['tail'])
                lp.update(zip(g['vals'],ps.detach().tolist()))
                if grad:
                    assert leaf is not None
                    if weights is not None:
                        w=torch.tensor([weights[v] for v in g['vals']],device=ps.device,dtype=ps.dtype)
                        gg=torch.autograd.grad((ps*w).sum(),leaf)[0].detach().cpu()
                        weighted_sum=gg if weighted_sum is None else weighted_sum+gg
                        self.counts['backward_calls']+=1
                    else:
                        for j,v in enumerate(g['vals']):
                            gg=torch.autograd.grad(ps[j],leaf,retain_graph=j<len(g['vals'])-1)[0]
                            gradmap[v]=gg.detach().cpu()
                            self.counts['backward_calls']+=1
            self.counts['gradient_group' if grad else 'score_group']+=1
        margin=self.score_dict(e,lp)
        gg=None
        if grad:
            if weights is not None:
                if max(abs(before[v]-lp[v]) for v in lp)>1e-4:raise RuntimeError('weighted gradient no-grad prepass LP mismatch')
                gg=weighted_sum
            else:
                rivals=[v for v in e['values'] if v!=e['gold']]
                weights=torch.softmax(torch.tensor([lp[v] for v in rivals]),dim=0)
                gg=gradmap[e['gold']]-sum(w*gradmap[v] for w,v in zip(weights,rivals))
        return dict(score=margin,lp=lp,grad=gg)
    @torch.no_grad()
    def generate(self,e,cut=None,h=None,mask=None,seed=None,max_tokens=6):
        if seed is not None:torch.manual_seed(int(seed))
        n=e['n']
        def patch(_,ar):
            z=ar[0]
            if z.shape[1]!=n:return None
            y=z.clone()
            idx=list(range(n)) if mask is None else list(mask)
            y[:,idx]=h.to(device=z.device,dtype=z.dtype)[idx]
            return (y,*ar[1:])
        def allowed(_,x):
            suffix=tuple(x[n:].tolist())
            return sorted(e['trie'].get(suffix,self.ends))
        kv=dict(input_ids=e['x'],attention_mask=torch.ones_like(e['x']),do_sample=seed is not None,eos_token_id=self.ends,pad_token_id=self.t.eos_token_id,max_new_tokens=max_tokens,prefix_allowed_tokens_fn=allowed,use_cache=True)
        if seed is not None:kv.update(temperature=.35,top_p=1.,top_k=0)
        with hooks(*([(self.layers[cut],patch)] if cut is not None and h is not None else [])):
            zz=self.m.generate(**kv)[0,n:].tolist()
        self.counts['generate']+=1
        content=self.t.decode(zz[:-1] if zz and zz[-1] in self.ends else zz,skip_special_tokens=False)
        terminated=bool(zz and zz[-1] in self.ends)
        parsed=terminated and bool(re.fullmatch('[0-9]{1,2}',content.strip()))
        return dict(raw=content,ids=zz,terminated=terminated,parsed=parsed,correct=parsed and content.strip()==e['gold'],seed=seed)
    @torch.no_grad()
    def generate_many(self,e,seeds=(None,)+SEEDS,cut=None,h=None,mask=None,max_tokens=6):
        """Reuse a single native prompt prefill, copy KV before each independent draw.
        Native grammar-constrained samples with temperature .35; different RNG from llama.cpp.
        """
        import copy
        n=e['n']
        def patch(_,ar):
            z=ar[0]
            if z.shape[1]!=n:return None
            y=z.clone();idx=list(range(n)) if mask is None else list(mask)
            y[:,idx]=h.to(device=z.device,dtype=z.dtype)[idx]
            return (y,*ar[1:])
        with hooks(*([(self.layers[cut],patch)] if cut is not None and h is not None else [])):
            pre=self.m(input_ids=e['x'],attention_mask=torch.ones_like(e['x']),use_cache=True,logits_to_keep=1)
        assert pre.past_key_values is not None
        first=pre.logits[0,-1].float(); base=pre.past_key_values
        self.counts['generate_prefill']+=1;out=[]
        for seed in seeds:
            gen=torch.Generator(device=self.dev)
            if seed is not None:gen.manual_seed(int(seed))
            cache=copy.deepcopy(base);z=first;zz=[]
            for step in range(max_tokens):
                valid=sorted(e['trie'].get(tuple(zz),self.ends));v=torch.tensor(valid,dtype=torch.long,device=self.dev);scores=z[v]
                j=int(scores.argmax()) if seed is None else int(torch.multinomial(torch.softmax(scores/.35,0),1,generator=gen))
                token=valid[j];zz.append(token)
                if token in self.ends or step+1==max_tokens:break
                q=torch.tensor([[token]],device=self.dev); y=self.m(input_ids=q,attention_mask=torch.ones((1,n+len(zz)),device=self.dev,dtype=torch.long),past_key_values=cache,use_cache=True,logits_to_keep=1)
                cache=y.past_key_values;z=y.logits[0,-1].float();self.counts['generate_increment']+=1
            content=self.t.decode(zz[:-1] if zz and zz[-1] in self.ends else zz,skip_special_tokens=False)
            terminated=bool(zz and zz[-1] in self.ends);parsed=terminated and bool(re.fullmatch('[0-9]{1,2}',content.strip()))
            out.append(dict(raw=content,ids=zz,terminated=terminated,parsed=parsed,correct=parsed and content.strip()==e['gold'],seed=seed))
            self.counts['generate']+=1
            del cache
        return out
    @torch.no_grad()
    def generate_many_memo(self,e,seeds=(None,)+SEEDS,cut=None,h=None,mask=None,max_tokens=6,memo_cache=2):
        """Identical independent sampler to generate_many; cache deterministic logits
        by complete generated prefix, bounded LRU for actual KV states. Never reuse RNG.
        """
        return self.generate_from_prefix_memo(e,*self.causal_prefix(e,cut,h,mask),seeds=seeds,max_tokens=max_tokens,memo_cache=memo_cache)
    @torch.no_grad()
    def generate_from_prefix_memo(self,e,first,base,seeds=(None,)+SEEDS,max_tokens=6,memo_cache=2):
        import copy
        from collections import OrderedDict
        n=e['n'];out=[];logit_memo={():first};state_memo=OrderedDict()
        def compute(p):
            if not p:return base
            if p in state_memo:
                state_memo.move_to_end(p)
                return state_memo[p]
            prev=compute(p[:-1]);cache=copy.deepcopy(prev)
            q=torch.tensor([[p[-1]]],device=self.dev)
            y=self.m(input_ids=q,attention_mask=torch.ones((1,n+len(p)),device=self.dev,dtype=torch.long),past_key_values=cache,use_cache=True,logits_to_keep=1)
            z=y.logits[0,-1].float()
            if p in logit_memo:
                # Recomputed exact conditional logits should agree; keep original sampler logits.
                if not torch.equal(logit_memo[p],z):raise RuntimeError('prefix cache deterministic recomputation mismatch')
            else:logit_memo[p]=z
            self.counts['generate_increment']+=1
            if memo_cache>0 and any(x not in self.ends for x in e['trie'].get(p,set())):
                state_memo[p]=y.past_key_values
                while len(state_memo)>memo_cache:state_memo.popitem(last=False)
            return y.past_key_values
        for seed in seeds:
            gen=torch.Generator(device=self.dev)
            if seed is not None:gen.manual_seed(int(seed))
            zz=[]
            for _ in range(max_tokens):
                prefix=tuple(zz)
                if prefix not in logit_memo:compute(prefix)
                z=logit_memo[prefix]
                valid=sorted(e['trie'].get(prefix,self.ends));v=torch.tensor(valid,dtype=torch.long,device=self.dev);scores=z[v]
                j=int(scores.argmax()) if seed is None else int(torch.multinomial(torch.softmax(scores/.35,0),1,generator=gen))
                tok=valid[j];zz.append(tok)
                if tok in self.ends:break
            content=self.t.decode(zz[:-1] if zz and zz[-1] in self.ends else zz,skip_special_tokens=False)
            terminated=bool(zz and zz[-1] in self.ends);parsed=terminated and bool(re.fullmatch('[0-9]{1,2}',content.strip()))
            out.append(dict(raw=content,ids=zz,terminated=terminated,parsed=parsed,correct=parsed and content.strip()==e['gold'],seed=seed))
            self.counts['generate']+=1
        return out
    @torch.no_grad()
    def causal_prefix(self,e,cut=None,h=None,mask=None):
        """Native prompt prefill, optionally patching selected residual inputs."""
        import copy
        n=e['n']
        def patch(_,ar):
            z=ar[0]
            if z.shape[1]!=n:return None
            y=z.clone();idx=list(range(n)) if mask is None else list(mask)
            y[:,idx]=h.to(device=z.device,dtype=z.dtype)[idx]
            return (y,*ar[1:])
        with hooks(*([(self.layers[cut],patch)] if cut is not None and h is not None else [])):
            pre=self.m(input_ids=e['x'],attention_mask=torch.ones_like(e['x']),use_cache=True,logits_to_keep=1)
        assert pre.past_key_values is not None
        first=pre.logits[0,-1].float(); base=pre.past_key_values
        self.counts['causal_score_prefill']+=1
        return first,base
    @torch.no_grad()
    def causal_prefix_batch(self,es):
        """Native unpadded same-length minibatch prefill, split actual per-row K/V.
        Numerical differences due batched kernels must pass actual reference controls.
        Ordinary full-attention Qwen3 only.
        """
        import copy
        assert self.m.config.model_type=='qwen3' and all(z.attention_type=='full_attention' for z in self.layers)
        assert len(es)>0 and len({e['n'] for e in es})==1
        xx=torch.cat([e['x'] for e in es],dim=0)
        out=self.m(input_ids=xx,attention_mask=torch.ones_like(xx),use_cache=True,logits_to_keep=1)
        assert out.past_key_values is not None
        self.counts['causal_score_prefill_batch']+=1;results=[]
        for i in range(len(es)):
            ca=copy.copy(out.past_key_values);ls=[]
            for l in out.past_key_values.layers:
                z=copy.copy(l)
                z.keys=l.keys[i:i+1];z.values=l.values[i:i+1];ls.append(z)
            ca.layers=ls;results.append((out.logits[i,-1].float(),ca))
        return results
    @torch.no_grad()
    def score_from_prefix(self,e,first,base,decode_seeds=()):
        """Exact autoregressive candidate logP and outputs from a frozen native prefix cache."""
        import copy
        n=e['n']
        def advance(cache,tok,depth):
            q=torch.tensor([[tok]],device=self.dev)
            y=self.m(input_ids=q,attention_mask=torch.ones((1,n+depth),device=self.dev,dtype=torch.long),past_key_values=cache,use_cache=True,logits_to_keep=1)
            self.counts['causal_score_increment']+=1
            return y.logits[0,-1].float(),y.past_key_values
        lp={}
        for v,lab in e['labels'].items():
            cache=copy.deepcopy(base);z=first;score=0.
            for depth,tok in enumerate(lab,1):
                score+=float(z.log_softmax(-1)[tok])
                z,cache=advance(cache,tok,depth)
            score+=float(torch.logsumexp(z.log_softmax(-1)[self.ends],0));lp[v]=score
            del cache
        generation=[]
        for seed in decode_seeds:
            gen=torch.Generator(device=self.dev)
            if seed is not None:gen.manual_seed(int(seed))
            cache=copy.deepcopy(base);z=first;zz=[]
            for _ in range(6):
                valid=sorted(e['trie'].get(tuple(zz),self.ends));v=torch.tensor(valid,device=self.dev);scores=z[v]
                j=int(scores.argmax()) if seed is None else int(torch.multinomial(torch.softmax(scores/.35,0),1,generator=gen))
                tok=valid[j];zz.append(tok)
                if tok in self.ends:break
                z,cache=advance(cache,tok,len(zz))
            content=self.t.decode(zz[:-1] if zz and zz[-1] in self.ends else zz,skip_special_tokens=False)
            terminated=bool(zz and zz[-1] in self.ends);parsed=terminated and bool(re.fullmatch('[0-9]{1,2}',content.strip()))
            generation.append(dict(raw=content,ids=zz,terminated=terminated,parsed=parsed,correct=parsed and content.strip()==e['gold'],seed=seed))
            self.counts['generate']+=1
            del cache
        return dict(score=self.score_dict(e,lp),lp=lp,generated=generation)
    @torch.no_grad()
    def causal_score(self,e,cut=None,h=None,mask=None,decode_seeds=()):
        first,base=self.causal_prefix(e,cut,h,mask)
        return self.score_from_prefix(e,first,base,decode_seeds)
    def splice_full_prompt(self,recipient,donor,cut):
        """Full prompt-state swap at layer input implies native hybrid prefix cache.
        ONLY ordinary Qwen3 full-attention decoder. No future token is overwritten.
        """
        import copy
        assert self.m.config.model_type=='qwen3'
        assert all(z.attention_type=='full_attention' for z in self.layers)
        rf,rc=recipient;df,dc=donor
        assert type(rc)==type(dc) and len(rc.layers)==len(dc.layers)==len(self.layers)
        assert rc.get_seq_length()==dc.get_seq_length()
        cache=copy.copy(rc)
        cache.layers=list(rc.layers[:cut])+list(dc.layers[cut:])
        # first generated token sees donor final prompt state, all suffix states donor.
        return df,cache
    def rank(self,e1,e2,cut,states1,states2,h1,h2,nodes=8,eligible=None,k=3):
        # h1,h2 on CPU; ranking uses candidate margin objective, never full-swap target.
        delta=h2.float()-h1.float();n=e1['n']
        # Same nonzero-delta eligibility for every rank and every random baseline.
        # Sampling untouched earlier-prefix positions unfairly handicaps random.
        norm=torch.linalg.vector_norm(delta,dim=-1)
        proposed=list(range(n)) if eligible is None else sorted(set(eligible))
        eligible=[i for i in proposed if float(norm[i])>1e-7]
        if len(eligible)<k:raise ValueError('insufficient nonzero-delta eligible positions')
        eg1=self.evaluate(e1,cut,states1,h=h1,grad=True)
        eg2=self.evaluate(e2,cut,states2,h=h2,grad=True)
        lc1=(eg1['grad']*delta).sum(-1);lc2=(eg2['grad']*(-delta)).sum(-1)
        ig1=torch.zeros(n);ig2=torch.zeros(n);t0=time.monotonic()
        for i in range(nodes):
            z=h1.float()+((i+.5)/nodes)*delta
            ig1+=(self.evaluate(e1,cut,states1,h=z,grad=True)['grad']*delta).sum(-1)/nodes
            ig2+=(self.evaluate(e2,cut,states2,h=z,grad=True)['grad']*(-delta)).sum(-1)/nodes
        norm=torch.linalg.vector_norm(delta,dim=-1)
        def top(v):return sorted(eligible,key=lambda j:(-float(v[j]),j))[:k]
        masks={'signed':top(ig1.abs()+ig2.abs()),'local':top(lc1.abs()+lc2.abs()),'norm':top(norm)}
        masks.update({f'random_{seed}':np.random.default_rng(seed).choice(eligible,k,replace=False).tolist() for seed in SEEDS})
        return dict(masks=masks,signed=[ig1.tolist(),ig2.tolist()],local=[lc1.tolist(),lc2.tolist()],norm=norm.tolist(),nodes=nodes,
            integrated_sum=[float(ig1.sum()),float(ig2.sum())],eligible=eligible,seconds=time.monotonic()-t0)
