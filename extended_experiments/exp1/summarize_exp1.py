from pathlib import Path
import csv,json,collections
D=Path(__file__).resolve().parent;A=D/'analysis'
ARMS=['original_none','original_mention','original_lookup','neutral_paraphrase','generic_label','existing_numeric','absent_numeric','existing_nonnumeric','absent_nonnumeric','ledger_mention']
def load(f):return list(csv.DictReader((A/f).open(encoding='utf-8-sig')))
def table(h,rs):return '\n'.join(['| '+' | '.join(h)+' |','|'+'|'.join(['---']*len(h))+'|']+['| '+' | '.join(map(str,r))+' |' for r in rs])
cells=load('seed_cells.csv');sam=load('sampling_contrasts.csv');qual=load('qualification.csv');parity=load('historical_parity.csv');status=json.loads((A/'progress.json').read_text(encoding='utf8'));keys=[tuple(k.split('/')) for k,v in status.items() if v['complete']]
a={(r['model'],r['language'],r['arm']):r['correct'] for r in cells if r['seed']=='greedy' and r['task']=='ledger'}
lines=['# Experiment 1 cross-checkpoint findings','', '## Ledger accuracy: exact greedy counts out of 24 worlds',table(['Checkpoint','Language','None','Mention','Lookup','Neutral paraphrase','Generic label','Present numeric','Absent numeric','Present textual','Absent textual','Ledger label'],[[m,l,*[a[m,l,arm] for arm in ARMS]] for m,l in keys]),'','## Five sampled runs: mean paired ledger-accuracy change ± sample SD (pp)', 'All five seeds are reported, including qualification failures; see qualification table and raw seed rows.']
contr=[('original_mention','original_none'),('neutral_paraphrase','original_none'),('generic_label','original_none'),('existing_numeric','generic_label'),('absent_numeric','generic_label'),('existing_nonnumeric','generic_label'),('absent_nonnumeric','generic_label'),('existing_numeric','absent_numeric'),('existing_nonnumeric','absent_nonnumeric'),('ledger_mention','generic_label')]
def v(m,l,a,b,exact):
 r=next((r for r in sam if r['model']==m and r['language']==l and r['arm']==a and r['reference']==b and r['task']=='ledger' and r['exact_token_match']==str(exact)),None)
 return f"{float(r['mean_delta_pp']):+.2f} ± {float(r['sample_sd_pp']):.2f} (n={r['n_per_seed']})" if r else '—'
lines += [table(['Checkpoint','Language',*[a+' / '+b for a,b in contr]],[[m,l,*[v(m,l,a,b,False) for a,b in contr]] for m,l in keys]),'','### Exact rendered-length pairs only',table(['Checkpoint','Language',*[a+' / '+b for a,b in contr]],[[m,l,*[v(m,l,a,b,True) for a,b in contr]] for m,l in keys]),'','## Qualification failures and historical parity']
qrows=[]
for m,l in keys:
 q=[r for r in qual if r['model']==m and r['language']==l]
 pp=[r for r in parity if r['model']==m and r['language']==l and r['seed']=='greedy']
 qrows.append([m,l,', '.join(r['seed'] for r in q if r['qualified']!='True') or 'none',*[sum(int(r[k]) for r in pp) for k in ('n','render_hash_match','response_and_stop_match','correctness_match')]])
lines += [table(['Checkpoint','Language','Failed seed modes','Greedy refs','Exact render','Exact text+stop','Exact correctness'],qrows)]
if (A/'whitespace_cells.csv').exists():
 wc=load('whitespace_cells.csv');ws=load('whitespace_sampling.csv');st=json.loads((A/'whitespace_progress.json').read_text(encoding='utf8'));keys2=[m for m,vv in st.items() if vv['complete']]
 lines += ['','## Whitespace crossovers (all Kiswahili)', 'Greedy ledger counts: one / two ASCII spaces at cue-question boundary; exactly the same cue otherwise.',table(['Checkpoint','Original none','Original mention','Neutral paraphrase'],[[m,*[' / '.join(next(r['correct'] for r in wc if r['model']==m and r['seed']=='greedy' and r['task']=='ledger' and r['arm']==arm and r['spaces']==str(n)) for n in (1,2)) for arm in ARMS[:2]+['neutral_paraphrase']]] for m in keys2]),'','Five-seed mean paired delta ± SD, pp']
 rr=[]
 for m in keys2:
  for q in ws:
   if q['model']==m and q['task']=='ledger' and q['exact_token_match']=='False':rr.append([m,q['arm']+' '+q['spaces'],q['reference']+' '+q['ref_spaces'],f"{float(q['mean_delta_pp']):+.2f} ± {float(q['sample_sd_pp']):.2f}",q['n_per_seed']])
 lines += [table(['Checkpoint','Arm/spaces','Ref/spaces','Mean delta ± SD','N'],rr)]
lines += ['','## Interpretation','- Historical Qwen3-4B SW original reference collapse reproduced numerically but is substantially confounded by a one-vs-two ASCII-space cue separator; the completed crossover directly establishes the behavioral sensitivity. Source classes, family loss vectors, seed deltas, and token-length changes are explicit in the evidence files. Same-space same-length residual wording comparison using neutral paraphrase supports a smaller lexical effect.','- English references use the same separator; Qwen3 English still exhibits ledger sensitivity, and a neutral paraphrase can improve accuracy. Tiny Aya effects are far smaller and Afrique SW reverses direction. No universal field-name, field-existence or numerical-salience mechanism follows. In particular, a target ledger label reduces even Afrique EN accuracy.','- Comparisons between existing numeric and nonnumeric labels do not isolate numerical salience independently of evidence role: the only named textual field in the frozen worlds used by this control is the protocol, governing official reports. The metalinguistic label conditions are interventions with fixed evidence, not a factorial manipulation of semantic roles.','- Four families and decoding seeds do not provide independent generalization. New Kiswahili control wording was not separately human-reviewed. Experiment 2 and native mechanistic controls address distinct unresolved questions.']
(D/'CROSS_MODEL_FINDINGS.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
print(D/'CROSS_MODEL_FINDINGS.md')

