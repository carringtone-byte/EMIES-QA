from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\engineering_smoke.py')
s=p.read_text(encoding='utf8')
s=s.replace(" r.candidate_batch=3",""" from partial_suffix_prefix import capture_prefix_states,suffix_prefix
 pp1,hh1=capture_prefix_states(r,a);pp2,hh2=capture_prefix_states(r,b)
 pe=[]
 for k in range(len(r.layers)):
  changed=(hh1[k]!=hh2[k]).any(dim=-1).nonzero().flatten().tolist()
  mask=changed[:max(1,len(changed)//2)]
  zz,info=suffix_prefix(r,a,pp1,hh1[k],hh2[k],k,mask)
  sv=r.score_from_prefix(a,*zz,(None,))
  dv=r.causal_score(a,k,hh2[k],mask,(None,))
  zerr=max(abs(sv['lp'][v]-dv['lp'][v]) for v in sv['lp']);assert zerr<.001 and sv['generated']==dv['generated'];pe.append(zerr)
  z2,inf2=suffix_prefix(r,a,pp1,hh1[k],hh2[k],k,[])
  assert inf2['identity'] and z2[1] is pp1[1]
 print('partial native suffix prefix max LP err',max(pe),flush=True)
 r.candidate_batch=3""")
s=s.replace("out={'hybrid_batch_lp_error':mb_err","out={'partial_suffix_prefix_errors':pe,'hybrid_batch_lp_error':mb_err")
p.write_text(s,encoding='utf8')
