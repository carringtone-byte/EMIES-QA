from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\engineering_smoke.py')
s=p.read_text(encoding='utf8')
needle=" print('direct patched no-cache greedies exact',flush=True)"
s=s.replace(needle,needle+"""
 from shared_prefix_gradient_padded import verify_shared,shared_prefix_evaluate
 grad_audit=[]
 for c in range(len(r.layers)):
  for alpha in (0.,.25,1.):
   h=hh1[c].float()+alpha*(hh2[c].float()-hh1[c].float())
   ga=verify_shared(r,a,c,ca,h,score_tol=.001,grad_rtol=1e-4,query_pad=16)
   assert ga['pass'],ga;grad_audit.append(ga)
 print('shared padded gradient fixture max LP err',max(x['max_candidate_score_error'] for x in grad_audit),'max rel gradient',max(x['relative_gradient_error'] for x in grad_audit),flush=True)""")
s=s.replace("out={'patched_no_cache_greedy_exact':True","out={'shared_padded_gradient_fixture':grad_audit,'patched_no_cache_greedy_exact':True")
p.write_text(s,encoding='utf8')
