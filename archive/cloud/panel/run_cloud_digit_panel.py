from pathlib import Path
import json,sys,time,re,copy,hashlib,collections,os,ast
import torch
D=Path(__file__).resolve().parent
ROOT=D.parent/'q2_general'
DATA=D/'data'
SEEDS=[17,29,43,71,101]
MODES=['greedy']+SEEDS
SPECS={
 'KW5':('kw5','regnant-io/kw5-230M-instruct','2a94a5fece6640e6527a807af4d3dc7f01abe880'),
 'MORENA':('morena','vamboai/morena-1.5b-instruct','b9bebd76c5725e570d6186ba400eff87f3a2382b'),
 'Crane':('crane_sw','CraneAILabs/swahili-gemma-1b',None),
}
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def dump(p,x):
 t=p.with_suffix(p.suffix+'.tmp')
 t.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
 t.replace(p)
FILE=DATA/'kisw_fresh_digit_deck.json'
deck=json.loads(FILE.read_text())
assert sha(FILE)==json.loads((DATA/'kisw_fresh_digit_lock.json').read_text())['deck']=='a5f13f4febc0c9cb1a0d8c8f2bb426f20ab310c471d7ec463fd8377a930ee925'
assert len(deck)==len(set(x['id'] for x in deck))==904
AST=ast.parse((DATA/'kisw_fresh_digit.py').read_text())
EX={}
for x in ast.walk(AST):
 if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='ex' for t in x.targets):
  EX={'sw':ast.literal_eval(x.value.body),'en':ast.literal_eval(x.value.orelse)}
assert set(EX)=={'sw','en'}

def summarize(path,name):
 all_rows=[json.loads(l) for l in path.read_text().splitlines()]
 report={'model':name,'deck_sha256':sha(FILE),'rows':len(all_rows),'modes':{}}
 for mode in MODES:
  records=[r for r in all_rows if r['mode']==mode]
  lookup={x['id']:x for x in records}
  assert len(lookup)==len(records)
  if len(lookup)!=904:continue
  assert set(lookup)==set(x['id'] for x in deck)
  m={}
  for lang in ['en','sw']:
   q=collections.Counter()
   r=collections.defaultdict(dict)
   for p in deck:
    if p['language']!=lang:continue
    y=lookup[p['id']]
    if 's' not in p:
     q[p['task']]+=y['correct']; continue
    f,w,*_=p['id'].split(':')[1:]
    r[p['s'],p['c']][f,w,p['task']]=y['correct']
   assert len(q)==5 and len(r)==6
   cells={}
   for (s,c),v in sorted(r.items()):
    assert len(v)==72
    n={task:sum(ok for (_,_,t),ok in v.items() if t==task) for task in ('official','ledger','separate')}
    n['joint']=sum(ok and v[f,w,'ledger'] and v[f,w,'separate'] for (f,w,t),ok in v.items() if t=='official')
    cells[f'{s}:{c}']=n
   comparisons={}
   for s in [0,1]:
    for task in ['official','ledger','separate']:
     delta=[int(r[s,1][key])-int(ok) for key,ok in r[s,0].items() if key[2]==task]
     assert len(delta)==24
     comparisons[f'{s}:{task}']={'gain':sum(x==1 for x in delta),'loss':sum(x==-1 for x in delta)}
   m[lang]=dict(qualification=dict(q),passed=sum(q.values())>=18 and min(q.values())>=3,core=cells,mention_vs_none=comparisons)
  report['modes'][mode]=m
 dump(D/f'{name}_scores.json',report)
 return report

