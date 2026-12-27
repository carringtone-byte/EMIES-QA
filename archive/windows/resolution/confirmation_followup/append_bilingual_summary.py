
from pathlib import Path
import json,itertools as I
p=Path('Paper_III_Narrow_Seed_and_Checkpoint_Report.md')
s=p.read_text(encoding='utf8');z=json.loads(Path('bilingual_paired_summary.json').read_text())
lines=['## Same-checkpoint matched Kiswahili development screen','',
'New Qwen3-4B runs cover 452 Kiswahili prompts. These are assistant-translated draft fixtures with no independent adjudication. Only structural correspondence and numeric keys were checked. The 452-row matched English subset comes from the earlier run. Exact scoring requires an integer or the local uncertainty word (unknown or haijulikani) with normal termination. Do not attribute differences to language alone.',
'','| Scope | Cue | EN separate fact | SW separate fact | EN official | SW official | EN ledger | SW ledger |','|---|---|---:|---:|---:|---:|---:|---:|']
for a,b in I.product(range(2),range(3)):
 row=[]
 for t,lng in I.product(('separate','official','ledger'),('en','sw')):
  q=z['arms'][f'{a}:{b}:{t}'][lng];row.append(f"{q['exact']}/{q['n']}")
 lines.append('| '+' | '.join([['Neutral','Clarified'][a],['No field name','Mention only','Directed lookup'][b],*row])+' |')
lines+=['','| Qualification | EN exact | SW exact |','|---|---:|---:|']
for t,u in z['qualification'].items():
 a,b=u['en'],u['sw'];lines.append(f"| {t} | {a['exact']}/{a['n']} | {b['exact']}/{b['n']} |")
for lng,a in z['entire'].items():
 lines.append(f"\n- {lng}: {a['parsed']}/{a['n']} strictly parseable; stops {a['stops']}.")
if 'sw_bold_sensitivity' in z:
 d=z['sw_bold_sensitivity']['totals']
 lines+=['', 'Post-hoc format-only sensitivity: accepting a single exact answer wrapped in Markdown bold results in '+str(d['relaxed_parsed'])+'/452 parsed and '+str(d['relaxed_exact'])+'/452 exact. All accepted outputs are uncertainty responses; '+str(d['relaxed_inappropriate_unknown'])+' were inappropriate. Strict scores are unchanged.']
lines+=['','Independent Kiswahili validation stays pending. No bilingual mechanism or procedural parity claim is warranted.','']
s=s.replace('## What remains scientifically open','\n'.join(lines)+'\n## What remains scientifically open',1)
p.write_text(s,encoding='utf8')

