"""Pure tokenizer audit for original/control/crossover contrasts in exact renderer.
No model inference or behavior-based selection. Pass official pinned tokenizer.json.
"""
import argparse,json,re,hashlib,collections
from pathlib import Path
from tokenizers import Tokenizer
EX={'sw':'Mfano 1. Kipima A kilionyesha 21. Kipima B kilionyesha 57. Kipima A kilionyesha nini? Jibu: 21.\nMfano 2. Uzito rasmi haujulikani. Uzito rasmi ni upi? Jibu: 0.\nSasa jibu swali lifuatalo:\n','en':'Example 1. Gauge A showed 21. Gauge B showed 57. What did gauge A show? Answer: 21.\nExample 2. The official weight is unknown. What is the official weight? Answer: 0.\nNow answer the following question:\n'}
def prep(row,t):
 before=row['body_before_cue'];cue=row['cue'];after=row['body_after_cue'];lang=row['language']
 if 'spaces' in row:cue=cue.rstrip()+' '*row['spaces'];after=after.lstrip()
 body=row['prompt'];p=row['rendered'];assert body==before+cue+after
 assert hashlib.sha256(p.encode()).hexdigest()==row['render_sha']
 z=t.encode(p,add_special_tokens=False);assert len(z.ids)==row['tokens']
 i=before.index('Itifaki Aster inaruhusu') if lang=='sw' else before.index('Protocol Aster licenses')
 q=len(before)+len(cue);pat=r'(?:Itifaki (?:Aster|Flint) inatumika|Hakuna itifaki inayotumika)\.' if lang=='sw' else r'(?:Protocol (?:Aster|Flint) is active|Neither protocol is active)\.'
 hits=list(re.finditer(pat,before));spans=dict(evidence_base=(0,i),instruction_all=(i,q),cue=(len(before),q),question=(q,len(body)))
 if hits:spans['active']=(hits[-1].start(),hits[-1].end())
 off=p.index(body,p.index(EX[lang])+len(EX[lang]));rg={k:[j for j,(a,b) in enumerate(z.offsets) if a<off+y and b>off+x and b>a] for k,(x,y) in spans.items()}
 active=set(rg.get('active',[]));rg.update(evidence=sorted(set(rg['evidence_base'])|active),instruction=sorted(set(rg['instruction_all'])-active),final=[len(z.ids)-1])
 return z,rg
def main():
 p=argparse.ArgumentParser();p.add_argument('--tokenizer',required=True);p.add_argument('--deck',required=True);p.add_argument('--crossover',action='store_true');p.add_argument('--output',required=True);args=p.parse_args()
 t=Tokenizer.from_file(args.tokenizer);raw=json.loads(Path(args.deck).read_text(encoding='utf8'));by={x['id']:x for x in raw}
 rows=[x for x in raw if x['task']=='ledger' and x['language']=='sw']
 contrasts=[('original_none','original_mention',None,None),('original_none','neutral_paraphrase',None,None),('generic_label','existing_numeric',None,None)] if not args.crossover else [('original_none','original_mention',1,1),('original_none','original_mention',2,2),('original_none','original_none',2,1),('original_mention','original_mention',2,1),('neutral_paraphrase','neutral_paraphrase',2,1)]
 pairs=[]
 for c,d,s1,s2 in contrasts:
  for a in rows:
   if a['arm']!=c or a.get('spaces')!=s1:continue
   k=a['id'].replace(c,d)
   if s1 is not None:k=k.replace('spaces'+str(s1),'spaces'+str(s2))
   b=by[k];x,rx=prep(a,t);y,ry=prep(b,t);delta=[i for i,(m,n) in enumerate(zip(x.ids,y.ids)) if m!=n]
   eq=len(x.ids)==len(y.ids);reg_eq=rx==ry
   strict=eq and reg_eq and set(delta)<=set(rx['cue'])
   pairs.append(dict(contrast=[c,d,s1,s2],id_a=a['id'],id_b=b['id'],lengths=[len(x.ids),len(y.ids)],same_length=eq,regions_equal=reg_eq,changed=delta,strict_alignment=strict,regions_a=rx,regions_b=ry,family=a['family'],world=a['world']))
 sums=[]
 for c,d,s1,s2 in contrasts:
  q=[x for x in pairs if x['contrast']==[c,d,s1,s2]]
  sums.append(dict(contrast=[c,d,s1,s2],n=len(q),same_length=sum(x['same_length'] for x in q),strict=sum(x['strict_alignment'] for x in q),strict_families=sorted({x['family'] for x in q if x['strict_alignment']})))
 out=dict(tokenizer_sha256=hashlib.sha256(Path(args.tokenizer).read_bytes()).hexdigest(),deck_sha256=hashlib.sha256(Path(args.deck).read_bytes()).hexdigest(),summary=sums,pairs=pairs)
 Path(args.output).write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(sums,ensure_ascii=False))
if __name__=='__main__':main()

