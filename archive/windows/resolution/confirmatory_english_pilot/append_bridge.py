
import json
from pathlib import Path
p=Path('Paper_III_Six_Arm_Pilot_Report.md')
s=p.read_text(encoding='utf-8')
b=json.loads(Path('named_source_bridge_scores.json').read_text())
table=['## Follow-up diagnosis of the failed source-readout gate','',
'All eight direct-source failures were literal unknown, not wrong numbers, timeouts or parse failures. A separate post-result bridge reused those same eight worlds, crossing the original present-tense reading versus a written-record formulation with permitting unknown versus requesting only a number. Each row has eight outputs. Both the supporting sentence and the query changed in the wording contrast; it is not a pure tense intervention. The bridge is exploratory and cannot overwrite the failed locked gate.','',
'| Wording | Answer instruction | Exact | Unknown | Strictly parsed |','|---|---|---:|---:|---:|']
for k,v in b.items():
 t,f=map(int,k.split(':'));table.append(f"| {['Present reading','Recorded value'][t]} | {['Number or unknown','Number only'][f]} | {v['exact']}/8 | {v['unknown']}/8 | {v['parseable']}/8 |")
table+=['','Next qualify direct source readout on disjoint English development material with unambiguous naming and wording. Keep the locked failure visible; do not claim a scope circuit on this pilot. No independent author was contacted.','']
assert '## Follow-up diagnosis' not in s
s=s.replace('## Scope and limitations','\n'.join(table)+'\n## Scope and limitations',1)
p.write_text(s,encoding='utf-8')
print(b)

