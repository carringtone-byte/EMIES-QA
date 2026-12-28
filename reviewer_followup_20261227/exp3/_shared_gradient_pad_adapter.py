from pathlib import Path
root=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227')
s=(root/'exp4/shared_prefix_gradient.py').read_text(encoding='utf8')
# Keep independent original verification/provenance; only first shared evaluator uses query pad.
s=s.replace("def shared_prefix_evaluate(r,e,cut,states,h,grad=False,mask=None,base_atol=1e-5):","def shared_prefix_evaluate(r,e,cut,states,h,grad=False,mask=None,base_atol=1e-5,query_pad=16):")
s=s.replace("    if r.m.config.model_type not in ('qwen3','cohere2'):","    if query_pad>1 and (r.m.config.model_type!='qwen3' or any(getattr(l,'attention_type',None)!='full_attention' for l in r.layers[cut:])):\n        raise NotImplementedError('Future residual query padding is restricted to Qwen3 full attention')\n    if r.m.config.model_type not in ('qwen3','cohere2'):",1)
s=s.replace("prefix_logit=project(prompt_hidden[:,-1:,:])","prefix_logit=project(prompt_hidden[:,-min(n,query_pad):,:])[:,-1:,:]")
old="""            out=forward_layers(tail,n,branch)
            logits=torch.cat((prefix_logit.expand(tail.shape[0],-1,-1),project(out)),dim=1)
            ps=r.complete_lp(logits,g['tail'])"""
new="""            real_l=tail.shape[1]
            if real_l<query_pad:
                # Future residual dummies at the same native cut. Causal mask
                # prevents any effect on actual answer-token queries. No dummy
                # score or continuation is retained; discard branch after use.
                dummy=torch.zeros((tail.shape[0],query_pad-real_l,tail.shape[2]),device=tail.device,dtype=tail.dtype)
                tail=torch.cat((tail,dummy),dim=1)
            out=forward_layers(tail,n,branch)
            logits=torch.cat((prefix_logit.expand(tail.shape[0],-1,-1),project(out)[:,:real_l]),dim=1)
            ps=r.complete_lp(logits,g['tail'])"""
assert old in s;s=s.replace(old,new)
s=s.replace("def verify_shared(r,e,cut,states,h,score_tol=.002,grad_atol=1e-5,grad_rtol=.01):","def verify_shared(r,e,cut,states,h,score_tol=.002,grad_atol=1e-5,grad_rtol=.01,query_pad=16):")
s=s.replace("shared=shared_prefix_evaluate(r,e,cut,states,h,grad=True)","shared=shared_prefix_evaluate(r,e,cut,states,h,grad=True,query_pad=query_pad)")
s=s.replace("'shared_compute':shared['compute'],'shared_seconds':shared['seconds']","'shared_compute':shared['compute'],'shared_seconds':shared['seconds'],'query_pad':query_pad")
s=s.replace("'margin_backward_calls':int(grad)","'margin_backward_calls':int(grad),'query_pad':query_pad")
(root/'exp3/shared_prefix_gradient_padded.py').write_text(s,encoding='utf8')

