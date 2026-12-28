from pathlib import Path
import json,re,hashlib
from tokenizers import Tokenizer
r=Path.home()/'Documents/GitHub/ACME-Paper-III/reviewer_followup_20261227'
t=Tokenizer.from_file(str(Path.home()/'Documents/GitHub/research_workspace/research/qwen_scope_win/models/qwen3_17/tokenizer.json'))
deck=json.loads((r/'exp1/Qwen3-4B.sw.deck.json').read_text(encoding='utf8'))
by={x['id']:x for x in deck}
EX='Mfano 1. Kipima A kilionyesha 21. Kipima B kilionyesha 57. Kipima A kilionyesha nini? Jibu: 21.\nMfano 2. Uzito rasmi haujulikani. Uzito rasmi ni upi? Jibu: 0.\nSasa jibu swali lifuatalo:\n'
def prep(row):
 before=row['body_before_cue'];cue=row['cue'];after=row['body_after_cue'];body=row['prompt'];p=row['rendered'];e=t.encode(p,add_special_tokens=False)
 i=before.index('Itifaki Aster inaruhusu');q=len(before)+len(cue)
 hits=list(re.finditer(r'(?:Itifaki (?:Aster|Flint) inatumika|Hakuna itifaki inayotumika)\.',before))
 out=dict(evidence_base=(0,i),instruction_all=(i,q),cue=(len(before),q),question=(q,len(body)))
 if hits:out['active']=(hits[-1].start(),hits[-1].end())
 off=p.index(body,p.index(EX)+len(EX));rg={n:[j for j,(x,y) in enumerate(e.offsets) if x<off+b and y>off+a and y>x] for n,(a,b) in out.items()}
 a=set(rg.get('active',[]));rg['evidence']=sorted(set(rg['evidence_base'])|a);rg['instruction']=sorted(set(rg['instruction_all'])-a)
 return e,rg
pairs=[]
for c,d in [('original_none','original_mention'),('original_none','neutral_paraphrase'),('generic_label','existing_numeric')]:
 for a in deck:
  if a['task']!='ledger' or a['arm']!=c:continue
  b=by[a['id'].replace(c,d)]
  e1,rg1=prep(a);e2,rg2=prep(b);delta=[i for i,(x,y) in enumerate(zip(e1.ids,e2.ids)) if x!=y];eq=rg1==rg2;diff1=sorted(set(delta)-set(rg1['cue']));diff2=sorted(set(delta)-set(rg2['cue']))
  equal=len(e1.ids)==len(e2.ids)
  pairs.append(dict(a=a['id'],b=b['id'],lengths=[len(e1.ids),len(e2.ids)],length_equal=equal,all_regions_equal=eq,changed=delta,noncue_changed_a=diff1,noncue_changed_b=diff2,strict=equal and eq and not diff1,regions_unequal=[k for k in rg1 if rg1[k]!=rg2[k]],changed_tokens=[(e1.tokens[i],e2.tokens[i]) for i in set(diff1+diff2) if equal],ambiguous_boundary=[i for k in ('cue','question') for i in set(rg1[k])^set(rg2[k])]))
for arm in ['original_mention','neutral_paraphrase','existing_numeric']:
 q=[x for x in pairs if arm in x['b']];print(arm,'equal',sum(x['length_equal'] for x in q),'strict',sum(x['strict'] for x in q))
 for x in q:
  if x['length_equal'] and not x['strict']:print(json.dumps(x,ensure_ascii=False))
(r/'exp3/ALIGNMENT_TOKEN_AUDIT.json').write_text(json.dumps(pairs,ensure_ascii=False,indent=2),encoding='utf8')

