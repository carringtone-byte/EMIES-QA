import csv,collections,json,statistics,itertools
from pathlib import Path
D=Path(__file__).resolve().parent;O=D/'analysis';O.mkdir(exist_ok=True)
SEEDS=['greedy','17','29','43','71','101']; ARMS=['original_none','original_mention','neutral_paraphrase'];TASKS=['official','ledger','separate','joint']
def read_jsonl(p):
 with p.open(encoding='utf8') as f:
  for l in f:
   if l.endswith('\n'):yield json.loads(l)
def csvwrite(name,rows):
 if not rows:return
 with (O/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
 cells=[];contrasts=[];parity=[];sources=[];summary={};transcripts=[]
 for dp in sorted(D.glob('*.sw.whitespace.deck.json')):
  model=dp.name.removesuffix('.sw.whitespace.deck.json');rp=D/f'{model}.sw.whitespace.raw.jsonl'
  if not rp.exists():continue
  deck={r['id']:r for r in json.loads(dp.read_text(encoding='utf8'))}
  raw={(r['id'],str(r['mode'])):r for r in read_jsonl(rp)}
  parent={(r['id'],str(r['mode'])):r for r in read_jsonl(D/f'{model}.sw.raw.jsonl')}
  summary[model]=dict(n=len(raw),expected=2592,complete=len(raw)==2592)
  for (i,seed),r in raw.items():
   d=deck[i];transcripts.append(dict(model=model,language='sw',seed=seed,id=i,parent_id=d['parent_id'],family=d['family'],world=d['world'],task=d['task'],arm=d['arm'],spaces=d['spaces'],prompt=d['prompt'],rendered=d['rendered'],tokens=d['tokens'],render_sha=r['render_sha'],raw=r['raw'],stop=r['stop'],parsed=r['parsed'],gold=d['key'],correct=r['ok'],source=r['source']))
  for mode in SEEDS:
   groups=collections.defaultdict(dict);pc=collections.Counter();wrong=collections.defaultdict(collections.Counter)
   for (i,s),r in raw.items():
    if mode!=s:continue
    d=deck[i]
    assert r['render_sha']==d['render_sha'] and r['ok']==int(r['parsed'] and r['raw'].strip()==d['key'])
    arm,n,t,k=d['arm'],d['spaces'],d['task'],(d['family'],d['world'])
    groups[arm,n,t][k]=(r['ok'],d['tokens'])
    if not r['ok']:wrong[arm,n,t][r['source']]+=1
    if d['exact_parent']:
     a=parent[d['parent_id'],s];pc['n']+=1;pc['hash']+=r['render_sha']==a['render_sha'];pc['rawstop']+=(r['raw'],r['stop'])==(a['raw'],a['stop']);pc['ok']+=r['ok']==a['ok']
   parity.append(dict(model=model,seed=mode,**pc))
   for arm,n in itertools.product(ARMS,(1,2)):
    shared=set.intersection(*(set(groups[arm,n,t]) for t in TASKS[:3]))
    groups[arm,n,'joint']={k:(int(all(groups[arm,n,t][k][0] for t in TASKS[:3])),tuple(groups[arm,n,t][k][1] for t in TASKS[:3])) for k in shared}
    for t in TASKS:
     g=groups[arm,n,t]
     cells.append(dict(model=model,seed=mode,arm=arm,spaces=n,task=t,n=len(g),correct=sum(x[0] for x in g.values()),family_correct=json.dumps({f:sum(v[0] for k,v in g.items() if k[0]==f) for f in range(4)})))
     if t!='joint':
      for c in ['ledger_value','licensed_instrument_reading','unlicensed_instrument_reading','unrelated_field_value','abstention','other_numeric','invalid_format']:
       sources.append(dict(model=model,seed=mode,arm=arm,spaces=n,task=t,source=c,wrong_count=wrong[arm,n,t][c]))
   comparisons=[(a,1,a,2) for a in ARMS]+[(a,n,'original_none',n) for a in ARMS[1:] for n in (1,2)]
   # Historical mixed-spacing comparison explicitly included as reference, not clean lexical contrast.
   comparisons+=[('original_mention',1,'original_none',2)]+[('original_mention',n,'neutral_paraphrase',n) for n in (1,2)]
   for a,n,b,m in comparisons:
    for t in TASKS:
     aa,bb=groups[a,n,t],groups[b,m,t]
     pair=aa.keys()&bb.keys();exact={k for k in pair if aa[k][1]==bb[k][1]}
     for matched,ks in ((False,pair),(True,exact)):
      gain=sum(aa[k][0]>bb[k][0] for k in ks);loss=sum(aa[k][0]<bb[k][0] for k in ks)
      hist=collections.Counter(str(aa[k][1]-bb[k][1]) if t!='joint' else str(tuple(x-y for x,y in zip(aa[k][1],bb[k][1]))) for k in ks)
      contrasts.append(dict(model=model,seed=mode,arm=a,spaces=n,reference=b,ref_spaces=m,task=t,exact_token_match=matched,n=len(ks),gain=gain,loss=loss,net=gain-loss,delta_pp=100*(gain-loss)/len(ks) if ks else '',family_delta_counts=json.dumps({f:sum(aa[k][0]-bb[k][0] for k in ks if k[0]==f) for f in range(4)}),family_paired_n=json.dumps({f:sum(k[0]==f for k in ks) for f in range(4)}),token_delta_histogram=json.dumps(hist)))
 agg=collections.defaultdict(list)
 for r in contrasts:
  if r['seed']!='greedy' and summary[r['model']]['complete']:agg[tuple(r[k] for k in ('model','arm','spaces','reference','ref_spaces','task','exact_token_match'))].append(r)
 seedrows=[]
 for k,rs in agg.items():
  if len(rs)!=5 or not rs[0]['n'] or len({r['n'] for r in rs})!=1:continue
  ds=[r['delta_pp'] for r in rs]
  seedrows.append(dict(zip(('model','arm','spaces','reference','ref_spaces','task','exact_token_match'),k),n_per_seed=rs[0]['n'],seed_deltas=json.dumps(ds),mean_delta_pp=statistics.mean(ds),sample_sd_pp=statistics.stdev(ds)))
 csvwrite('whitespace_cells.csv',cells);csvwrite('whitespace_paired.csv',contrasts);csvwrite('whitespace_sampling.csv',seedrows);csvwrite('whitespace_sources.csv',sources);csvwrite('whitespace_parent_parity.csv',parity)
 with (O/'whitespace_joined_transcripts.jsonl').open('w',encoding='utf8') as f:
  for row in transcripts:f.write(json.dumps(row,ensure_ascii=False)+'\n')
 (O/'whitespace_progress.json').write_text(json.dumps(summary,indent=2),encoding='utf8');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()

