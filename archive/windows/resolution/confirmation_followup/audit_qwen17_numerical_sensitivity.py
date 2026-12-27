"""Paired numerical sensitivity report; estimates never rescaled to force closure."""
import json, sys
from pathlib import Path
from statistics import mean
p=Path(sys.argv[1])
f=sorted(p.glob("Qwen3-1.7B-native.m*.cuda.fp16*.jsonl"))
runs={}
for path in f:
    rows=[json.loads(s) for s in path.read_text(encoding="utf8").splitlines()]
    runs[path.name]={x["id"]:x for x in rows if x["status"]=="measured"}
rows=[]
if runs:
    common=set.intersection(*(set(r) for r in runs.values()))
    for id in sorted(common):
        rs={f:r[id] for f,r in runs.items()}
        base=next(iter(rs.values()));out={"id":id,"endpoint":base["endpoint"],"methods":{}}
        for f,r in rs.items():
            if r["positions"]!=base["positions"] or r["labels"]!=base["labels"]:raise ValueError("Incommensurate match: "+id)
            cut=r["selected_cut_results"]
            keys=sorted(cut,key=int)
            err=[float(cut[k]["credit_defect"]) for k in keys]
            out["methods"][f]={"residuals":err,"endpoint_delta":r["endpoint"],
                "mean_abs_defect":mean(map(abs,err)), "max_abs_defect":max(map(abs,err)),
                "top3_midcut":cut[keys[len(keys)//2]]["top"]["signed"]}
        rows.append(out)
(p/"qwen17_numeric_sensitivity.json").write_text(json.dumps(rows,indent=2),encoding="utf8")
print(json.dumps(rows,indent=2))
