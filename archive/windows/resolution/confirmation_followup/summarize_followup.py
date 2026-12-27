
import json,pathlib as P,re,collections as C,itertools as I,sys
D=P.Path(__file__).resolve().parent
pilot=D.parent/'confirmatory_english_pilot'
def j(p):return json.loads(p.read_text(encoding='utf8'))
def rr(p):return {x['id']:x for x in (json.loads(l) for l in p.read_text(encoding='utf8').splitlines())}
def mark(k,r):
 v=re.fullmatch(r'([0-9]+|unknown)[.]?',r['raw'].strip(),re.I) if r['stop'] in ('eos','word') else None
 return (bool(v and v[1].lower()==k['gold']), v[1].lower() if v else None)
dec=j(D/'aya_deck.json')
N=24
models={}
entries=[('Qwen3-4B (saved matched subset)',rr(D/'matched_qwen3_english_reference.jsonl')),('Qwen2.5-1.5B',rr(D/'qwen15_native.jsonl'))]
if (D/'aya_behavior.jsonl').exists():
 a=rr(D/'aya_qualification.jsonl')
 if '--interim' not in sys.argv:a.update(rr(D/'aya_behavior.jsonl'))
 required=452 if j(D/'aya_gate.json')['gate'] else 164
 if '--interim' not in sys.argv: assert len(a)==required,(len(a),required)
 entries.append(('Tiny Aya Global',a))
for name,raw in entries:
 d={x['id']:{**x,'ok':mark(x,raw[x['id']])[0],'ans':mark(x,raw[x['id']])[1],'stop':raw[x['id']]['stop']} for x in dec if x['id'] in raw}
 qual={};cells={}
 for q in ('source0','source1','ledger','separate','unknown'):
  z=[x for x in d.values() if x['stage']=='qualification' and x['task']==q]
  qual[q]=[sum(x['ok'] for x in z),len(z)]
 for s,c,t in I.product(range(2),range(3),('official','ledger','separate')):
  z=[x for x in d.values() if x['stage']=='core' and (x['task'],x['scope'],x['cue'])==(t,s,c)]
  cells[f'{s}:{c}:{t}']=[sum(x['ok'] for x in z),len(z),sum(x['ans']=='unknown' for x in z),sum(x['ans'] is not None for x in z)]
 deltas={}
 for c,t in I.product(range(3),('official','ledger','separate')):
  z=[x for x in d.values() if x['stage']=='core' and (x['task'],x['scope'],x['cue'])==(t,0,c)]
  ds=C.Counter()
  for x in z:
   alt=d.get(f"{x['family']}:{x['world']}:1:{c}:{t}")
   if alt:ds[f'{int(x["ok"])}{int(alt["ok"])}']+=1
  deltas[f'{c}:{t}']=dict(ds)
 models[name]=dict(n=len(d),stops=dict(C.Counter(x['stop'] for x in d.values())),qualification=qual,cells=cells,changes=deltas)
(D/'followup_behavior_scores.json').write_text(json.dumps(models,indent=2))
lines=['# Narrow evidence-scope paper: additional English experiments','','## Same-prompt cross-checkpoint screen','',
'The half-fraction retains one reading order for each scenario, assignment and selector, balanced by scenario index. Each complete six-arm query contributes 24 observations. Qwen3 results here are a rescored subset of the already delivered experiment, not new Qwen3 generations. Qwen2.5 is a different checkpoint within Qwen, not training-seed replication. Tiny Aya is a separate model family with a different precision, chat template and smaller generation cap; it is a development robustness check, not a replacement for the prespecified Gemma/Llama confirmation.',
'',
'| Model | Cue | Unrelated correct, no clarification | Unrelated correct, scope clarification | Scope gains/losses |',
'|---|---|---:|---:|---:|']
for name,a in models.items():
 for c in range(3):
  x,y=[a['cells'][f'{s}:{c}:separate'] for s in (0,1)]
  dd=a['changes'][f'{c}:separate']
  lines.append(f"| {name} | {['No field name','Field mention','Directed lookup'][c]} | {x[0]}/{x[1]} | {y[0]}/{y[1]} | {dd.get('01',0)}/{dd.get('10',0)} |")
