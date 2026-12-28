from pathlib import Path
import json,hashlib,zipfile
p=Path(__file__).parent
files=['run_exp3_12h_budget.py','resident_suffix_rank_budget.py','test_exp3_12h_budget.py','test_resident_suffix_budget.py','audit_budget_alignment.py','budget_fixture_result.json','resident_suffix_fixture_result.json','budget_alignment_audit.json','EXP3_12H_BUDGET_AMENDMENT.md','benchmark_native_offload.py','native_runner.py','run_exp3_optimized.py','run_exp3_crossover_parity.py','batch_hybrid_scores.py','batch_memo_generation.py','native_padded_increment.py','partial_suffix_prefix.py','quant_reference.json']
for f in files:assert (p/f).is_file()
manifest={f:hashlib.sha256((p/f).read_bytes()).hexdigest() for f in files}
out=p/'Exp3_12H_Budget_Amendment_Source.zip'
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=8) as z:
 for f in files:z.write(p/f,arcname=f)
 z.writestr('SHA256_MANIFEST.json',json.dumps(manifest,indent=2))
with zipfile.ZipFile(out) as z:assert z.testzip() is None
print(out, out.stat().st_size, len(files), hashlib.sha256(out.read_bytes()).hexdigest())
