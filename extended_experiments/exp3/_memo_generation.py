from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\native_runner.py')
s=p.read_text()
old=s[s.index('    @torch.no_grad()\n    def generate_many('):s.index('    @torch.no_grad()\n    def causal_prefix(')]
needle='''    @torch.no_grad()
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
'''
s=s.replace(old,old+needle)
p.write_text(s,encoding='utf8')

