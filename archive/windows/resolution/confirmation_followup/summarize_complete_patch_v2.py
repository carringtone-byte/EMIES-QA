from pathlib import Path
import json,re,statistics
p=Path("patch_v2")
def stage(f):
 n=f.name
 if "smoke" in n or "screen" in n:return "engineering"
 if "embedding_path" in n:return "path_comparison"
 if "crossworld_validate" in n:return "recipient_validation"
 if "crossworld_fit" in n:return "same_world_selection_for_recipient_test"
 return "locked_cue_battery"
def group(records):
 out={}
 for k in ("en","sw"):
  q=[r for r in records if r.get("lang",r['id'][:2])==k]
  blocks={}
  for seg in ("development","heldout"):
   stems=[r for r in q if r.get("split",("development" if re.match(r'^(en|sw):?[01]',r["id"]) else "heldout"))==seg]
   matched=[r for r in stems if r["status"]=="measured" and r["id"]!="en:3:01:0:0:ledger"]
   stats={}
   algs=sorted({m for r in matched for m in r.get("finalists",{})})
   for alg in algs:
    key="local_gradient"
    equal=[r for r in matched if alg in r.get("finalists",{}) and key in r["finalists"]]
    if not equal:continue
    deltas=[r["finalists"][alg]["error"]-r["finalists"][key]["error"] for r in equal]
    behavioral=[r for r in equal if r.get("generation",{}).get("identity_controls_pass") and r["generation"]["endpoint"][0]!=r["generation"]["endpoint"][1]]
    stats[alg]={"n_paired":len(equal),"mean_signed_mae_difference_vs_local":statistics.mean(deltas),
                "median_signed_mae_difference_vs_local":statistics.median(deltas),
                "wins_vs_local":sum(v<-1e-6 for v in deltas),
                "relevant_distinct_generation_pairs":len(behavioral),
                "bidirectional_generated_prompt_full_matches":sum(r["finalists"][alg].get("complete_outputs")==r["generation"]["full_prompt"] for r in behavioral)}
   blocks[seg]=dict(total=len(stems),measured=len(matched),statuses={s:sum(r["status"]==s for r in stems) for s in sorted({r["status"] for r in stems})},paired=stats)
  out[k]=blocks
 return out
report={}
for f in sorted(p.glob("*.jsonl")):
 raw=f.read_bytes()
 if not raw or not raw.endswith(b"\n"):continue
 rec=[json.loads(row) for row in raw.splitlines()]
 assert len(rec)==len({r["id"] for r in rec})
 report[f.name]={"stage":stage(f),"recorded":len(rec),"language":group(rec)}
Path("patch_v2/verifiable_progress.json").write_text(json.dumps(report,indent=2),encoding="utf8")
for k,v in report.items():print(k,v["stage"],v["recorded"])
