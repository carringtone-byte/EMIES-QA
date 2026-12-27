"""Token-only audit of the locked cue contrast and a prospective whitespace control."""
import json,sys,collections
from pathlib import Path
from tokenizers import Tokenizer
p=Path('kisw_fresh_digit_deck.json')
d={x['id']:x for x in json.loads(p.read_text(encoding='utf8'))}
out={}
for model in map(Path,sys.argv[1:]):
 t=Tokenizer.from_file(str(model/'tokenizer.json'))
 report={}
 for lang in ('en','sw'):
  for fam in range(4):
   for world in ('01','11'):
    a,b=[d[f'{lang}:{fam}:{world}:0:{x}:ledger'] for x in range(2)]
    text=[x['prompt'] for x in (a,b)]
    norm=[' '.join(s.split()) for s in text]
    raw_ids=[t.encode(x,add_special_tokens=False).ids for x in text]
    norm_ids=[t.encode(x,add_special_tokens=False).ids for x in norm]
    ws_ids=[t.encode(x,add_special_tokens=False).ids for x in [text[0],norm[0]]]
    report[a['id']]=dict(locked_lengths=[len(ids) for ids in raw_ids],
      whitespace_normalized_lengths=[len(ids) for ids in norm_ids],
      whitespace_only_edit_lengths=[len(ids) for ids in ws_ids],
      whitespace_edit_applies=norm[0]!=text[0])
 out[model.name]=report
for model,rows in out.items():
 print(model,[(lang,method,sum(v[method][0]==v[method][1] for r,v in rows.items() if r.startswith(lang))) for lang in ('en','sw') for method in ('locked_lengths','whitespace_normalized_lengths')])
Path('signed_whitespace_alignment_screen.json').write_text(json.dumps(out,indent=2),encoding='utf8')
