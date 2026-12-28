from pathlib import Path
import csv,json,statistics,collections,datetime
D=Path(__file__).resolve().parent; A=D/'analysis'
ARMS=['original_none','original_mention','original_lookup','neutral_paraphrase','generic_label','existing_numeric','absent_numeric','existing_nonnumeric','absent_nonnumeric','ledger_mention']
TASKS=['official','ledger','separate','joint']
SEEDS=['17','29','43','71','101']
def load(name):return list(csv.DictReader((A/name).open(encoding='utf-8-sig')))
def fmt(s):return f'{float(s):.2f}' if s not in ('',None) else '—'
def table(header,rows):
 return '\n'.join(['| '+' | '.join(header)+' |','|'+'|'.join(['---']*len(header))+'|']+['| '+' | '.join(str(x) for x in row)+' |' for row in rows])
def run():
 status=json.loads((A/'progress.json').read_text(encoding='utf8'))
 cells=load('seed_cells.csv');family=load('family_scores.csv');contrasts=load('paired_contrasts.csv');sample=load('sampling_contrasts.csv');sources=load('error_sources.csv');parity=load('historical_parity.csv');qual=load('qualification.csv')
 lines=['# Experiment 1: Controlled field-label and wording substitutions', '', 'Generated report from actual saved generations, not a reconstruction from paper claims. UTC '+datetime.datetime.now(datetime.timezone.utc).isoformat(), '', '## Status', table(['Checkpoint/language','Actual generated rows','Expected','Complete'],[(k,v['rows'],v['expected'],v['complete']) for k,v in status.items()]),'', '## Design and endpoints', (D/'EXPERIMENT1_LOCK.md').read_text(encoding='utf8').replace('# Experiment 1: field-name interference (output-blind protocol)','').strip(), '', 'The source deck, 24 worlds and cue-free prefix/suffix are held fixed within every pair. The default metric denominator is 24 worlds per task; joint success requires all three responses from the same world to be correct. A qualification failure is recorded rather than silently removed. Source labels describe which observed value matches a generated number, not a demonstrated internal retrieval process. The two instrument readings, ledger and unrelated values are distinct within every world. With no active protocol, both readings are unlicensed. A grammar-conforming but unsupported number is classified as other numeric, not an abstention; zero is the explicitly specified abstention code. A malformed or non-terminated output is classified invalid.']
 for key,v in status.items():
  model,lang=key.split('/')
  if not v['complete']:continue
  sel=lambda rows:[r for r in rows if r['model']==model and r['language']==lang]
  cc=sel(cells);ct=sel(contrasts);ss=sel(sample);ff=sel(family);qq=sel(qual);pp=sel(parity);src=sel(sources)
  lines+=['',f'## {model} / {lang}','',f"Complete 4,440 responses; frozen deck SHA-256: {v['deck_sha256']}",'','### Qualification',table(['seed','qualified','correct controls by type'],[(r['seed'],r['qualified'],', '.join(f'{k}={v["correct"]}/{v["n"]}' for k,v in json.loads(r['controls']).items())) for r in qq]),'','### Greedy accuracy (count / 24)']
  mapping={(r['seed'],r['arm'],r['task']):int(r['correct']) for r in cc}
  lines += [table(['Condition']+TASKS,[[a]+[mapping['greedy',a,t] for t in TASKS] for a in ARMS]), '', '### Five sampling seeds: individual counts and mean ± sample SD (percentage points)']
  rows=[]
  for a in ARMS:
   for t in TASKS:
    ds=[mapping[s,a,t] for s in SEEDS]
    rows.append([a,t,*ds,f'{statistics.mean(ds)*100/24:.2f} ± {statistics.stdev(ds)*100/24:.2f}'])
  lines += [table(['Condition','Task']+SEEDS+['Mean ± SD %'],rows), '', '### Greedy paired contrasts (ledger)',table(['Arm','Reference','Exact length only','n','gain','loss','delta pp'],[(r['arm'],r['reference'],r['exact_token_match'],r['n'],r['gain'],r['loss'],fmt(r['delta_pp'])) for r in ct if r['seed']=='greedy' and r['task']=='ledger']), '', '### Five-seed paired ledger contrasts',table(['Arm','Reference','Exact length only','n per seed','Mean delta pp','SD pp','Individual deltas'],[(r['arm'],r['reference'],r['exact_token_match'],r['n_per_seed'],fmt(r['mean_delta_pp']),fmt(r['sample_sd_pp']),', '.join(f'{float(s):.2f}' for s in json.loads(r['seed_deltas']))) for r in ss if r['task']=='ledger']), '', '### Family-level greedy ledger (six worlds per family)']
  fmap={(r['family'],r['arm']):int(r['correct']) for r in ff if r['seed']=='greedy' and r['task']=='ledger'}
  lines += [table(['Condition','F0 water','F1 mill','F2 weather','F3 workshop'],[[a]+[fmap[str(f),a] for f in range(4)] for a in ARMS]), '', '### Greedy incorrect ledger answer classes']
  c=collections.defaultdict(dict)
  for r in src:
   if r['seed']=='greedy' and r['task']=='ledger':c[r['arm']][r['source']]=int(r['wrong_count'])
  cs=['ledger_value','licensed_instrument_reading','unlicensed_instrument_reading','unrelated_field_value','abstention','other_numeric','invalid_format']
  lines += [table(['Condition']+cs,[[a]+[c[a][q] for q in cs] for a in ARMS]), '', '### Historical parity (reference arms only)',table(['Seed','N','Render hash exact','Text + stop exact','Accuracy exact'],[(s,*[sum(int(r[k]) for r in pp if r['seed']==s) for k in ('n','render_hash_match','response_and_stop_match','correctness_match')]) for s in ['greedy']+SEEDS])]
  if key=='Qwen3-4B/sw':
   lines += ['','### Main finding','The original 17/24 → 0/24 ledger contrast reproduced, with 216/216 exact greedy original-reference prompt and response parity. A neutral paraphrase with unchanged evidence and questions alone dropped ledger accuracy to 6/24, and a generic metalinguistic replacement to 9/24. The field-label comparison at identical rendered length shows existing and absent numeric labels both reduce performance; the absent label is not evidence and no value was given. Existing textual protocol labels likewise reduce it. These results support severe cue wording sensitivity plus additional effects of naming particular fields, not an exclusive field-repetition, numerical-salience, or field-existence mechanism. Compare source-class patterns: original mention largely produces instrument values; a metalinguistic existing numeric cue often produces the separately recorded field’s value. A single mechanism cannot be inferred from those behavioral classes. The original no-cue Kiswahili string also has two spaces after the cue; a separately identified post-hoc crossover controls this rival.']
 for wp in sorted(D.glob('*.sw.whitespace.scores.json')):
  wmodel=wp.name.removesuffix('.sw.whitespace.scores.json')
  score=json.loads(wp.read_text(encoding='utf8'))
  lines += ['', f'## Exploratory whitespace crossover: {wmodel}', '',(D/('WHITESPACE_CROSSOVER_LOCK.md' if wmodel=='Qwen3-4B' else 'WHITESPACE_CROSS_MODEL_LOCK.md')).read_text(encoding='utf8').strip(),'','### Cell counts (/24)']
  rows=[]
  for mode in ['greedy']+SEEDS:
   for arm,c in score[mode]['cells'].items():rows.append([mode,arm,*[f"{c[t]['correct']}/{c[t]['n']}" for t in TASKS]])
  lines +=[table(['Seed','Cue: spaces']+TASKS,rows),'','### Ledger contrasts and token-length histograms',table(['Seed','Contrast','n','Gain','Loss','Token length A−B histogram','Family net counts'],[(s,a,v['n'],v['gain'],v['loss'],v['token_difference_histogram'],v['family_delta']) for s in ['greedy']+SEEDS for a,v in score[s]['contrasts'].items() if a.endswith('ledger')]),'', '### Exact-main repeat parity',table(['Seed','N','Hash exact','Text+stop exact','Correctness exact'],[(s,*[score[s]['main_run_exact_repeat'].get(k,0) for k in ('n','hash','text_stop','correctness')]) for s in ['greedy']+SEEDS])]
 if (D/'WHITESPACE_FINDING.md').exists():lines+=['',(D/'WHITESPACE_FINDING.md').read_text(encoding='utf8')]
 lines += ['', '## Reproducibility files', '', '- run_exp1.py, EXPERIMENT1_LOCK.md, immutable decks, matching metadata, runtime locks, raw JSONL, score JSON & logs.', '- analyze_exp1.py independently joins generation records to frozen prompt IDs; all data in analysis/ including seed-by-arm/task counts, family tables, contrast gains/losses, exact token-match counts, qualification, historical parity, error-source counts and full joined transcripts.', '- whitespace_exp1.py and WHITESPACE_CROSSOVER_LOCK.md retain the post-hoc run separately.', '', '## Scope','Do not count the 24 worlds or five stochastic draws as independent scenario families. Four original semantic settings are the independent descriptive units here; Experiment 2 addresses independent family generalization. Model-specific matched cue templates can differ, so cross-model differences are descriptive. Kiswahili novel control wording remains machine-authored pending new human review. Source category is output-level only. The native causal follow-ups require separate runtime agreement, positions, and controls.']
 (D/'EXPERIMENT1_REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
 print(D/'EXPERIMENT1_REPORT.md')
if __name__=='__main__':run()

