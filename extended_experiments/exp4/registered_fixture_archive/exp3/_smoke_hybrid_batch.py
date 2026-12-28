from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\engineering_smoke.py')
s=p.read_text(encoding='utf8')
s=s.replace(" r.candidate_batch=3",""" from batch_hybrid_scores import score_hybrid_requests
 reqs=[(str(c)+str(j),e,*r.splice_full_prompt(p,q,c)) for c in range(len(r.layers)) for j,(e,p,q) in enumerate(((a,pa,pb),(b,pb,pa)))]
 mb=score_hybrid_requests(r,reqs,batch=3,generation_seeds=(None,17,29,43,71,101))
 seq={k:r.score_from_prefix(e,z,c,(None,17,29,43,71,101)) for k,e,z,c in reqs}
 mb_err=max(abs(mb[k]['lp'][v]-seq[k]['lp'][v]) for k in mb for v in mb[k]['lp']); assert mb_err<.001 and all(mb[k]['generated']==seq[k]['generated'] for k in mb); print('hybrid batch fixture LP error',mb_err,flush=True)
 r.candidate_batch=3""")
s=s.replace("out={'weighted_gradient_error':werr","out={'hybrid_batch_lp_error':mb_err,'weighted_gradient_error':werr")
p.write_text(s,encoding='utf8')
