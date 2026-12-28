from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\native_runner.py')
s=p.read_text()
start=s.index('    @torch.no_grad()\n    def causal_score(')
end=s.index('    def rank(',start)
old=s[start:end]
# Separate method that scores from cached prefill. Preserve actual native math; explicit control in optional fast scan.
split=old.index('        def advance(cache,tok,depth):')
body=old[:split]
# insert explicit return before helper
body=body.replace('    def causal_score(self,e,cut=None,h=None,mask=None,decode_seeds=()):','    def causal_prefix(self,e,cut=None,h=None,mask=None):')
body=body[:body.index('        """')]+'        """Native prompt prefill, optionally patching selected residual inputs."""\n'+body[body.index('        import copy\n'):]
body+='        return first,base\n'
tail=old[split:]
new=body+'''    @torch.no_grad()
    def score_from_prefix(self,e,first,base,decode_seeds=()):
        """Exact autoregressive candidate logP and outputs from a frozen native prefix cache."""
        import copy
        n=e['n']
'''+tail+'''    @torch.no_grad()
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
'''
s=s[:start]+new+s[end:]
p.write_text(s,encoding='utf8')

