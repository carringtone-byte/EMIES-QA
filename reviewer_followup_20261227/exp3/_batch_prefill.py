from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\native_runner.py')
s=p.read_text()
needle='    @torch.no_grad()\n    def score_from_prefix(self,e,first,base,decode_seeds=()):'
new='''    @torch.no_grad()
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
'''
assert needle in s
s=s.replace(needle,new+needle)
p.write_text(s,encoding='utf8')
