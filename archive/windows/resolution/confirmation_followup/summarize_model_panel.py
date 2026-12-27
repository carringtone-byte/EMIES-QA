from pathlib import Path
import json,statistics,sys
p=Path('primary_model_panel')
def read(f): return json.loads(f.read_text(encoding='utf8'))
out={}
for f in p.glob('*.primary.scores.json'):
 model=f.name.removesuffix('.primary.scores.json')
 z=read(f).get('greedy')
 if not z:continue
 count={}
 for l,row in z.items():
  d=row['cells']
  count[l]={'qual':row['qualified'],'control_n':sum(row['controls'].values()),'separate_neutral':[d['0:0']['separate'],d['0:1']['separate']],'ledger_neutral':[d['0:0']['ledger'],d['0:1']['ledger']], 'ledger_explicit':[d['1:0']['ledger'],d['1:1']['ledger']],'ledger_gains_losses':row['mention_vs_none']['ledger'],'parse_errors':row['wrong_format']}
 out[model]={'primary':count}
 s=p/(model+'.samples.scores.json')
 if s.exists():
  seeds=read(s)
  if len(seeds)==5:
   out[model]['decoding_seeds']={}
   for l in ('en','sw'):
    diffs=[(v[l]['cells']['0:1']['ledger']-v[l]['cells']['0:0']['ledger'])/24 for v in seeds.values()]
    out[model]['decoding_seeds'][l]={'five_paired_ledger_diffs':diffs,'mean':statistics.mean(diffs),'sample_sd':statistics.stdev(diffs)}
 h=p/(model+'.heads')/'fit_scores.json'
 if h.exists():
  rr=read(h)
  out[model]['external_heads_english']=dict(mean_sd=rr['mean_sd'],control_mean_sd=rr['shuffle_mean_sd'],harness_baseline=rr['baseline'])
(p/'windows_panel_summary.json').write_text(json.dumps(out,indent=2),encoding='utf8')
for k,x in out.items():print(k,x)

