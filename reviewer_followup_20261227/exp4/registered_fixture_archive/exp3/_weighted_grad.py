from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\native_runner.py')
s=p.read_text()
s=s.replace("checkpoint_grad=False):\n        torch.set_num_threads", "checkpoint_grad=False,weighted_gradient=True):\n        torch.set_num_threads")
s=s.replace("self.checkpoint_grad=checkpoint_grad; self.serial=0","self.checkpoint_grad=checkpoint_grad; self.weighted_gradient=weighted_gradient; self.serial=0")
s=s.replace("""        n=e['n'];lp={}; gradmap={}
        for key,g in e['groups'].items():""","""        n=e['n'];lp={};gradmap={};weighted_sum=None;weights=None
        if grad and self.weighted_gradient and self.candidate_batch>1:
            # Chain rule exact: rival logsumexp derivative weights are softmax of
            # the rival logPs at this same state, detached for one batched VJP.
            before=self.evaluate(e,cut,states,h=h,mask=mask,grad=False)['lp']
            rivals=[v for v in e['values'] if v!=e['gold']]
            ww=torch.softmax(torch.tensor([before[v] for v in rivals],dtype=torch.float64),dim=0).tolist()
            weights={e['gold']:1.,**{v:-w for v,w in zip(rivals,ww)}}
            self.counts['gradient_weight_prepass']+=1
        for key,g in e['groups'].items():""")
s=s.replace("""                    for j,v in enumerate(g['vals']):
                        gg=torch.autograd.grad(ps[j],leaf,retain_graph=j<len(g['vals'])-1)[0]
                        gradmap[v]=gg.detach().cpu()""","""                    if weights is not None:
                        w=torch.tensor([weights[v] for v in g['vals']],device=ps.device,dtype=ps.dtype)
                        gg=torch.autograd.grad((ps*w).sum(),leaf)[0].detach().cpu()
                        weighted_sum=gg if weighted_sum is None else weighted_sum+gg
                        self.counts['backward_calls']+=1
                    else:
                        for j,v in enumerate(g['vals']):
                            gg=torch.autograd.grad(ps[j],leaf,retain_graph=j<len(g['vals'])-1)[0]
                            gradmap[v]=gg.detach().cpu()
                            self.counts['backward_calls']+=1""")
s=s.replace("""        if grad:
            rivals=[v for v in e['values'] if v!=e['gold']]
            weights=torch.softmax(torch.tensor([lp[v] for v in rivals]),dim=0)
            gg=gradmap[e['gold']]-sum(w*gradmap[v] for w,v in zip(weights,rivals))""","""        if grad:
            if weights is not None:
                if max(abs(before[v]-lp[v]) for v in lp)>1e-4:raise RuntimeError('weighted gradient no-grad prepass LP mismatch')
                gg=weighted_sum
            else:
                rivals=[v for v in e['values'] if v!=e['gold']]
                weights=torch.softmax(torch.tensor([lp[v] for v in rivals]),dim=0)
                gg=gradmap[e['gold']]-sum(w*gradmap[v] for w,v in zip(weights,rivals))""")
p.write_text(s,encoding='utf8')
