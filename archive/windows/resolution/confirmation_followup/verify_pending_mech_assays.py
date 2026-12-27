"""Validate locked Aya and whole-answer files, and export only completed data."""
from pathlib import Path
import json, re, hashlib, sys, zipfile
from collections import Counter
a=Path("signed_panel_aya_serial_resume/Tiny-Aya-Global-native.m8.cpu.fp32.eps0.002.jsonl")
p=Path("signed_panel_results")
expected={f"{l}:{f}:{w}:0:0:ledger" for l in ("en","sw") for f in range(4) for w in ("01","11")}
def read(path, ids):
    if not path.exists(): return [], None
    b=path.read_bytes()
    if b and not b.endswith(b"\n"): raise ValueError(f"Write still in progress: {path}")
    rows=[json.loads(line) for line in b.splitlines()]
    index={x["id"] for x in rows}
    assert len(rows)==len(index) and index<=ids
    if len(index)<len(ids): print("Pending:",path,len(index),"of",len(ids));return rows,None
    return rows,b
rows,raw=read(a,expected)
res={}
entries={}
if raw is not None:
    measured=[r for r in rows if r["status"]=="measured"]
    cuts=[(r["endpoint"],c) for r in measured for c in r["selected_cut_results"].values()]
    res["Tiny-Aya"]={"adjudicated":len(rows),"measured":len(measured),
        "status":dict(Counter((r["status"] for r in rows))),
        "cutControls":[sum(c["full_and_no_op_verified"] for _,c in cuts),len(cuts)],
        "maximum_absolute_closure_defect":max(abs(c["credit_defect"]) for _,c in cuts),
        "n_defects_greater_than_absolute_endpoint":sum(abs(c["credit_defect"])>abs(v) for v,c in cuts),
        "native_outputs":{r["id"]:[r["gold"],*r["native"]] for r in measured}}
    entries["signed_panel_results/"+a.name]=raw
    entries["signed_panel_results/"+a.with_suffix(".meta.json").name]=a.with_suffix(".meta.json").read_bytes()
ggids={f"{l}{f}{w}" for l in ("en","sw") for f in (2,3) for w in ("01","11")}
for m in ("Qwen3-4B","AfriqueQwen3_5-4B-Instruct-v2"):
    f=p/f"{m}.gguf-whole-answer-heldout.jsonl"
    rr,raw=read(f,ggids)
    if raw is None:continue
    ep=[r for r in rr if r["status"]=="measured"]
    if any("generated_endpoint" not in r for r in ep):raise ValueError(f"Missing raw endpoints on {m}")
    res[m]={"adjudicated":len(rr),"measured":len(ep),
            "status":dict(Counter(r["status"] for r in rr)),
            "full_identity_controls":[sum(r["full_identity_pass"] for r in ep),len(ep)]}
    entries["signed_panel_results/"+f.name]=raw
if entries:
    out=Path(sys.argv[1]) if len(sys.argv)>1 else Path("Paper_III_Final_Native_Windows_Rows.zip")
    entries["verified_status.json"]=(json.dumps(res,indent=2)+"\n").encode()
    manifest={k:hashlib.sha256(b).hexdigest() for k,b in sorted(entries.items())}
    with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
        for k,b in entries.items():z.writestr(k,b)
        z.writestr("SHA256.json",json.dumps(manifest,indent=2)+"\n")
    with zipfile.ZipFile(out) as z:assert z.testzip() is None
    print(json.dumps(res,indent=2));print(out.resolve(),hashlib.sha256(out.read_bytes()).hexdigest())
