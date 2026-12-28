from pathlib import Path
from datetime import datetime, timezone
import subprocess, sys, time, json, psutil
p=Path(__file__).resolve().parent
sw=p.parent/'exp2'/'sw_qwen_budget'
status=sw/'runs'/'Qwen3-4B.sw.budget.both.status.json'
handoff=sw/'handoff.log'
deadline=datetime.fromisoformat('2026-12-28T04:25:00+03:00')
while datetime.now(timezone.utc)<deadline:
    if status.exists() and handoff.exists() and 'SW handoff worker finished' in handoff.read_text(encoding='utf8',errors='replace'):
        s=json.loads(status.read_text(encoding='utf8'))
        if s['approval_status']!='OWNER_AUTHORIZED_DRAFT_UNVALIDATED':raise RuntimeError('Unexpected SW provenance')
        f=sw/'runs'/'Qwen3-4B.sw.budget.both.jsonl'
        count=sum(1 for l in f.open('rb') if l.endswith(b'\n'))
        if count!=s['done'] or not 0<count<=20040: raise RuntimeError('SW status/raw count mismatch')
        used=subprocess.check_output(['nvidia-smi','--query-gpu=memory.free,memory.used','--format=csv,noheader,nounits'],text=True).strip().splitlines()
        free,used_now=map(int,used[0].split(',')) if len(used)==1 else (0,10000)
        ram=psutil.virtual_memory().available / 2**30
        if free>=5120 and used_now<500 and ram>=12:
            if (p/'native_12h_budget'/'controller.jsonl').exists():raise RuntimeError('E3 already launched; no duplicate')
            print('E2 release verified',datetime.now().isoformat(),'SW rows',count,'GPU free MiB',free,'RAM GiB',ram,flush=True)
            cmd=[sys.executable,'-u',str(p/'run_exp3_12h_budget.py'),'--model','D:/ACME_Paper_III_Panel_Weights/qwen3_4b_native_verified','--deck','../exp1/Qwen3-4B.sw.deck.json','--quant-reference','quant_reference.json','--cross-deck','../exp1/Qwen3-4B.sw.whitespace.deck.json','--cross-raw','../exp1/Qwen3-4B.sw.whitespace.raw.jsonl','--output','native_12h_budget','--wall-minutes','255','--cpu-minutes','32','--rank-minutes','35','--end-epoch','1798432200','--gpu-window-authorized','--diagnostic-if-gate-fails']
            result=subprocess.run(cmd,cwd=p)
            print('E3 controller finished',result.returncode,datetime.now().isoformat(),flush=True)
            break
    time.sleep(10)
else: print('E3 auto-handoff timed out; check resource gates',flush=True)

