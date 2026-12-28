from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\batch_hybrid_scores.py')
s=p.read_text(encoding='utf8')
s=s.replace('from collections import defaultdict','from collections import defaultdict\nfrom native_padded_increment import padded_increment')
s=s.replace('def score_hybrid_requests(r,reqs,batch=3,generation_seeds=(None,)):', 'def score_hybrid_requests(r,reqs,batch=3,generation_seeds=(None,),query_pad=1):')
old="""        x=torch.tensor(toks,device=r.dev,dtype=torch.long)[:,None]
        zz=r.m(input_ids=x,attention_mask=torch.ones((len(toks),n+depth),device=r.dev,dtype=torch.long),past_key_values=cache,use_cache=True,logits_to_keep=1)
        r.counts['hybrid_increment_batches']+=1;r.counts['hybrid_increment_rows']+=len(toks)
        return zz.logits[:,-1].float(),zz.past_key_values"""
new="""        z,ca=padded_increment(r,cache,toks,n+depth,query_pad)
        r.counts['hybrid_increment_batches']+=1;r.counts['hybrid_increment_rows']+=len(toks)
        return z,ca"""
assert old in s;s=s.replace(old,new)
p.write_text(s,encoding='utf8')

