"""Audit native signed rollout pair coverage without outcome-based exclusion."""
import argparse, json, statistics
from pathlib import Path
from collections import Counter, defaultdict

METHODS = ("signed","linear","norm","rollout","random","query_only")
def stats(seq):
    return dict(n=len(seq),mean=statistics.mean(seq),median=statistics.median(seq),
                min=min(seq),max=max(seq)) if seq else {"n":0}
def analyze(rows):
    ids=[r["id"] for r in rows]
    if len(set(ids))!=len(ids): raise ValueError("Repeated frozen pair")
    by={}
    for lang in ("en","sw"):
        for split in ("development","heldout"):
            rr=[x for x in rows if x["lang"]==lang and x["split"]==split]
            ss=dict(intended=4, adjudicated=len(rr), statuses=dict(Counter(x["status"] for x in rr)))
            if len(rr)>4: raise ValueError("Locked panel exceeded")
            selected=[x for x in rr if x["status"]=="measured"]
            ss["native_strict_pairs"] = dict(Counter("".join("1" if a.strip()==x["gold"] else "0"
                      for a in x["native"]) for x in selected))
            ss["native_digit_only_or_period_pairs"] = dict(Counter("".join("1" if a.strip().removesuffix(".")==x["gold"] else "0"
                      for a in x["native"]) for x in selected))
            ss["endpoint_change"] = stats([x["endpoint"] for x in selected])
            cut_rows=defaultdict(list)
            for x in selected:
                for cut,c in x["selected_cut_results"].items():
                    cut_rows[cut].append((x,c))
            if cut_rows:
                order=sorted(cut_rows,key=int)
                ss["controls"]={"passed":sum(c["full_and_no_op_verified"] for pairs in cut_rows.values() for _,c in pairs),
                    "total":sum(len(pairs) for pairs in cut_rows.values())}
                ss["cuts"]={}
                for cut in order:
                    cells=cut_rows[cut]
                    good=[(x,c) for x,c in cells if c["full_and_no_op_verified"]]
                    report={"rows":len(cells),"valid_controls":len(good),
                       "closure_absolute":stats([abs(c["credit_defect"]) for x,c in good]),
                       "closure_within_tolerance":sum(abs(c["credit_defect"])<=0.05+0.1*abs(x["endpoint"])
                           for x,c in good), "methods":{}}
                    def err(delta,replay):
                        f,r=replay
                        return (abs(f-delta)+abs(r+delta))/2
                    for m in METHODS:
                        common=[(x,c) for x,c in good if "signed" in c["replay"] and m in c["replay"]]
                        paired=[(err(x["endpoint"],c["replay"]["signed"]),err(x["endpoint"],c["replay"][m])) for x,c in common]
                        report["methods"][m]={"raw_replay_mae":stats([b for a,b in paired]),
                           "signed_minus_comparator_mae":stats([a-b for a,b in paired]),
                           "signed_wins":sum(a+1e-6<b for a,b in paired),
                           "signed_ties":sum(abs(a-b)<=1e-6 for a,b in paired)}
                    ss["cuts"][cut]=report
            by[lang+"_"+split]=ss
    return by
def main():
    p=argparse.ArgumentParser()
    p.add_argument("directory",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args()
    ans={}
    for f in sorted(a.directory.glob("*.jsonl")):
        if ".gguf-" in f.name or "valuecontrol" in f.name or f.stat().st_size==0: continue
        rows=[json.loads(s) for s in f.read_text(encoding="utf8").splitlines()]
        ans[f.stem]=analyze(rows)
    a.output.write_text(json.dumps(ans,indent=2),encoding="utf8")
if __name__=="__main__":main()
