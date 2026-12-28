from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\native_runner.py')
s=p.read_text(encoding='utf-8')
needle='    def rank(self,e1,e2,cut,states1,states2,h1,h2,nodes=8,eligible=None,k=3):'
assert needle in s
s=s.replace(needle,'''    @torch.no_grad()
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
''' +needle)
p.write_text(s,encoding='utf-8')
