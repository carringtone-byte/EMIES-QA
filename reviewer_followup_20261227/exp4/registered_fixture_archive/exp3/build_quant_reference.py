from pathlib import Path
import json
root=Path.home()/'Documents/GitHub/ACME-Paper-III'
exp=root/'reviewer_followup_20261227'
old=root/'archive/windows/resolution/confirmation_followup/primary_model_panel/Qwen3-4B.primary.jsonl'
q={x['id']:x for x in map(json.loads,old.read_text(encoding='utf-8').splitlines())}
deck=json.loads((exp/'exp1/Qwen3-4B.sw.deck.json').read_text(encoding='utf8'))
ref={}
for x in deck:
 if x['arm'] not in ('original_none','original_mention'):continue
 id=x['id']; old_id=id.replace(':original_none:',':0:0:').replace(':original_mention:',':0:1:')
 r=q[old_id]
 assert r['render_sha']==x['render_sha'],(old_id,r['render_sha'],x['render_sha'])
 ref[id]=r
assert len(ref)==144
(exp/'exp3/quant_reference.json').write_text(json.dumps(ref,ensure_ascii=False,indent=2),encoding='utf8')
print(len(ref),'exact original quant reference rows verified by render hash')