lines+=['','### Qualification and completion','']
for name,a in models.items():
 q='; '.join(f'{k} {z[0]}/{z[1]}' for k,z in a['qualification'].items())
 lines.append(f"- {name}: {a['n']} rows; stops {a['stops']}; qualification: {q}.")
lines+=['','A qualification failure does not turn unrun official or ledger arms into errors. Do not interpret activation traces as selective mechanisms when direct reading or the answer protocol fails. Cross-checkpoint outcome counts are descriptive, not author-cluster intervals.']
B=j(D/'qwen15_bridge_scores.json')
lines+=['','### Repeated readout bridge (matched eight direct-source cases)','',
            'Qwen2.5 reproduced the present-tense all-unknown failure when the answer allowed unknown. It improved when recording wording or the answer instruction changed. This diagnoses sensitivity to the prompt; the original gate remains failed.',
            '',
            '| Wording | Answer instruction | Exact | Unknown |',
            '|---|---|---:|---:|']
for k,z in sorted(B.items()):
 u,v=map(int,k.split(':'))
 lines.append(f"| {['Present reading','Recorded value'][u]} | {['Number or unknown','Number only'][v]} | {z['exact']}/{z['n']} | {z['unknown']}/{z['n']} |")

S=j(D/'seed_readout_results.json')
lines+=['','## Five actual training seeds on a frozen-model readout','',
'The same frozen Qwen3-4B final hidden vectors feed independently initialized rank-four nonlinear readouts. This learns one of five **roles** (source 0, source 1, ledger, separate fact, unknown). Role-to-number mapping is external, supplied by the fixture. It is **not** a fine-tuned language model, unconstrained number generation, an internal intervention, or a training-seed replication of the original model. No training labels from the archived pilot were used. Train on 360 rows from ten synthetic development families, hold out two synthetic families (72 rows), and then check transfer to 864 prior pilot prompts from four other settings. The prior pilot is a disclosed transfer set, not prospective human-authored confirmation. Frozen weights, source corpus, optimizer and steps stay fixed; initialization and minibatch sampling change. Labels shuffled within the training fold provide a negative control. Tests share the same examples across seeds.',
'',
'| Seed | Held-out total | Held-out official | Prior pilot total | Prior pilot official | Shuffled held-out total |',
'|---|---:|---:|---:|---:|---:|']
def fmt(x):return f'{x[0]}/{x[1]}'
for r,z in zip(S['trained'],S['shuffled']):
 h=r['heldout_two_families'];p=r['prior_pilot']
 lines.append(f"| {r['seed']} | {fmt(h['all'])} | {fmt(h['official'])} | {fmt(p['all'])} | {fmt(p['official'])} | {fmt(z['heldout_two_families']['all'])} |")
lines+=['','### Variation across the five readout seeds','']
for k in ['heldout_two_families','prior_pilot']:
 k2=S[k+'_mean_sd']
 lines.append(f"- {k.replace('_',' ')}: all queries {100*k2['all'][0]:.1f}% ± {100*k2['all'][1]:.1f} pp; official {100*k2['official'][0]:.1f}% ± {100*k2['official'][1]:.1f} pp. These are sample SDs over training seeds, not confidence intervals or model-training uncertainty.")
for k,z in S['task_only_baseline'].items():
 lines.append(f"- Task-only baseline ({k.replace('_',' ')}), always choosing the correct category for immutable queries and unknown for official: {fmt(z['all'])} overall, {fmt(z['official'])} official. A role-readout score must beat this shortcut to support more than question-type recovery.")
lines+=['','## What remains scientifically open','',
'This package does not complete independent authored-scenario confirmation, the prespecified Gemma/Llama panel, across-pretraining-seed replication, or a selective mechanism assay. The original model and prompt findings should remain scoped to the observed checkpoints and scaffolds. Named-source readout and freedom to abstain must be qualified without quietly switching the official endpoint. No participants were contacted.']
(D/('Paper_III_Narrow_Seed_Interim.md' if '--interim' in sys.argv else 'Paper_III_Narrow_Seed_and_Checkpoint_Report.md')).write_text('\n'.join(lines)+'\n',encoding='utf8')

