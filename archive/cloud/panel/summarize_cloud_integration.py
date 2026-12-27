from pathlib import Path
import json, statistics, hashlib
D=Path(__file__).parent
SEEDS=[17,29,43,71,101]
out={'cohort':['KW5','MORENA'],'frozen_deck_sha256':'a5f13f4febc0c9cb1a0d8c8f2bb426f20ab310c471d7ec463fd8377a930ee925','qualification_rule':'Per language 20 fresh direct controls; at least 18/20 total and 3/4 per category. All core rows are retained regardless of status.','count_denominators':{'qualification_per_category':4,'per_language_qualification':20,'per_arm_per_language':24,'core_rows_per_language':432,'rows_per_model_per_mode':904},'sampling_variability':'five numeric-answer decoder seeds at .35; standard deviation is across these seeds, NOT across scenarios, authors, or base-model training','external_head_scope':'English-only frozen-feature auxiliary readout, 360 authored training rows and 72 rows from two held-out authored families, 140 updates; not base-model training, arbitrary numeric answer mapping via external roles','models':{}}
d=json.loads((D/'data'/'kisw_fresh_digit_deck.json').read_text())
assert len(d)==904 and hashlib.sha256((D/'data'/'kisw_fresh_digit_deck.json').read_bytes()).hexdigest()==out['frozen_deck_sha256']
audit=json.loads((D/'cloud_independent_scores.json').read_text())
for name in out['cohort']:
 p=D/f'{name}_scores.json'
 r=json.loads(p.read_text())
 assert r['rows']==904*6 and set(r['modes'])=={'greedy',*(str(s) for s in SEEDS)}
 z={'backend':'Native PyTorch 2.6.0 CPU','frozen_weight_dtype':'float32' if name=='KW5' else 'bfloat16','weight_sha256':json.loads((D/f'{name}_runtime.json').read_text())['files']['model.safetensors'],'greedy':{},'sampling':{},'head':{'status':'pending'}}
 for lang in ('en','sw'):
  g=r['modes']['greedy'][lang]
  assert sum(g['qualification'].values())<18
  n=audit[name]['modes']['greedy'][lang]
  assert all(a==n['controls'][k][0] for k,a in g['qualification'].items())
  z['greedy'][lang]={'qualification_by_category':g['qualification'],'qualification_total':sum(g['qualification'].values()),'qualified':g['passed'],'six_arms':g['core'],'primary_neutral_ledger_mention_vs_no_cue':g['mention_vs_none']['0:ledger']}
  primary=[]
  for seed in SEEDS:
   w=r['modes'][str(seed)][lang]
   ne=w['core']['0:0']['ledger']; me=w['core']['0:1']['ledger']; diff=w['mention_vs_none']['0:ledger'];nd=me-ne
   assert nd==diff['gain']-diff['loss']
   primary.append(dict(seed=seed,qualification_by_category=w['qualification'],qualification_total=sum(w['qualification'].values()),qualified=w['passed'],neutral_ledger_no_cue_correct=ne,neutral_ledger_mention_correct=me,neutral_ledger_delta_correct=nd,**diff))
  changes=[ele['neutral_ledger_delta_correct']/24 for ele in primary]
  z['sampling'][lang]={'seeds':primary,'paired_ledger_delta_fraction_mean':statistics.mean(changes),'paired_ledger_delta_fraction_sample_sd':statistics.stdev(changes)}
 hp=D/f'{name}_heads'/'scores.json'
 if hp.exists():
  h=json.loads(hp.read_text());assert {r['seed'] for r in h['rows'] if not r['shuffled']}==set(SEEDS)
  assert len(h['rows'])==10 and len({r['weight_hash'] for r in h['rows']})==10
  z['head']={'status':'verified complete','held_out_mean_sd_fraction':h['holdout_mean_sd'],'label_permutation_mean_sd_fraction':h['permuted_mean_sd'],'task_only_baseline':h['task_baseline'],'per_seed':[{k:r[k] for k in ('seed','shuffled','heldout','weight_hash')} for r in h['rows']]}
 out['models'][name]=z
out['note']='Native Crane BF16 partial backup is separately labeled in this package and must not be counted as another primary checkpoint.'
(D/'cloud_panel_integration_scores.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print('VERIFIED:',[(k,'full inference',v['head']['status']) for k,v in out['models'].items()])

