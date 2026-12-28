from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\engineering_smoke.py')
s=p.read_text(encoding='utf8')
s=s.replace("out={'kv_splice_errors':kv","r.candidate_batch=3\n e_batch=r.prepare(a['body'],a['lang'],a['values'],a['gold']); st_batch,_=r.capture_candidates(e_batch,0)\n r.weighted_gradient=False; g_ind=r.evaluate(e_batch,0,st_batch,h=ha,grad=True)\n r.weighted_gradient=True; g_w=r.evaluate(e_batch,0,st_batch,h=ha,grad=True)\n werr=float((g_ind['grad']-g_w['grad']).abs().max()); assert werr<1e-5\n out={'weighted_gradient_error':werr,'kv_splice_errors':kv")
p.write_text(s,encoding='utf8')
