from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\engineering_smoke.py')
s=p.read_text(encoding='utf-8-sig')
s=s.replace("out={'manual_generation':manual","causal=r.causal_score(a,0,hb,mask=list(range(a['n'])),decode_seeds=(None,))\n direct=r.evaluate(a,0,ca,h=hb)\n causal_error=max(abs(causal['lp'][v]-direct['lp'][v]) for v in direct['lp']); assert causal_error<.001\n out={'causal_error':causal_error,'causal_gen':causal['generated'],'manual_generation':manual")
p.write_text(s,encoding='utf-8')
