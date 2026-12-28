from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\engineering_smoke.py')
s=p.read_text(encoding='utf-8')
s=s.replace("out={'causal_error':causal_error","pa=r.causal_prefix(a);pb=r.causal_prefix(b);kv=[]\n for cut in range(len(r.layers)):\n  donor=r.capture_prompt(b,cut)\n  ca_direct=r.causal_score(a,cut,donor,[*range(a['n'])],(None,))\n  zz=r.score_from_prefix(a,*r.splice_full_prompt(pa,pb,cut),(None,))\n  ee=max(abs(ca_direct['lp'][v]-zz['lp'][v]) for v in zz['lp']); assert ee<.001 and zz['generated']==ca_direct['generated'];kv.append(ee)\n out={'kv_splice_errors':kv,'causal_error':causal_error")
p.write_text(s,encoding='utf8')
