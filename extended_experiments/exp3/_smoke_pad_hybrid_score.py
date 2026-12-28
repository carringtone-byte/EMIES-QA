from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\engineering_smoke.py')
s=p.read_text(encoding='utf8')
needle=" mb_err=max(abs(mb[k]['lp'][v]-seq[k]['lp'][v]) for k in mb for v in mb[k]['lp']); assert mb_err<.001 and all(mb[k]['generated']==seq[k]['generated'] for k in mb); print('hybrid batch fixture LP error',mb_err,flush=True)"
assert needle in s
s=s.replace(needle,needle+"\n mbpad=score_hybrid_requests(r,reqs,batch=3,generation_seeds=(None,17,29,43,71,101),query_pad=16); mp_err=max(abs(mbpad[k]['lp'][v]-seq[k]['lp'][v]) for k in mbpad for v in mbpad[k]['lp']); assert mp_err<.001 and all(mbpad[k]['generated']==seq[k]['generated'] for k in mbpad); print('hybrid padded batch LP error',mp_err,flush=True)")
s=s.replace("out={'padded_query_native_greedy_audit':audit_result","out={'hybrid_padded_candidate_lp_error':mp_err,'padded_query_native_greedy_audit':audit_result")
p.write_text(s,encoding='utf8')
