from pathlib import Path
import json
p=Path("signed_panel_results")
for model in ("Qwen3-4B","AfriqueQwen3_5-4B-Instruct-v2"):
 src=Path("gguf_replay_fixtures")/model
 manifest={line.split()[0]:line for line in (src/"pairs.tsv").read_text().splitlines()}
 rows={}
 for suffix in ("midcut","midcut-tail"):
  for raw in (p/f"{model}.gguf-{suffix}.jsonl").read_bytes().splitlines():
   line=raw.lstrip(b"\x00")
   if not line.strip(): continue
   assert b"\x00" not in line
   r=json.loads(line)
   assert r["id"] in manifest and r["id"] not in rows
   rows[r["id"]]=r
 print(model,len(rows),[k for k in manifest if k not in rows],flush=True)
 (p/f"{model}.gguf-midcut-recovered.jsonl").write_text("".join(json.dumps(rows[k])+"\n" for k in manifest if k in rows),encoding="utf8")
 fix=Path("gguf_replay_fixtures_repairs")/model
 fix.mkdir(exist_ok=True,parents=True)
 (fix/"pairs.tsv").write_text("".join(v+"\n" for k,v in manifest.items() if k not in rows),encoding="utf8")
 for k in manifest:
  if k not in rows:
   for i in (0,1):
    n=f"{k}-{i}.txt"
    (fix/n).write_bytes((src/n).read_bytes())
