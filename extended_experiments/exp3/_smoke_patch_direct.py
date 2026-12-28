from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\engineering_smoke.py')
s=p.read_text(encoding='utf8')
needle=" print('partial native suffix prefix max LP err',max(pe),flush=True)"
assert needle in s
s=s.replace(needle,needle+"""
 from native_patch_recompute_control import patched_recompute_generate
 for c in range(len(r.layers)):
  control,_=patched_recompute_generate(r,a,c,hh2[c],list(range(a['n'])))
  assert control==seq[str(c)+'0']['generated'][0]
 print('direct patched no-cache greedies exact',flush=True)""")
s=s.replace("out={'hybrid_padded_candidate_lp_error':mp_err","out={'patched_no_cache_greedy_exact':True,'hybrid_padded_candidate_lp_error':mp_err")
p.write_text(s,encoding='utf8')
