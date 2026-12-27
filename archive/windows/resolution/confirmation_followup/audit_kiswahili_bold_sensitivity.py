
import json,re,collections as C,pathlib
p=pathlib.Path('.')
b=json.loads((p/'bilingual_paired_summary.json').read_text(encoding='utf8'))
d=json.loads((p/'kiswahili_dev_deck.json').read_text(encoding='utf8'));r={x['id']:x for x in map(json.loads,(p/'kiswahili_native.jsonl').read_text(encoding='utf8').splitlines())}
z=C.Counter(); spells=C.Counter(); sections=C.defaultdict(C.Counter)
for x in d:
 y=r[x['id']]
 if y['stop'] not in ('eos','word'):continue
 a=y['raw'].strip().lower()
 fix=re.fullmatch(r'\*\*([0-9]+|haijulikani)\*\*\.?',a)
 raw=re.fullmatch(r'([0-9]+|haijulikani)\.?',a)
 if fix: z['new_parsed']+=1
 v=(fix or raw)
 if v:
  z['relaxed_parsed']+=1;z['relaxed_exact']+=v[1]==x['gold']
  z['relaxed_unknown']+=v[1]=='haijulikani'
  z['relaxed_inappropriate_unknown']+=v[1]=='haijulikani' and x['gold']!='haijulikani'
  sections[x['stage']+':'+x['task']].update(dict(parsed=1,exact=int(v[1]==x['gold'])))
 if not v:
  q=re.fullmatch(r'\*\*([a-z]+)\*\*\.?',a)
  if q:spells[q[1]]+=1
diag={'rule':'Post hoc: accept exact single answer wrapped in one pair of Markdown bold markers, optional final period, normal stops only. No prose extraction or spelling correction. Original strict counts unchanged.',
      'totals':dict(z),'by_query':{k:dict(v) for k,v in sections.items()},'other_bold_single_words':spells.most_common(12)}
b['sw_bold_sensitivity']=diag
(p/'bilingual_paired_summary.json').write_text(json.dumps(b,indent=2),encoding='utf8')
print(json.dumps(diag))

