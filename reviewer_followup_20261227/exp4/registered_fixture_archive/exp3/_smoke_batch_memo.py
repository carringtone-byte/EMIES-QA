from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\engineering_smoke.py')
s=p.read_text(encoding='utf8')
s=s.replace(" print('partial native suffix prefix max LP err',max(pe),flush=True)"," print('partial native suffix prefix max LP err',max(pe),flush=True)\n from batch_memo_generation import batch_memo_generate\n mm=batch_memo_generate(r,[a,b],bat,(None,17,29,43,71,101),batch=3); assert mm==indd; print('memo seed branch batch exact',flush=True)")
s=s.replace("out={'partial_suffix_prefix_errors':pe","out={'memo_seed_branch_batch_exact':True,'partial_suffix_prefix_errors':pe")
p.write_text(s,encoding='utf8')
