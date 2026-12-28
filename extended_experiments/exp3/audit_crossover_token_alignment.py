from pathlib import Path
import json,re
from tokenizers import Tokenizer
r=Path.home()/'Documents/GitHub/ACME-Paper-III/reviewer_followup_20261227'
t=Tokenizer.from_file(str(Path.home()/'Documents/GitHub/research_workspace/research/qwen_scope_win/models/qwen3_17/tokenizer.json'))
deck=json.loads((r/'exp1/Qwen3-4B.sw.whitespace.deck.json').read_text(encoding='utf8'))
by={x['id']:x for x in deck}
EX='Mfano 1. Kipima A kilionyesha 21. Kipima B kilionyesha 57. Kipima A kilionyesha nini? Jibu: 21.\nMfano 2. Uzito rasmi haujulikani. Uzito rasmi ni upi? Jibu: 0.\nSasa jibu swali lifuatalo:\n'
def prep(row):
 before=row['body_before_cue'];cue=row['cue'].rstrip()+' '*row['spaces'];after=row['body_after_cue'].lstrip();body=row['prompt'];p=row['rendered'];e=t.encode(p,add_special_tokens=False)
 assert body==before+cue+after
 i=before.index('Itifaki Aster inaruhusu');q=len(before)+len(cue)
 hits=list(re.finditer(r'(?:Itifaki (?:Aster|Flint) inatumika|Hakuna itifaki inayotumika)\.',before))
 out=dict(evidence_base=(0,i),instruction_all=(i,q),cue=(len(before),q),question=(q,len(body)))
 if hits:out['active']=(hits[-1].start(),hits[-1].end())
 off=p.index(body,p.index(EX)+len(EX));rg={n:[j for j,(x,y) in enumerate(e.offsets) if x<off+b and y>off+a and y>x] for n,(a,b) in out.items()}
 a=set(rg.get('active',[]));rg['evidence']=sorted(set(rg['evidence_base'])|a);rg['instruction']=sorted(set(rg['instruction_all'])-a)
 return e,rg
pairs=[]
for c,d,s1,s2 in [('original_none','original_mention',1,1),('original_none','original_mention',2,2),('original_none','original_none',2,1),('original_mention','original_mention',2,1),('neutral_paraphrase','neutral_paraphrase',2,1)]:
 for a in deck:
  if a['task']!='ledger' or a['arm']!=c or a['spaces']!=s1:continue
  b=by[a['id'].replace(c,d).replace('spaces'+str(s1),'spaces'+str(s2))]
  e1,rg1=prep(a);e2,rg2=prep(b);delta=[i for i,(x,y) in enumerate(zip(e1.ids,e2.ids)) if x!=y];eq=rg1==rg2;diff1=sorted(set(delta)-set(rg1['cue']));diff2=sorted(set(delta)-set(rg2['cue']));equal=len(e1.ids)==len(e2.ids)
  pairs.append(dict(contrast=f'{c}/spaces{s1}→{d}/spaces{s2}',a=a['id'],b=b['id'],family=a['family'],world=a['world'],lengths=[len(e1.ids),len(e2.ids)],length_equal=equal,all_regions_equal=eq,changed=delta,noncue_changed_a=diff1,noncue_changed_b=diff2,strict=equal and eq and not diff1,regions_unequal=[k for k in rg1 if rg1[k]!=rg2[k]]))
for arm in sorted({x['contrast'] for x in pairs}):
 q=[x for x in pairs if x['contrast']==arm];print(arm,'equal',sum(x['length_equal'] for x in q),'strict',sum(x['strict'] for x in q),'strict families',sorted({x['family'] for x in q if x['strict']}))
(r/'exp3/CROSSOVER_TOKEN_AUDIT.json').write_text(json.dumps(pairs,ensure_ascii=False,indent=2),encoding='utf8')

