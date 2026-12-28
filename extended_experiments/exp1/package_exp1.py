from pathlib import Path
import hashlib,zipfile,json
D=Path(__file__).resolve().parent;ROOT=D.parent.parent;ARCH=ROOT/'archive/windows/resolution/confirmation_followup'
out=D/'Experiment1_full_reproducibility.zip'
def package():
 files=[]
 for p in D.rglob('*'):
  if not p.is_file() or p.suffix in ('.zip','.pyc','.pid','.tmp','.err') or '__pycache__' in p.parts:continue
  # The zip is private, preserves full evidence and local run/support logs.
  files.append(p)
 files += [ARCH/'kisw_fresh_digit_deck.json',ARCH/'kisw_fresh_digit_lock.json',ARCH/'audit_signed_whitespace.py',ARCH/'signed_whitespace_alignment_screen.json']
 for tag in ('Qwen3-4B','Tiny-Aya-Global','AfriqueQwen3_5-4B-Instruct-v2'):
  for suff in ('primary.jsonl','samples.jsonl','runtime.json','scores.json'):
   p=ARCH/'primary_model_panel'/f'{tag}.{suff}'
   if p.exists():files.append(p)
 records=[]
 with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for p in sorted(set(files)):
   if not p.exists():continue
   rel=p.relative_to(ROOT).as_posix()
   with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
   records.append(f'{h}  {rel}')
   z.write(p,rel)
  z.writestr('EXPERIMENT1_SHA256SUMS.txt','\n'.join(records)+'\n')
  z.writestr('START_HERE.md',"""# Experiment 1 reproducibility
This archive contains the original frozen source deck and relevant historical reference runs; new frozen decks, all raw outputs and summary JSON/CSV; exact output-blind length-selection protocol and actual runtime/weight SHA; the explicitly post-hoc whitespace crossover; independent verification and analysis (verify_exp1.py, analyze_exp1.py, analyze_whitespace.py); and the complete report. From the extracted root, enter reviewer_followup_20261227/exp1 and run python verify_exp1.py, python analyze_exp1.py, python analyze_whitespace.py, python make_exp1_report.py under Python 3.11+. No model weights are distributed; full live generation requires the exact archived llama.cpp build and three cached model GGUFs. Local model paths in run_exp1.py can be rebased to independently acquired exact-SHA weights. No results were generated from missing rows. The original public research repository reviewer snapshot was not modified.
""")
 with zipfile.ZipFile(out) as z:
  assert z.testzip() is None
 print(out,out.stat().st_size,len(records))
if __name__=='__main__':package()

