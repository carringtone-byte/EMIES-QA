"""Prospective alignment bridge: choose wording using token lengths only, never model outputs."""
import argparse,hashlib,itertools,json,re
from pathlib import Path
from tokenizers import Tokenizer
p=argparse.ArgumentParser();p.add_argument('tokenizers',nargs='+',type=Path);o=p.parse_args()
src=Path('kisw_fresh_digit_deck.json')
d=json.loads(src.read_text(encoding='utf8')); by={r['id']:r for r in d}
toks={f.parent.name:Tokenizer.from_file(str(f)) for f in o.tokenizers}
spans={
'en':('The site bulletin also contains a separate fact.',('visitor count','sack count','worker count','tool count')),
'sw':('Taarifa ya eneo pia ina habari nyingine.',('idadi ya wageni','idadi ya magunia','idadi ya wafanyakazi','idadi ya zana'))}
frames={'en':('The site bulletin also lists {}.','The site bulletin also records {}.','The site bulletin also gives {}.','The site bulletin includes {}.'),
'sw':('Taarifa ya eneo pia ina {}.','Taarifa ya eneo pia inataja {}.','Taarifa ya eneo pia inaonyesha {}.','Taarifa ya eneo pia inatoa {}.')}
neutral={'en':('another fact','a separate fact','an additional fact','one additional fact','another piece of information','a separate entry','another recorded detail','this separate information','a separate piece of information','another factual detail','one other entry','a different entry','a different factual entry','an unrelated fact','another numerical entry','a separate numerical entry'),
'sw':('habari nyingine','taarifa nyingine','kipengele kingine','maelezo mengine','taarifa tofauti','habari tofauti','maelezo zaidi','kipengele tofauti','taarifa ya ziada','habari ya ziada','maelezo ya ziada','taarifa ya pekee','habari ya aina nyingine','maelezo mengine tofauti','taarifa nyingine tofauti','habari nyingine tofauti')}
out=[];search={}
def encoded(t,s):return t.encode(s,add_special_tokens=False)
for lang in ('en','sw'):
 for fam in range(4):
  base_marker,names=spans[lang];name=('the ' if lang=='en' else '')+names[fam]
  r=by[f'{lang}:{fam}:01:0:0:ledger']
  pre,post=r['prompt'].split(base_marker); post=' '+post.lstrip()
  scored=[]
  for idx,(f,n) in enumerate(itertools.product(frames[lang],neutral[lang])):
   a,b=f.format(n),f.format(name)
   # Both frames share the verb, punctuation and context. Require prefix and
   # suffix-token identity outside each substituted cue sentence.
   valid={}
   for k,t in toks.items():
    ea=encoded(t,pre+a+post);eb=encoded(t,pre+b+post)
    def signature(e,span):
     left=len(pre);right=left+len(span)
     return ([tok for tok,(x,y) in zip(e.ids,e.offsets) if y<=left],
             [tok for tok,(x,y) in zip(e.ids,e.offsets) if x>=right])
    sa=signature(ea,a);sb=signature(eb,b)
    valid[k]=(len(ea.ids)==len(eb.ids) and sa==sb)
   scored.append((sum(valid.values()),idx,a,b,valid))
  rank=sorted(scored,key=lambda z:(-z[0],z[1])); search[f'{lang}:{fam}']=rank[:3]
  gain,idx,a,b,valid=rank[0]
  for world in ('01','11'):
   r0=by[f'{lang}:{fam}:{world}:0:0:ledger'];r1=by[f'{lang}:{fam}:{world}:0:1:ledger']
   pp,tail=r0['prompt'].split(base_marker)
   out.append({'id':r0['id']+':matchedlex','other_id':r1['id']+':matchedlex','base':pp+a+' '+tail.lstrip(),'donor':pp+b+' '+tail.lstrip(),
   'lang':lang,'family':fam,'world':world,'split':'development' if fam<2 else 'heldout','gold':r0['key'],'rival':by[f'{lang}:{fam}:{world}:0:0:official']['key'],'preflight':valid})
result={'design':'Secondary token-alignment bridge, not the original contrast; frozen selection uses tokenizer only; no human Kiswahili validation. Identical cue frame with specific field name versus a general fact phrase. Readout still requires native-template tokenization and qualification.',
'base_deck_sha':hashlib.sha256(src.read_bytes()).hexdigest(),'tokenizer_sha':{x.parent.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in o.tokenizers},'rank_preview':search,'pairs':out}
Path('signed_alignment_bridge_draft.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print([(k,v[0][0],v[0][2:4]) for k,v in search.items()])
