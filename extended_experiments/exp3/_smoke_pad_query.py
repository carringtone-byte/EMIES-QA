from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\engineering_smoke.py')
s=p.read_text(encoding='utf8')
s=s.replace(" print('memo seed branch batch exact',flush=True)"," print('memo seed branch batch exact',flush=True)")
needle=" mm=batch_memo_generate(r,[a,b],bat,(None,17,29,43,71,101),batch=3); assert mm==indd; print('memo seed branch batch exact',flush=True)"
assert needle in s
s=s.replace(needle,needle+"""
 from batch_memo_generation import batch_recompute_generate,native_greedy_logits,compare_greedy_logits
 audit={};pad=batch_memo_generate(r,[a,b],bat,(None,17,29,43,71,101),batch=3,query_pad=16,audit=audit); assert pad==indd
 ref,raw_logits=native_greedy_logits(r,a)
 audit_result=compare_greedy_logits(r,a,pad[0][0],ref,audit,raw_logits);assert audit_result['passed']
 rec=batch_recompute_generate(r,[a,b],(None,17,29,43,71,101),batch=3);assert rec==indd
 print('padded query and full recompute exact sampled fixture',audit_result,flush=True)""")
s=s.replace("out={'memo_seed_branch_batch_exact':True","out={'padded_query_native_greedy_audit':audit_result,'memo_seed_branch_batch_exact':True")
p.write_text(s,encoding='utf8')
