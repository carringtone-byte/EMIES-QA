"""Report the separate autoregressive-path GGUF follow-up without conflating TF.
Run only on actual output; original failed control remains distinct artifact."""
import argparse,json
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument('--raw',nargs='+',required=True);p.add_argument('--out',required=True);a=p.parse_args()
 rows=[json.loads(l) for f in a.raw for l in Path(f).read_text(encoding='utf-8-sig').splitlines() if l.strip()]
 ep=[r for r in rows if r['kind']=='endpoint'];pc=[r for r in rows if r['kind']=='candidate_path_control'];cuts=[r for r in rows if r['kind']=='cut'];masks=[r for r in rows if r['kind']=='intervention']
 out=dict(scope='Separate pinned quantized CPU same-autoregressive-path diagnostic; no TF/cache equivalence or HF native claim',endpoint_rows=ep,candidate_path_rows=pc,cut_rows=cuts,intervention_rows=masks,raw=rows)
 q=Path(a.out);q.mkdir(exist_ok=True,parents=True);(q/'AR_PATH_DIAGNOSTIC.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
 lines=['# Separate same-autoregressive-path diagnostic','',out['scope'],'',
 'The original direct teacher-forced-vs-cached numerical failure remains unchanged. This follow-up evaluates one defined objective: sum of log probabilities for actual sequential continuation tokens and EOG probability mass, comparing serialized cache restore to fresh prefill + native sequential continuation without serialization. Direct full-sequence teacher-forced scores are recorded separately, not treated as interchangeable. Same tolerance .02 nats.','',
 '| Pair | Candidate answer | Arm | Cached AR LP | Fresh AR LP | Direct TF LP | abs(Cached−Fresh) | abs(Cached−TF) |','|---|---|---|---:|---:|---:|---:|---:|']
 for r in pc:
  for k in ('a','b'):
   v=r[k];lines.append(f"| {r['id']} | {r['value']} | {k} | {v['cached_ar']:.5f} | {v['fresh_ar']:.5f} | {v['direct_tf']:.5f} | {v['cached_vs_fresh_abs']:.6f} | {v['cached_vs_tf_abs']:.6f} |")
 lines+=['','| Pair | Status | Same-AR max error | Direct TF max error | Direct TF equiv? | CPU/Vulkan archive outputs exact |','|---|---|---:|---:|---|---|']
 for r in ep:lines.append(f"| {r['id']} | {r['status']} | {r.get('fresh_autoregressive_lp_error')} | {r.get('teacher_forced_lp_error')} | {r.get('teacher_forced_path_equivalence_pass')} | {r.get('archive_exact')} |")
 lines+=['','## Mechanistic control outcomes','','| Pair | Cut | Status | Identity LP error | First logit donor error | Separate gold TF donor control | Fresh AR patched-gold LP error |','|---|---:|---|---:|---:|---:|---:|']
 for r in cuts:lines.append(f"| {r['id']} | {r['cut']} | {r['status']} | {r.get('identity_lp_error')} | {r.get('full_prompt_first_logit_error')} | {r.get('teacher_forced_full_gold_lp_error')} | {r.get('fresh_AR_patched_gold_lp_error')} |")
 lines+=['','All actual candidate path controls, source values, generated responses and seeds and validated mask records retained in JSON. Incomplete/failing rows are not imputed. Every sparse and whole-prompt intervention remains a quantized CPU diagnostic, not native BF16/FP32 evidence.']
 (q/'AR_PATH_DIAGNOSTIC.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
 print('endpoint rows',len(ep),'candidate path control rows',len(pc),'validated cuts',sum(x['status']=='measured' for x in cuts),'mask rows',len(masks))
if __name__=='__main__':main()

