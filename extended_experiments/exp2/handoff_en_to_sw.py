from pathlib import Path
from datetime import datetime, timezone
import subprocess, sys, time
p=Path(__file__).resolve().parent
log=p/'english_only'/'launcher_attempt1.log'
streams=p/'english_only'/'runs'
deadline=datetime.fromisoformat('2026-12-28T04:15:00+03:00')
models=['Qwen3-4B','Tiny-Aya-Global','AfriqueQwen3_5-4B-Instruct-v2']
while datetime.now(timezone.utc)<deadline:
    if log.exists() and 'ENGLISH-ONLY INFERENCE COMPLETE.' in log.read_text(encoding='utf8',errors='replace'):
        counts=[sum(1 for l in (streams/f'{model}.en.all.both.jsonl').open('rb') if l.endswith(b'\n')) for model in models]
        if counts != [28680]*3: raise RuntimeError(f'EN completion log / exact counts disagreement: {counts}')
        used=subprocess.check_output(['nvidia-smi','--query-gpu=memory.used','--format=csv,noheader,nounits'],text=True).strip().splitlines()
        if len(used)==1 and int(used[0])<500:
            if datetime.now(timezone.utc)>=deadline: break
            print('English complete; exclusive GPU idle; authorized SW draft handoff',datetime.now().isoformat(),counts,flush=True)
            subprocess.run([sys.executable,'-u',str(p/'sw_budget.py'),'--run','--gpu-handoff-confirmed','--max-minutes','60','--deadline','2026-12-28T04:15:00+03:00'],check=True)
            print('SW handoff worker finished',datetime.now().isoformat(),flush=True)
            break
    time.sleep(10)
else: print('SW handoff timed out; no model launched',flush=True)

