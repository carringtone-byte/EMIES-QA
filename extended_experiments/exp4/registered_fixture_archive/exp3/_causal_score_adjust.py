from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\native_runner.py')
s=p.read_text(encoding='utf-8')
needle='    def rank(self,e1,e2,cut,states1,states2,h1,h2,nodes=8,eligible=None,k=3):'
assert needle in s
s=s.replace(needle,'''    @torch.no_grad()
    def causal_score(self,e,cut=None,h=None,mask=None,decode_seeds=()):
        """Exact autoregressive full-candidate logP using one prefill per intervention.
        Cache branch per candidate, score probability of its entire termination.
        Also generate complete constrained outputs from exactly that same native prefix cache.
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
        self.counts['causal_score_prefill']+=1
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
''' +needle)
p.write_text(s,encoding='utf-8')
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\run_exp3.py')
s=p.read_text(encoding='utf-8-sig')
needle="""      aa=r.evaluate(e1,cut,st1,h=hs2[cut],mask=mask);bb=r.evaluate(e2,cut,st2,h=hs1[cut],mask=mask)
      gen=None if args.no_scan_decode else [r.generate_many(e1,(None,),cut,hs2[cut],mask)[0],r.generate_many(e2,(None,),cut,hs1[cut],mask)[0]]"""
assert needle in s
s=s.replace(needle,"""      aa=r.causal_score(e1,cut,hs2[cut],mask,() if args.no_scan_decode else (None,));bb=r.causal_score(e2,cut,hs1[cut],mask,() if args.no_scan_decode else (None,))
      # First whole prompt at each cut must match teacher-forced exact score, no approximations.
      if region=='whole':
       v1=r.evaluate(e1,cut,st1,h=hs2[cut],mask=mask);v2=r.evaluate(e2,cut,st2,h=hs1[cut],mask=mask)
       causal_parity=max(abs(aa['lp'][x]-v1['lp'][x]) for x in aa['lp'])+max(abs(bb['lp'][x]-v2['lp'][x]) for x in bb['lp'])
       if causal_parity>args.tol*2:
        append(results,dict(kind='scan',id=a['id'],cut=cut,region=region,status='causal_candidate_parity_failed',error=causal_parity));continue
      gen=None if args.no_scan_decode else [aa['generated'][0],bb['generated'][0]]""")
s=s.replace("candidate_lp=[aa['lp'],bb['lp']],generated=gen,seconds=", "candidate_lp=[aa['lp'],bb['lp']],causal_candidate_parity_error=causal_parity if region=='whole' else None,generated=gen,seconds=")
p.write_text(s,encoding='utf-8')

