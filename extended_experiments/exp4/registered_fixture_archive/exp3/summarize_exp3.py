"""Summarize actual E3 append-only results without imputing missing interventions."""
import argparse,json,statistics as st,math
from pathlib import Path
from collections import defaultdict,Counter
def rows(path):return [json.loads(x) for x in Path(path).read_text(encoding='utf8').splitlines() if x.strip()]
def avg(x):return st.mean(x) if x else None
def source(g,row):
 if not g or not g.get('parsed'):return 'invalid_or_unterminated'
 z=g['raw'].strip();v=row['source_values']
 if z==row['key']:return 'correct'
 if z=='0':return 'abstention'
 if z==v['ledger']:return 'ledger'
 if z==v['licensed']:return 'licensed_reading'
 if z in v['readings']:return 'unlicensed_reading' if v['licensed'] not in ('0',None) else 'unlicensed_no_active_protocol'
 if z==v['separate']:return 'separate_fact'
 return 'other'
def f(x):return 'n/a' if x is None else f'{x:.4f}'
def main():
 p=argparse.ArgumentParser();p.add_argument('--deck',required=True);p.add_argument('--output',required=True);args=p.parse_args()
 root=Path(args.output);deck={x['id']:x for x in json.loads(Path(args.deck).read_text(encoding='utf8'))}
 raw=rows(root/'raw.jsonl');latest={}
 for r in raw:
  if r['kind'] in ('capture','exclusion'):continue
  latest[(r['kind'],r.get('id'),r.get('cut'),r.get('region'))]=r
 parity=[r for r in latest.values() if r['kind']=='parity' and r.get('status')=='measured'];pr={r['id']:r for r in parity}
 pe=[];ids=[x for x in deck if deck[x]['task']=='ledger' and deck[x]['language']=='sw' and deck[x]['arm']=='original_none']
 for id in sorted(ids):
  twin=id.replace('original_none','original_mention')
  if id not in pr or twin not in pr:continue
  for a,b in zip(pr[id]['native'],pr[twin]['native']):
   assert a['seed']==b['seed']
   pe.append(dict(id=id,family=deck[id]['family'],world=deck[id]['world'],seed=a['seed'],none=int(a['correct']),mention=int(b['correct']),delta=int(b['correct'])-int(a['correct']),none_source=source(a,deck[id]),mention_source=source(b,deck[twin]),native_none=a,native_mention=b,quant_none=pr[id]['quant_raw'],quant_mention=pr[twin]['quant_raw']))
 group=defaultdict(list)
 for x in pe:group[str(x['seed']),x['family']].append(x)
 paired=[dict(seed=s,family=fam,n=len(v),none=sum(x['none'] for x in v),mention=sum(x['mention'] for x in v),delta=avg([x['delta'] for x in v]),gain=sum(x['delta']>0 for x in v),loss=sum(x['delta']<0 for x in v),sources_none=dict(Counter(x['none_source'] for x in v)),sources_mention=dict(Counter(x['mention_source'] for x in v))) for (s,fam),v in sorted(group.items())]
 scan=[r for r in latest.values() if r['kind']=='scan' and r.get('status')=='measured']
 whole={(r['id'],r['cut']):r for r in scan if r['region']=='whole'}
 scan_analysis=[]
 for x in scan:
  q=whole.get((x['id'],x['cut']));truth=q['effects'] if q else None
  er=None if truth is None else [abs(x1-x2) for x1,x2 in zip(x['effects'],truth)]
  ne=None if er is None else [a/max(abs(b),1e-6) for a,b in zip(er,truth)]
  gens=x.get('generated');classes=None if not gens else [source(gens[0],deck[x['id']]),source(gens[1],deck[x['id'].replace('original_none','original_mention')])]
  scan_analysis.append(dict(id=x['id'],cut=x['cut'],region=x['region'],effects=x['effects'],full_effects=truth,abs_error=er,normalized_error=ne,generation_sources=classes,generated=gens))
 ranks=[r for r in latest.values() if r['kind']=='rank' and r.get('status')=='measured']
 ar=defaultdict(list)
 for x in ranks:
  for name,rr in x['methods'].items():
   for direction in (0,1):
    rec=dict(id=x['id'],cut=x['cut'],direction=direction,mae=rr['abs_error'][direction],normalized=rr['normalized_error'][direction],effect=rr['effects'][direction],target=x['full_effects'][direction],generated=rr['generated'][direction]);ar[name].append(rec)
 methods={k:dict(N=len(v),mean_mae=avg([x['mae'] for x in v]),mean_normalized_error=avg([x['normalized'] for x in v]),rows=v) for k,v in ar.items()}
 cond=[r for r in latest.values() if r.get('status')!='measured']
 gate=json.loads((root/'parity_summary.json').read_text()) if (root/'parity_summary.json').exists() else None
 out=dict(parity_gate=gate,num_parity_rows=len(parity),paired_ledger_rows=pe,paired_by_family_seed=paired,num_scan_rows=len(scan),scan=scan_analysis,rank_summary=methods,rank_rows=len(ranks),controls=[r for r in latest.values() if r['kind']=='controls'],failed_or_incomplete=cond,exclusions=[r for r in raw if r['kind']=='exclusion'])
 (root/'summary.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
 lines=['# Experiment 3: Native mechanistic result audit','','Only actually measured rows are summarized. Missing rows and gate failures are not inferred.','',f'Native parity rows: {len(parity)}. Paired ledger seed/world rows: {len(pe)}. Native layer-region reciprocal rows: {len(scan)}. Signed attribution pair/cut rows: {len(ranks)}.','']
 if gate:lines+=['## Native versus quantized behavior','',f"\u0060{json.dumps(gate,ensure_ascii=False)}\u0060",'']
 lines+=['Family is the independent scenario unit; seeds repeat the same scenario and model. Exact seed-wise raw responses and response-source transitions are stored in summary.json and raw.jsonl.','',
 '### Paired ledger scores by family and seed','','| Seed | Family | Worlds | None correct | Mention correct | Change | Gains | Losses |','|---|---:|---:|---:|---:|---:|---:|---:|']
 for r in paired:lines.append(f"| {r['seed']} | {r['family']} | {r['n']} | {r['none']} | {r['mention']} | {f(r['delta'])} | {r['gain']} | {r['loss']} |")
 lines+=['','## Mechanistic scan','', '| Cut | Region | Reciprocal rows | Mean absolute effect | Mean reconstruction error |','|---:|---|---:|---:|---:|']
 cells=defaultdict(list)
 for q in scan_analysis:cells[q['cut'],q['region']].append(q)
 for (cut,region),v in sorted(cells.items()):lines.append(f"| {cut} | {region} | {len(v)} | {f(avg([abs(s) for x in v for s in x['effects']]))} | {f(avg([s for x in v if x['abs_error'] is not None for s in x['abs_error']]))} |")
 lines+=['','## Equal mask attribution budget','', '| Method | Reciprocal directions | MAE | Normalized reconstruction error |','|---|---:|---:|---:|']
 for k,v in methods.items():lines.append(f"| {k} | {v['N']} | {f(v['mean_mae'])} | {f(v['mean_normalized_error'])} |")
 lines+=['','Signed attribution uses more gradient calculations than local-gradient/norm baseline; the intervention mask size is matched. Random masks use five fixed seeds. Reconstruction fidelity is not selective answer recovery; all generated answers are reported in machine-readable results.','',f"Exclusions observed: {len(out['exclusions'])}; non-measured rows: {len(cond)}. Exact errors and missing data are retained. A complete test requires native-GGUF parity, all prespecified reciprocal cuts/regions and prospective attribution results. A failed gate alone cannot justify a native mechanism."]
 (root/'EXP3_RESULTS.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
 print(json.dumps({k:out[k] for k in ('num_parity_rows','num_scan_rows','rank_rows','parity_gate')},indent=2))
if __name__=='__main__':main()

