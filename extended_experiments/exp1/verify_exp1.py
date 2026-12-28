from pathlib import Path
import json,hashlib,collections,re
D=Path(__file__).resolve().parent; ARCH=D.parent.parent/'archive/windows/resolution/confirmation_followup'
SRC=ARCH/'kisw_fresh_digit_deck.json'; source={r['id']:r for r in json.loads(SRC.read_text(encoding='utf8'))}
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def read_jsonl(p):
 with p.open(encoding='utf8') as f:
  for l in f:
   if l.endswith('\n'):yield json.loads(l)
def checkraw(rows,deck,controls):
 seen=set();pc=collections.Counter();fmt=collections.Counter()
 for r in rows:
  assert (r['id'],str(r['mode'])) not in seen
  seen.add((r['id'],str(r['mode'])))
  assert str(r['mode']) in ('greedy','17','29','43','71','101')
  d=deck.get(r['id'],controls.get(r['id']));assert d is not None
  if r['id'] in deck:assert r['render_sha']==d['render_sha']==digest(d['rendered'])
  parsed=bool(re.fullmatch('[0-9]{1,2}',r['raw'].strip())) and r['stop'] in ('eos','word')
  assert r['parsed']==parsed and r['ok']==int(parsed and r['raw'].strip()==d['key'])
  pc[str(r['mode'])]+=1;fmt[r['source']]+=1
 return dict(rows=len(rows),per_mode=pc,response_classes=fmt)
def main():
 report={}
 for dp in sorted(D.glob('*.deck.json')):
  model,lang=dp.name.removesuffix('.deck.json').rsplit('.',1)
  if lang not in ('en','sw'):continue
  deck={d['id']:d for d in json.loads(dp.read_text(encoding='utf8'))};assert len(deck)==720
  ctr={i:r for i,r in source.items() if r['language']==lang and 's' not in r};assert len(ctr)==20
  arms=collections.Counter();reference=0
  for d in deck.values():
   f,w,t=d['family'],d['world'],d['task'];old=source[f'{lang}:{f}:{w}:0:0:{t}']
   sv=d['source_values'];assert d['key']==old['key']==sv[t]
   assert len(set([*sv['readings'],sv['ledger'],sv['separate']]))==4
   assert sv['licensed']==(sv['official'] if sv['official']!='0' else None)
   assert d['prompt']==d['body_before_cue']+d['cue']+d['body_after_cue']
   b,a=d['body_before_cue'],d['body_after_cue']
   assert old['prompt'].startswith(b) and old['prompt'].endswith(a)
   assert d['prompt'] in d['rendered'];assert d['render_sha']==digest(d['rendered'])
   assert not re.search(r'[0-9]',d['cue'])
   if d['arm'].startswith('original_'):
    c=['original_none','original_mention','original_lookup'].index(d['arm'])
    assert d['prompt']==source[f'{lang}:{f}:{w}:0:{c}:{t}']['prompt'];reference+=1
   arms[d['arm']]+=1
  assert reference==216 and set(arms.values())=={72} and len(arms)==10
  rp=D/f'{model}.{lang}.raw.jsonl'; info=checkraw(list(read_jsonl(rp)),deck,ctr) if rp.exists() else dict(rows=0)
  info.update(deck_count=720,unchanged_exact_reference=216,prefix_suffix_verified=720,expected_rows=4440,complete=info['rows']==4440,deck_sha256=hashlib.file_digest(dp.open('rb'),'sha256').hexdigest())
  report[f'{model}/{lang}']=info
  if lang=='sw':
   p=D/f'{model}.sw.whitespace.deck.json'
   if p.exists():
    ws={r['id']:r for r in json.loads(p.read_text(encoding='utf8'))};assert len(ws)==432
    for d in ws.values():
     x=deck[d['parent_id']];assert d['source_values']==x['source_values'] and d['key']==x['key']
     expected=x['body_before_cue']+x['cue'].rstrip(' ')+' '*d['spaces']+x['body_after_cue'].lstrip(' ')
     assert d['prompt']==expected and d['render_sha']==digest(d['rendered'])
     assert d['exact_parent']==(d['prompt']==x['prompt'])
    assert sum(d['exact_parent'] for d in ws.values())==216
    rwp=D/f'{model}.sw.whitespace.raw.jsonl';winfo=checkraw(list(read_jsonl(rwp)),ws,{}) if rwp.exists() else dict(rows=0)
    winfo.update(deck_count=432,exact_parent_count=216,only_boundary_space_verified=432,expected_rows=2592,complete=winfo['rows']==2592,deck_sha256=hashlib.file_digest(p.open('rb'),'sha256').hexdigest())
    report[f'{model}/sw/whitespace']=winfo
 (D/'verification_report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
 print(json.dumps({k:{'rows':v['rows'],'expected':v['expected_rows'],'complete':v['complete']} for k,v in report.items()},indent=2))
 return report
if __name__=='__main__':main()

