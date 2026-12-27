import json,hashlib,zipfile
from pathlib import Path
root=Path.cwd(); dest=root/'Paper_III_Signed_Replay_Working_0106.zip'
files=['SIGNED_REPLAY_FOLLOWUP_LOCK.md','Paper_III_Mechanistic_Supplement_working.tex','mech_closure.pdf','mech_closure.png','plot_signed_numerical_sensitivity.py','signed_panel_replay.py','audit_signed_native_panel.py','audit_qwen17_numerical_sensitivity.py','recover_gguf_tail_rows.py','summarize_gguf_patch_recovered.py','run_gguf_missing_rows_only.ps1','run_aya_after_quant_serial.ps1','run_gguf_whole_answer_after_aya.ps1','gguf_exact_cue_patch.cpp','gguf_grouped_signed_replay.cpp','gguf_exact_cue_decode_probe.cpp','build_gguf_complete_decode_probe.py','gguf_label_boundary_audit.cpp','run_gguf_grouped_signed_replay.ps1','signed_aya_suffix.py','kisw_fresh_digit_deck.json']
files=list(map(Path,files))
for p in ('signed_panel_results','gguf_replay_fixtures','gguf_replay_fixtures_repairs'):
 files += sorted(f for f in Path(p).rglob('*') if f.is_file() and f.stat().st_size>0)
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
 manifest={}
 for p in files:
  b=p.read_bytes();z.writestr(p.as_posix(),b)
  manifest[p.as_posix()]={'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
 z.writestr('MANIFEST.json',json.dumps(manifest,indent=2)+'\n')
with zipfile.ZipFile(dest) as z: assert z.testzip() is None
print(dest,len(manifest),hashlib.sha256(dest.read_bytes()).hexdigest())
