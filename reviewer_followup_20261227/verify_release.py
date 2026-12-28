"""Validate the published evidence bundle without model weights or network access."""
from pathlib import Path
import hashlib, json, collections
D = Path(__file__).resolve().parent
def load(p): return json.loads(p.read_text(encoding="utf8"))
def count(p): 
    with p.open(encoding="utf8") as f: return sum(bool(x.strip()) for x in f)
def main():
    manifest = load(D/"SOURCE_PROVENANCE.json")
    for row in manifest["files"]:
        p = D / row["path"]
        with p.open("rb") as f:
            got = hashlib.file_digest(f, "sha256").hexdigest()
        assert got == row["published_sha256"], row["path"]
    main_rows = sum(count(p) for p in (D/"exp1").glob("*.raw.jsonl") if ".whitespace." not in p.name)
    whitespace_rows = sum(count(p) for p in (D/"exp1").glob("*.whitespace.raw.jsonl"))
    assert (main_rows, whitespace_rows) == (26640, 7776)
    en = sum(count(p) for p in (D/"exp2/english_only/runs").glob("*.jsonl"))
    sw = count(D/"exp2/sw_qwen_budget/runs/Qwen3-4B.sw.budget.both.jsonl")
    assert (en,sw) == (86040,20040)
    with (D/"exp3/native_direct_diagnostic/direct.jsonl").open(encoding="utf8") as f:
        kinds = collections.Counter(json.loads(l)["kind"] for l in f if l.strip())
    assert kinds["patch"] == 96
    gate = load(D/"exp3/native_direct_diagnostic/fp16_behavior_gate_diagnostic.json")
    assert gate["gate_pass"] is False
    for lang, n in (("EN",40),("SW",20)):
        pilot = load(D/f"exp4/Qwen4_{lang}_12h_additive_diagnostic/summary.json")
        screen = load(D/f"exp4/Qwen4_{lang}_screened_extension/summary.json")
        assert pilot["raw_rows"] == 28
        assert screen["screened"] == n and screen["raw_rows"] == 0 and not screen["selected"]
    print(f"PASS: {len(manifest['files'])} evidence files; E1 {main_rows + whitespace_rows:,}, E2 {en+sw:,} generations; E3 96 reciprocal records (failed cross-runtime gate retained); E4 56 pilot rows and 60 screened pairs, zero eligible.")
if __name__ == "__main__": main()
