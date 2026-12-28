from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\engineering_smoke.py')
s=p.read_text(encoding='utf-8-sig')
s=s.replace("out={'engineering_smoke_only':True", "manual=r.generate_many(a); auto=r.generate(a); assert manual[0]['raw']==auto['raw'] and manual[0]['terminated']==auto['terminated']\n out={'manual_generation':manual,'auto_greedy':auto,'engineering_smoke_only':True")
p.write_text(s,encoding='utf-8')
