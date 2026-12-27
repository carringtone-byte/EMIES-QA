
from pathlib import Path
import json,itertools as it,collections as C,hashlib,re
root=Path(__file__).resolve().parent
S=json.loads((root/'pilot_scores.json').read_text())
D=json.loads((root/'pilot_deck.json').read_text())
R=[json.loads(l) for l in (root/'pilot_responses.jsonl').read_text().splitlines()]
assert len(D)==len(R)==884 and [x['id'] for x in D]==[x['id'] for x in R]
def val(y):
    z=re.fullmatch(r'([0-9]+|unknown)[.]?',y['raw'].strip(),re.I)
    return z[1].lower() if z and y['stop'] in ('eos','word') else None
M={x['id']:(x,y,val(y)==x['gold']) for x,y in zip(D,R)}
def F(f,w,s,c,t):return M[f'{f}:{w}:{s}:{c}:{t}'][2]
N=48
groups=sorted({(x['family'],x['world']) for x in D if x['stage']=='core'})
def transitions(fun):
    return C.Counter((fun(f,w,False),fun(f,w,True)) for f,w in groups)
def report(x):
    return f"{x[(0,1)]} gains, {x[(1,0)]} losses"
lines=[
'# English evidence scope: six-arm development pilot',
'',
'## What ran',
'',
'Four assistant-authored English fixtures from one authoring process; 12 matched worlds, six wording arms and three separate queries/world, plus five direct-readout controls per fixture. 864 core responses plus 20 controls; one fixed Qwen3-4B Q4_K_M checkpoint, greedy non-thinking Windows Vulkan, 96-token cap. The 24 archived prompts were replayed separately with their original 64-token cap and same weight hash and server build. No independent fixture authors, new checkpoints, training seeds or human validation; do not use this report as confirmation.',
'',
f"Legacy comparison: **{S['legacy_exact_raw_and_stop']}** exact raw continuation and stop reason; this is same-harness replay, not independent replication. Pilot stop counts: {S['stops']}.",
'',
'## Six-cell outcomes',
'',
'Each row has 48 matched worlds. Correctness is strict and includes format/stop. Joint requires all three queries correct in the same world. The quartet holds each device presentation order fixed and requires both active protocols under both assignments to be correct.',
'',
'| Boundary reminder | Field cue | Separate exact | Separate unknown | Official exact | Ledger exact | Joint exact | Official quartets |',
'|---|---|---:|---:|---:|---:|---:|---:|']
for s,k in it.product(range(2),range(3)):
 c=lambda t:S['cells'][f'{s}:{k}:{t}']
 lines.append(f"| {['Matched neutral','Scope only'][s]} | {['No field name','Mention only','Directed lookup'][k]} | {c('separate')['ok']}/48 | {c('separate')['unknown']}/48 | {c('official')['ok']}/48 | {c('ledger')['ok']}/48 | {S['joint'][f'{s}:{k}'][0]}/48 | {S['official_active_quartets'][f'{s}:{k}'][0]}/8 |")
lines+=['','## Paired effects, not independent comparisons','',
'| Fixed cue | Separate gain/loss | Official gain/loss | Ledger gain/loss | Joint gain/loss |',
'|---|---|---|---|---|']
for k in range(3):
 a=[]
 for t in ('separate','official','ledger','joint'):
  d=S['paired_scope'][f'{k}:{t}'];a.append(f"{d.get('0->1',0)} / {d.get('1->0',0)}")
 lines.append('| '+' | '.join([['No field name','Mention only','Directed lookup'][k],*a])+' |')
lines+=['','Cue-only transitions while the scope slot stays neutral:']
for left,right in [(0,1),(1,2)]:
 x=transitions(lambda f,w,b:F(f,w,0,right if b else left,'separate'))
 lines.append(f'- Cue {left} → {right}: {report(x)}.')
lines+=['','### Separate-fact accuracy per fixture','',
'| Fixture | Neutral/no cue | Scope/no cue | Neutral/mention | Scope/mention | Neutral/lookup | Scope/lookup |',
'|---|---:|---:|---:|---:|---:|---:|']
for f,n in enumerate(('Dock','Theatre','Observatory','Greenhouse')):
 lines.append('| '+n+' | '+' | '.join(str(S['separate_by_family'][f'{f}:{s}:{c}']['ok'])+'/12' for c,s in it.product(range(3),range(2)))+' |')
lines+=['','## What this pilot distinguishes','']
se=lambda s,c:S['cells'][f'{s}:{c}:separate']['ok']
lines.append(f'With no field name, scope clarification moves {se(0,0)}/48 to {se(1,0)}/48. Without clarification, mentioning the field moves {se(0,0)}/48 to {se(0,1)}/48, and the explicitly directed cue yields {se(0,2)}/48. Adding scope to the directed cue moves {se(0,2)}/48 to {se(1,2)}/48.')
if se(0,1)>=46 and abs(se(1,0)-se(0,0))<=3:
    lines.append('Here a field-name mention without a lookup command is sufficient to recover nearly all separate answers. The near ceiling in cued arms limits the test of incremental benefit; the no-field contrast retains headroom but shows little net change. Inspect paired changes before concluding that the edit had no effect on individual worlds. This is a wording-level pilot, not evidence about what attention heads or hidden states implement.')

lines+=['','## Qualifications','']
for k,v in S['qualification'].items(): lines.append(f"- {k}: {v['ok']}/{v['n']} exact, {v['parse']}/{v['n']} parsed.")
lines+=['','## Scope and limitations','',
'These are finite, matched development counts. The wording variants are fixed before model generation, but the stimuli were authored here, not by independent contributors. Neutral prose is not a pure token placebo; this study does not generalize across alternative phrasings. Directional lookup may make the separate field more salient even on the official query. The pilot can detect spillover or ceiling in these prompts, but cannot establish a selective scope mechanism. Do not fit an internal intervention on these pilot outputs and claim a held-out replication. The separately supplied authoring brief is unsent.',
'','Files: frozen deck and hash lock, complete saved responses, runtime manifest, replay subset and responses, logical audit, scoring/report scripts. The archived weights are identified by hash but not redistributed. The exact legacy comparison uses the already archived raw file from the prior English routing experiment.']
(root/'Paper_III_Six_Arm_Pilot_Report.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print('\n'.join(lines[:37]))

