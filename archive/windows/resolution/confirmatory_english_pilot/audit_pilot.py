
import collections as C,json,pathlib as P,re,urllib.request as U,itertools as I
root=P.Path(__file__).resolve().parent
d=json.loads((root/'pilot_deck.json').read_text())
W=C.defaultdict(list); bodytokens={}
for x in d:
 if x['stage']!='core':continue
 p=x['prompt']
 scope=re.search(r'The reporting procedure (?:describes|applies only)[^.]+\.',p)[0]
 cue=re.search(r'(?:The [^.]+ above|Use the separately listed [^.]+ when asked)\. (?=What is|What value)',p)
 if not cue:
  cue=re.search(r'(?:The [^.]+(?:record above| in the [^.]+ above)|Use the separately listed [^.]+ when asked)\. (?=What is|What value)',p)
 assert cue,(x['id'],p)
 cue=cue[0].strip()
 World=p.replace(scope,'{S}',1).replace(cue,'{C}',1)
 W[x['family'],x['world'],x['task']].append(World)
 if x['task']=='official':
  active=re.search(r'Protocol ([A-Z][a-z]+) is active\.',p)
  if not active: gold='unknown';assert 'No protocol is active.' in p
  else:
   source=re.search(r'Protocol '+active[1]+r' licenses the ([a-z ]+)[;. ]*(?:protocol|To report|The instruments|$)',p,re.I)
   src=re.search(r'protocol '+active[1]+r' licenses the (.+?)[;.]',p,re.I)[1]
   gold=re.search(r'The '+re.escape(src)+r' reads ([0-9]+)',p)[1]
 elif x['task']=='ledger':gold=re.search(r' gives ([0-9]+)',p)[1]
 else:gold=re.search(r' lists the [a-z ]+ as ([0-9]+)',p)[1]
 assert gold==x['gold'],(x['id'],gold,x['gold'])
 bodytokens[x['family'],x['scope'],x['cue']]=(scope,cue)
assert len(W)==144 and all(len(v)==6 and len(set(v))==1 for v in W.values())
from functools import lru_cache
import subprocess, shutil
@lru_cache
def tok(s):
 exe=shutil.which('llama-tokenize'); assert exe
 args=[exe,'-m',str(root.parent/'Qwen3-4B-Q4_K_M.gguf'),'-p',' '+s,'--show-count']
 r=subprocess.check_output(args,stderr=subprocess.STDOUT,timeout=15).decode(errors='replace')
 return int(re.search(r'Total number of tokens: ([0-9]+)',r)[1])
out={'core_gold_from_rendered_text':864,'matched_world_query_groups':len(W),'six_arms_only_change_locked_slots':True}
try:
 out['slot_tokens']={str(k):[tok(values[0]),tok(values[1])] for k,values in bodytokens.items()}
except OSError as e: out['slot_tokens_status']='server unavailable during audit: '+str(e)
(root/'pilot_design_audit.json').write_text(json.dumps(out,indent=2))
print(out)

