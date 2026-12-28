"""Post-hoc whitespace crossover identified after interim family-0 outcome.
Do not treat as preregistered main experiment."""
import run_exp1 as E
import collections,hashlib,json,os,pathlib,subprocess,shutil,time,re
import argparse
parser=argparse.ArgumentParser();parser.add_argument('--model',required=True,choices=list(E.MODELS));parser.add_argument('--score-only',action='store_true');args=parser.parse_args()
D=E.D;MODEL=args.model;LANG='sw';TAG=MODEL.replace('.','_')
PARENT=D/f'{TAG}.sw.deck.json'
ARMS=['original_none','original_mention','neutral_paraphrase']
def build():
 dest=D/f'{TAG}.sw.whitespace.deck.json'
 if dest.exists():return json.loads(dest.read_text(encoding='utf8'))
 orig=json.loads(PARENT.read_text(encoding='utf8'))
 deck=[]
 for x in orig:
  if x['arm'] not in ARMS:continue
  for n in (1,2):
   body=x['body_before_cue']+x['cue'].rstrip(' ')+(' '*n)+x['body_after_cue'].lstrip(' ')
   r=E.render(MODEL,LANG,body);row=dict(x)
   row.update(id=f"{x['id']}:spaces{n}",parent_id=x['id'],spaces=n,prompt=body,rendered=r,render_sha=E.sha(r.encode()),tokens=len(E.tokenize(r)),exact_parent=(body==x['prompt']))
   deck.append(row)
 assert len(deck)==432 and len({x['id'] for x in deck})==432 and sum(x['exact_parent'] for x in deck)==216
 E.write(dest,deck);return deck
def run():
 pth=E.MODELS[MODEL];assert E.fsha(pth)==E.EXPECTED[MODEL]
 exe=shutil.which('llama-server');flags=['--host','127.0.0.1','--port','18831','-c','1536','-t','4','--device','Vulkan1','-ngl','99','--parallel','1','--jinja']
 with (D/f'{TAG}.whitespace.server.log').open('ab') as log:
  p=subprocess.Popen([exe,'--model',str(pth),*flags],stdout=log,stderr=log,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
  try:
   E.wait(p);deck=build();alljobs=E.jobs(deck);target=D/f'{TAG}.sw.whitespace.raw.jsonl'
   prev=[(r['id'],r['mode']) for r in (map(json.loads,target.read_text(encoding='utf8').splitlines()) if target.exists() else [])]
   assert prev==[(d['id'],s) for d,s in alljobs[:len(prev)]]
   started=time.time()
   with target.open('a',encoding='utf8',buffering=1) as out:
    for i,(r,s) in enumerate(alljobs[len(prev):],len(prev)+1):
     body=dict(prompt=r['rendered'],**E.SEED_PARAMS[s],n_predict=16,grammar='root ::= [0-9] [0-9]?',stop=['<|im_end|>'])
     for attempt in range(3):
      try:y=E.request('/completion',body);break
      except (OSError,ValueError):
       if attempt==2:raise
       time.sleep(1)
     raw=y['content'];stop=y['stop_type'];source,parsed=E.classify(raw,stop,r['source_values'])
     out.write(json.dumps(dict(id=r['id'],mode=s,raw=raw,stop=stop,parsed=parsed,ok=int(parsed and raw.strip()==r['key']),source=source,prompt_tokens=y.get('tokens_evaluated'),render_sha=r['render_sha']),ensure_ascii=False)+'\n')
     if i%120==0 or i==len(alljobs):print('WHITESPACE',i,len(alljobs),'sec/job',round((time.time()-started)/(i-len(prev)),3),flush=True)
  finally:
   if p.poll() is None:p.terminate();p.wait(timeout=15)
def score():
 deck={r['id']:r for r in json.loads((D/f'{TAG}.sw.whitespace.deck.json').read_text(encoding='utf8'))}
 rr=[json.loads(l) for l in (D/f'{TAG}.sw.whitespace.raw.jsonl').read_text(encoding='utf8').splitlines() if l]
 groups=collections.defaultdict(dict)
 old={(r['id'],str(r['mode'])):r for r in map(json.loads,(D/f'{TAG}.sw.raw.jsonl').read_text(encoding='utf8').splitlines())}
 parity=collections.defaultdict(collections.Counter)
 for r in rr:
  d=deck[r['id']]; assert d['render_sha']==r['render_sha']
  k=(d['family'],d['world']);mode=str(r['mode'])
  groups[mode,d['arm'],d['spaces'],d['task']][k]=(r['ok'],d['tokens'],r['source'])
  if d['exact_parent']:
   o=old[d['parent_id'],mode];cnt=parity[mode];cnt['n']+=1;cnt['hash']+=r['render_sha']==o['render_sha'];cnt['text_stop']+=r['raw']==o['raw'] and r['stop']==o['stop'];cnt['correctness']+=r['ok']==o['ok']
 report={}
 for mode in map(str,E.SEEDS):
  cells={};contrast={}
  for a in ARMS:
   for n in (1,2):
    ts={}
    for t in ('official','ledger','separate'):
     g=groups[mode,a,n,t];ts[t]=dict(n=len(g),correct=sum(v[0] for v in g.values()),wrong_source=dict(collections.Counter(v[2] for v in g.values() if not v[0])))
    shared=set.intersection(*(set(groups[mode,a,n,t]) for t in ('official','ledger','separate')))
    ts['joint']=dict(n=len(shared),correct=sum(all(groups[mode,a,n,t][k][0] for t in ('official','ledger','separate')) for k in shared))
    cells[f'{a}:{n}']=ts
  for a,b,n,m in [(a,a,1,2) for a in ARMS]+[(a,'original_none',n,n) for a in ARMS[1:] for n in (1,2)]:
   for t in ('official','ledger','separate'):
    aa=groups[mode,a,n,t];bb=groups[mode,b,m,t];pairs=aa.keys()&bb.keys()
    contrast[f'{a}:{n} minus {b}:{m} {t}']=dict(n=len(pairs),gain=sum(aa[k][0]>bb[k][0] for k in pairs),loss=sum(aa[k][0]<bb[k][0] for k in pairs),family_delta={str(f):sum(aa[k][0]-bb[k][0] for k in pairs if k[0]==f) for f in range(4)},token_difference_histogram=dict(collections.Counter(aa[k][1]-bb[k][1] for k in pairs)))
  report[mode]=dict(cells=cells,contrasts=contrast,main_run_exact_repeat=parity[mode])
 E.write(D/f'{TAG}.sw.whitespace.scores.json',report)
 print(json.dumps({s:{a:v['ledger'] for a,v in q['cells'].items()} for s,q in report.items()},ensure_ascii=False,indent=2))
if __name__=='__main__':
 import sys
 if not args.score_only:run()
 score()

