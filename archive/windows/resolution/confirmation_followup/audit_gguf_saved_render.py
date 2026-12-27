import itertools, json,hashlib
from pathlib import Path
from collections import Counter
d=Path('kisw_fresh_digit_deck.json')
src=Path('run_primary_model_panel.py').read_text()
exec(src[src.index('EX={'):src.index('def render(')])
by={x['id']:x for x in json.loads(d.read_text(encoding='utf8'))}
p=Path('primary_model_panel')
for model in ('Qwen3-4B','AfriqueQwen3_5-4B-Instruct-v2'):
 r=[json.loads(x) for x in (p/(model+'.primary.jsonl')).read_text(encoding='utf8').splitlines()]
 variants=Counter()
 for c in r:
  x=by[c['id']];body=EX[x['language']]+x['prompt'];suffix='Jibu: ' if x['language']=='sw' else 'Answer: '
  for p0 in ('<|im_start|>user\n','<|im_start|>user\n\n'):
   for sep in ('<|im_end|>\n','<|im_end|>\n\n'):
    for p1 in ('<|im_start|>assistant\n','<|im_start|>assistant\n\n'):
     for think in ('','<think>\n\n</think>\n\n','<think>\n</think>\n\n','<think>\n\n</think>\n','<think>\n','<think>\n</think>\n'):
      q=p0+body+sep+p1+think+suffix
      if hashlib.sha256(q.encode()).hexdigest()==c['render_sha']: variants[(p0,sep,p1,think)]+=1
 print(model,variants.most_common(5))