class Engine:
 def __init__(self,name,persist=True):
  folder,hfid,rev=SPECS[name]
  self.path=w=ROOT/'models'/folder
  self.name=name
  self.eos=set()
  self.files={p.name:sha(p) for p in w.iterdir() if p.is_file() and p.suffix in ('.safetensors','.json','.py','.model','.jinja')}
  if name=='KW5':
   sys.path[:0]=[str(w),str(ROOT/'kw5_deps')]
   import sentencepiece as spm
   from kw5_tokenizer import make_encoder
   from modeling_kw5v2 import KW5V2ForCausalLM
   self.sp=spm.SentencePieceProcessor(model_file=str(w/'tokenizer.model'))
   self.encode=make_encoder(self.sp)
   self.m=KW5V2ForCausalLM.from_pretrained(str(w)).eval()
   self.eos={7}
   def surface(i):
    p=self.sp.id_to_piece(i)
    if re.fullmatch(r'<0x3[0-9]>',p):return chr(int(p[3:5],16))
    return p
   size=self.sp.vocab_size()
  else:
   from transformers import AutoTokenizer,AutoModelForCausalLM
   self.tk=AutoTokenizer.from_pretrained(w,local_files_only=True,trust_remote_code=False)
   size=len(self.tk)
   if name=='MORENA':
    sys.path.insert(0,str(ROOT))
    from morena_adapter import load_morena
    self.m=load_morena(w).eval()
    self.eos={self.tk.eos_token_id}
   else:
    self.m=AutoModelForCausalLM.from_pretrained(w,local_files_only=True,trust_remote_code=False,dtype='auto').eval()
    self.eos=set(self.m.generation_config.eos_token_id)
   def surface(i):return self.tk.convert_ids_to_tokens(i) or ''
  self.valid={i:s for i in range(size) if i not in self.eos and re.fullmatch('[0-9]{1,2}',(s:=surface(i)))}
  self.one=[i for i,s in self.valid.items() if len(s)==1]
  assert set(self.valid.values())>=set('0123456789') and self.eos
  self.rt=dict(model=name,repo=hfid,revision=rev,files=self.files,weight_dtype=str(next(self.m.parameters()).dtype),torch=torch.__version__,eos_ids=sorted(self.eos),legal_digit_token_count=len(self.valid),grammar='one or two ASCII digits, then model-native EOS; ignore non-raw-whitespace-free pieces',examples=EX,format=('official line-aware KW5' if name=='KW5' else 'checkpoint apply_chat_template'),seeds=SEEDS,sampling='torch CPU generator independently reset to given seed per row (llama.cpp seed arithmetic not numerically equivalent), temperature 0.35, no top-k or top-p truncation',cache='first-token prefill shared across all six modes; shallow replicated KW5 cache, branch copy for transformers DynamicCache',threads=torch.get_num_threads())
  if persist:dump(D/f'{name}_runtime.json',self.rt)
 def prepare(self,row):
  lang=row['language'];body=EX[lang]+row['prompt']
  pref='Jibu: ' if lang=='sw' else 'Answer: '
  if self.name=='KW5':
   p=f'<|user|>\n{body}<|end|>\n<|assistant|>\n'+pref
   ids=[1]+self.encode(p); assert ids.count(7)==1
  else:
   p=self.tk.apply_chat_template([dict(role='user',content=body)],add_generation_prompt=True,tokenize=False)+pref
   ids=self.tk.encode(p,add_special_tokens=False)
  return p,ids
 def forward(self,ids,cache=None):
  i=torch.tensor([ids],dtype=torch.long)
  if self.name=='KW5':
   z,_,p=self.m(i,past=None if cache is None else [dict(c) for c in cache],use_cache=True)
   return z[0,-1].float(),p
  if self.name=='MORENA':
   z=self.m(i,past_key_values=cache,use_cache=True,logits_to_keep=1)
  else:
   z=self.m(i,past_key_values=None if cache is None else copy.deepcopy(cache),use_cache=True,logits_to_keep=1)
  return z.logits[0,-1].float(),z.past_key_values

def choose(z,ids,g):
 z=z[ids]
 assert torch.isfinite(z).all()
 if g is None:return ids[int(z.argmax())]
 return ids[int(torch.multinomial(torch.softmax(z/.35,-1),1,generator=g))]

@torch.inference_mode()
def run(name,threads):
 torch.set_num_threads(threads);torch.set_num_interop_threads(1)
 e=Engine(name)
 p=D/f'{name}_raw.jsonl'
 old=[json.loads(l) for l in p.read_text().splitlines()] if p.exists() else []
 assert [(x['id'],x['mode']) for x in old]==[(d['id'],m) for d in deck for m in MODES][:len(old)]
 assert len(old)%len(MODES)==0
 st=time.monotonic()
 with p.open('a',buffering=1,encoding='utf-8') as f:
  for i,row in enumerate(deck[len(old)//len(MODES):],1+len(old)//len(MODES)):
   prompt,ids=e.prepare(row)
   first,cache=e.forward(ids)
   second={}
   rows=[]
   for mode in MODES:
    g=None if mode=='greedy' else torch.Generator().manual_seed(mode)
    a=choose(first,sorted(e.valid),g)
    tokens=[a];s=e.valid[a]
    if len(s)==1:
     if a not in second:second[a]=e.forward([a],cache)[0]
     b=choose(second[a],sorted(e.one+list(e.eos)),g)
     tokens.append(b)
     if b not in e.eos:s+=e.valid[b]
    if tokens[-1] not in e.eos:
     # With two digits, EOS/end-of-turn is the only legal continuation.
     # All tested models have at least one approved native terminator.
     tokens.append(min(e.eos))
    assert re.fullmatch('[0-9]{1,2}',s)
    rows.append(dict(id=row['id'],mode=mode,raw=s,stop='eos',parsed=True,correct=int(s==row['key']),tokens=tokens,input_tokens=len(ids),render_sha=hashlib.sha256(prompt.encode()).hexdigest()))
   f.write(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows));f.flush()
   if i in (1,5,10,20,40) or i%25==0: print(name,i,round(time.monotonic()-st,2),flush=True)
 return summarize(p,name)

if __name__=='__main__':
 name=sys.argv[1]
 if sys.argv[2]=='score': print(json.dumps(summarize(D/f'{name}_raw.jsonl',name),ensure_ascii=False))
 else:
  t=int(sys.argv[2])
  print(json.dumps(run(name,t),ensure_ascii=False))

