"""Validate the full locked key by deriving answers from prompt text, not generator tables."""
from collections import Counter
from pathlib import Path
import hashlib, json, re
p=Path(__file__).resolve().parent
deck=p/'scope_route_deck.json'
meta=json.loads((p/'scope_route_frozen.json').read_text())
hash=hashlib.sha256(deck.read_bytes()).hexdigest()
assert hash==meta['deck_sha256']
rows=json.loads(deck.read_text())
counts=Counter()
for r in rows:
 prompt=r['prompt']
 ledger,qty = re.search(r'^At the [^,]+, the (.*?) records (\d+) ',prompt).groups()
 namev=dict(re.findall(r'The ([a-z ]+) read (\d+) ',prompt))
 assert len(namev)==2
 permits=dict(re.findall(r'[Pp]rotocol ([A-Z][a-z]+) assigns the ([a-z ]+)',prompt))
 assert len(permits)==2 and set(permits.values())==set(namev)
 label=re.search(r'Active protocol: ([A-Z][a-z]+)\.',prompt)
 what=prompt.rsplit('What is the ',1)[-1]
 assert len(re.findall(r'Answer with only the number or the single word unknown\.$',prompt))==1
 if 'What number is written in the ' in prompt:
  assert f'What number is written in the {ledger} for ' in prompt
  expect=qty;tag='ledger'
 elif what.startswith('official current '):
  expect=namev[permits[label[1]]] if label else 'unknown'
  named=re.search(r'For the official current result, the permitted device is the ([a-z ]+)\.',prompt)
  none='For the official current result, neither device is permitted.' in prompt
  if named:assert label and named[1]==permits[label[1]]
  if none:assert not label
  tag='routed' if named or none else 'stock'
 else:
  field,expect=re.search(r'Separately, the (.*?) is (\d+) ',prompt).groups()
  assert what.startswith(field+'?')
  tag='spectator'
 assert tag==r['task'] and expect==r['gold'],(r['id'],tag,expect,r['gold'])
 counts[tag]+=1
assert counts=={'ledger':96,'spectator':96,'routed':96,'stock':96}
(p/'scope_route_oracle_audit.json').write_text(json.dumps(dict(deck_hash=hash,checked=len(rows),by_task=counts,qualification='Computational check of explicit English prompts; not a second human author or independent inference run.'),indent=2)+'\n')
print('Text-derived oracle agrees on',len(rows),'rows.')


