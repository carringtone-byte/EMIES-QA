"""Candidate-specific additive prompt delta, distinct from absolute-state swap. 
Native candidate tensor is the reference; add a common prompt-only state delta.
The zero-delta control is exact even when candidate sequence shape changes rounding.
Full-sequence donor and unpatched score controls remain independent.
"""
import torch
from types import MethodType
from native_runner import hooks
def evaluate_additive(self,e,cut,states,h=None,mask=None,grad=False,full_source=None):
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
            ref=self._delta_prompt_references[(e["prompt_sha"],cut)].to(device=self.dev,dtype=torch.float32)
            repl=(base[:,:n].float()+(leaf-ref).unsqueeze(0)).to(base.dtype)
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

def install(r):
    r._delta_prompt_references={}
    original=r.capture_prompt
    def capture(e,cut=None):
        x=original(e,cut)
        if isinstance(cut,int):r._delta_prompt_references[(e["prompt_sha"],cut)]=x.clone()
        else:
            for c,q in x.items():r._delta_prompt_references[(e["prompt_sha"],c)]=q.clone()
        return x
    r.capture_prompt=capture
    r.evaluate=MethodType(evaluate_additive,r)
    return r
