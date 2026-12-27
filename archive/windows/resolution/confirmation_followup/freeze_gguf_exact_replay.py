from pathlib import Path
import hashlib,json,csv
D=Path('gguf_replay_fixtures');D.mkdir(exist_ok=True)
src=Path('run_primary_model_panel.py').read_text()
exec(src[src.index('EX={'):src.index('def render(')])
by={r['id']:r for r in json.loads(Path('kisw_fresh_digit_deck.json').read_text(encoding='utf8'))}
for m in ('Qwen3-4B','AfriqueQwen3_5-4B-Instruct-v2'):
 raw={r['id']:r for r in map(json.loads,Path('primary_model_panel',m+'.primary.jsonl').read_text(encoding='utf8').splitlines())}
 folder=D/m;folder.mkdir(exist_ok=True)
 with (folder/'pairs.tsv').open('w',encoding='utf8',newline='') as f:
  z=csv.writer(f,delimiter='\t',lineterminator='\n')
  for phase in (0,1):
   for lg in ('en','sw'):
    for fam in ([0,1] if phase==0 else [2,3]):
     for w in ('01','11'):
      root=f'{lg}:{fam}:{w}:0:'
      rows=[by[root+str(i)+':ledger'] for i in [0,1]]
      gold=rows[0]['key']; rival=by[root+'0:official']['key']
      assert gold!=rival and rival!='0'
      for i,x in enumerate(rows):
       prompt='<|im_start|>user\n'+EX[lg]+x['prompt']+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'+('Answer: ' if lg=='en' else 'Jibu: ')
       b=prompt.encode('utf8')
       assert hashlib.sha256(b).hexdigest()==raw[x['id']]['render_sha']
       (folder/f'{lg}{fam}{w}-{i}.txt').write_bytes(b)
      z.writerow([f'{lg}{fam}{w}',lg,fam,w,gold,rival,raw[rows[0]['id']]['prompt_tokens'],raw[rows[1]['id']]['prompt_tokens']])
