"""Actual measured separate GGUF diagnostic report, no HF native claim."""
from pathlib import Path
import argparse,json,math,collections,statistics as st
def lse(v):
 m=max(v);return m+math.log(sum(math.exp(x-m) for x in v))
def src(g,v,gold):
 if not g.get('parsed'):return 'invalid_or_unterminated'
 a=g['raw']
 if a==gold:return 'correct_recipient_ledger'
 if a=='0':return 'abstention'
 if a==v['licensed']:return 'licensed_instrument'
 if a in v['readings']:return 'unlicensed_instrument'
 if a==v['separate']:return 'separate_fact'
 return 'other'
def verify_score(d,gold):
 lp=d['candidate_lp'];m=lp[gold]-lse([x for k,x in lp.items() if k!=gold])
 assert abs(m-d['margin'])<1e-7,(m,d['margin'])
def main():
 p=argparse.ArgumentParser();p.add_argument('--fixture',required=True);p.add_argument('--raw',nargs='+',required=True);p.add_argument('--out',required=True);a=p.parse_args()
 rows=[]
 for f in a.raw:rows.extend(json.loads(x) for x in Path(f).read_text(encoding='utf-8-sig').splitlines() if x.strip())
 deck=json.loads(Path(a.fixture).read_text(encoding='utf8'));by={x['id']:x for x in deck['pairs']}
 observed={r['id']:r for r in rows if r['kind']=='endpoint'};endpoint={r['id']:r for r in rows if r['kind']=='endpoint' and r['status']=='measured'};cut={(r['id'],r['cut']):r for r in rows if r['kind']=='cut'};inter=[r for r in rows if r['kind']=='intervention' and r['status']=='measured']
 for id,r in observed.items():
  g=by[id]['gold']
  for k in ('a','b'):verify_score(r[k],g)
 out=[]
 for r in inter:
  id=r['id'];g=by[id]['gold'];v=by[id]['source_values'];assert cut[(id,r['cut'])]['status']=='measured'
  for k in ('a','b'):verify_score(r[k],g)
  ev=endpoint[id]
  q=dict(id=id,contrast=r['contrast'],cut=r['cut'],region=r['region'],mask=r['mask'],candidate_lp=[r['a']['candidate_lp'],r['b']['candidate_lp']],endpoint_scores=r['endpoints'],patched_scores=[r['a']['margin'],r['b']['margin']],effects=r['effects'],absolute_reconstruction_error=[abs(x-y) for x,y in zip(r['effects'],r['full_effects'])],normalized_error=[abs(x-y)/max(abs(y),1e-6) for x,y in zip(r['effects'],r['full_effects'])],bitwise_identity=r['bitwise_identity'],archive_greedy_exact=ev['archive_exact'],generated=[r['a']['generation'],r['b']['generation']],sources=[[src(t,v,g) for t in r[k]['generation']] for k in ('a','b')],recipient_recovery=[int(not ev[k]['generation'][0]['correct'] and r[k]['generation'][0]['correct']) for k in ('a','b')],seconds=r['seconds'])
  out.append(q)
 result=dict(scope="Qwen3-4B pinned quantized CPU GGUF reciprocal residual patch only; not native HF replication, signed-gradient or prospective selective recovery",num_endpoints=len(endpoint),num_observed_endpoints=len(observed),observed_endpoints=list(observed.values()),num_cuts=sum(r['status']=='measured' for r in cut.values()),num_interventions=len(inter),failed=[r for r in rows if r.get('status') not in (None,'measured')],endpoints=list(endpoint.values()),cuts=list(cut.values()),interventions=out,fixture_exclusions=deck['exclusions'],runtime=[r for r in rows if r['kind']=='runtime'])
 root=Path(a.out);root.mkdir(parents=True,exist_ok=True);(root/'gguf_diag_summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
 lines=['# Separate quantized CPU activation diagnostic','',result['scope'],'',f"Observed endpoint pairs: {len(observed)}; endpoint pairs passing preregistered controls: {len(endpoint)}; validated cut pairs: {result['num_cuts']}; patch/mask records: {len(inter)}; refused or failed rows: {len(result['failed'])}.",'',
 '## Endpoint and backend comparison','','| Pair | Gold | CPU baseline→mention | Vulkan archive baseline→mention | Exact CPU/Vulkan response parity | Cached complete margin baseline/mention | Control status / TF error |','|---|---:|---|---|---|---|---|']
 for id,z in observed.items():lines.append(f"| {id} | {by[id]['gold']} | {z['a']['generation'][0]['raw']}→{z['b']['generation'][0]['raw']} | {'→'.join(z['archive_greedy'])} | {z['archive_exact']} | {z['a']['margin']:.4f}/{z['b']['margin']:.4f} | {z['status']} / {z.get('teacher_forced_lp_error')} |")
 lines+=['','## Controlled reciprocal patch score and generated output','','| Pair | Cut | Region | Positions | A→donor effect | B→donor effect | Generated A/B | Bitwise identity |','|---|---:|---|---:|---:|---:|---|---|']
 for r in out:lines.append(f"| {r['id']} | {r['cut']} | {r['region']} | {len(r['mask'])} | {r['effects'][0]:.4f} | {r['effects'][1]:.4f} | {r['generated'][0][0]['raw']}/{r['generated'][1][0]['raw']} | {r['bitwise_identity']} |")
 lines+=['','Endpoint observations that fail the direct teacher-forced/cache parity control are retained as actual raw outputs, not validated mechanism results. Raw generation seeds, complete candidate+EOS log probabilities, source values, exact region masks, reconstruction errors and control outcomes are in the JSON. Bitwise-equal masks reuse actual native CPU endpoints rather than fabricating new forward passes. A cue-twin donor shares all evidence values, so restored answers do not establish prospective value-disjoint recipient recovery. The full-sequence teacher-forced control tests fixed gold continuation; the separate endpoint teacher-forced check covers the full candidate universe. All selected priority pairs were enriched using observed Exp1 development outcomes; no independent held-out inference.']
 (root/'GGUF_DIAGNOSTIC_REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf8');print(json.dumps({k:result[k] for k in ('num_endpoints','num_cuts','num_interventions')},indent=2))
if __name__=='__main__':main()

