import pathlib,json,time
from datetime import datetime
from run import D,MODELS,deck_check
deck,m=deck_check(True);O=D/'english_only';R=O/'runs';p=O/'launcher.pid'
rows=[]
for model in MODELS:
    tag=model.replace('.','_');path=R/f'{tag}.en.all.both.jsonl'
    n=0
    if path.exists():
        with path.open('rb') as f:
            for line in f:
                if line.endswith(b'\n'):n+=1
    rows.append(dict(model=model,completed_completions=n,expected_completions=len(deck)*6,percent=round(100*n/(len(deck)*6),2),latest_write=datetime.fromtimestamp(path.stat().st_mtime).isoformat() if path.exists() else None))
print(json.dumps(dict(freeze_sha256=m['sha256'],pid=p.read_text(encoding='utf-8-sig').strip() if p.exists() else None,rows=rows,total_done=sum(r['completed_completions'] for r in rows),total_expected=sum(r['expected_completions'] for r in rows)),indent=2))

