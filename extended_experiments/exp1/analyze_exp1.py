"""Analysis independent of generation, accepts complete or partial data. All denominators explicit."""
from pathlib import Path
import collections,itertools,json,math,statistics,csv,hashlib,argparse,re
D=Path(__file__).resolve().parent
ARCH=D.parent.parent/'archive'/'windows'/'resolution'/'confirmation_followup'
MODES=['greedy',17,29,43,71,101]
TASKS=('official','ledger','separate','joint')
ARMS=['original_none','original_mention','original_lookup','neutral_paraphrase','generic_label','existing_numeric','absent_numeric','existing_nonnumeric','absent_nonnumeric','ledger_mention']
CONTRASTS=[
('original_mention','original_none'),('original_lookup','original_none'),('neutral_paraphrase','original_none'),('generic_label','original_none'),
('existing_numeric','generic_label'),('absent_numeric','generic_label'),('existing_nonnumeric','generic_label'),('absent_nonnumeric','generic_label'),('ledger_mention','generic_label'),
('existing_numeric','absent_numeric'),('existing_nonnumeric','absent_nonnumeric'),('existing_numeric','existing_nonnumeric'),('absent_numeric','absent_nonnumeric'),
('ledger_mention','existing_numeric'),('existing_numeric','original_mention')]
OUT=D/'analysis';OUT.mkdir(exist_ok=True)
def read_jsonl(p):
 with p.open(encoding='utf8') as f:
  for l in f:
   if l.endswith('\n'):yield json.loads(l)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def emit_csv(name,rows):
 if not rows:return
 with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:
  writer=csv.DictWriter(f,fieldnames=list(rows[0]))
  writer.writeheader();writer.writerows(rows)
def pp(k,n):return round(100*k/n,6) if n else None
def round_or_none(v):return round(v,6) if v is not None else None
def main():
 byrun={};cells=[];contrast=[];family=[];source=[];matching=[];quality=[];parity=[];traces=[];summary={}
 for dp in sorted(D.glob('*.deck.json')):
  model,lang=dp.name.removesuffix('.deck.json').rsplit('.',1)
  if lang not in ('sw','en'):continue
  rp=D/f'{model}.{lang}.raw.jsonl'
  if not rp.exists():continue
  deck={r['id']:r for r in json.loads(dp.read_text(encoding='utf8'))}
  orig={r['id']:r for r in json.loads((ARCH/'kisw_fresh_digit_deck.json').read_text(encoding='utf8')) if r['language']==lang}
  runs={(r['id'],str(r['mode'])):r for r in read_jsonl(rp)}
  assert len(runs)<=4440
  stat=D/f'{model}.{lang}.scores.json'
  q=json.loads(stat.read_text(encoding='utf8')) if stat.exists() else {}
  for mode in map(str,MODES):
   run=collections.defaultdict(dict);source_counts=collections.defaultdict(collections.Counter)
   for (ident,s),r in runs.items():
    if s!=mode:continue
    if ident not in deck:continue
    x=deck[ident]; assert x['render_sha']==r['render_sha'] and r['ok']==int(r['parsed'] and r['raw'].strip()==x['key'])
    f,w=x['family'],x['world'];run[x['arm'],x['task']][f,w]=(r['ok'],x['tokens'])
    if not r['ok']:source_counts[x['arm'],x['task']][r['source']]+=1
   for arm in ARMS:
    shared=set.intersection(*(set(run[arm,t]) for t in TASKS[:3]))
    run[arm,'joint']={k:(int(all(run[arm,t][k][0] for t in TASKS[:3])),tuple(run[arm,t][k][1] for t in TASKS[:3])) for k in shared}
   for arm,t in itertools.product(ARMS,TASKS):
    grp=run[arm,t];base=dict(model=model,language=lang,seed=mode,arm=arm,task=t)
    cells.append(dict(**base,n=len(grp),correct=sum(v[0] for v in grp.values()),accuracy_pct=pp(sum(v[0] for v in grp.values()),len(grp))))
    for f in range(4):
     grp1={k:v for k,v in grp.items() if k[0]==f}
     family.append(dict(**base,family=f,n=len(grp1),correct=sum(v[0] for v in grp1.values()),accuracy_pct=pp(sum(v[0] for v in grp1.values()),len(grp1))))
    if t!='joint':
     for cat in ['ledger_value','licensed_instrument_reading','unlicensed_instrument_reading','unrelated_field_value','abstention','other_numeric','invalid_format']:
      source.append(dict(**base,source=cat,wrong_count=source_counts[arm,t][cat]))
   for a,b in CONTRASTS:
    for t in TASKS:
     aa,bb=run[a,t],run[b,t]
     shared=aa.keys()&bb.keys();m={k for k in shared if aa[k][1]==bb[k][1]}
     for exact,ks in ((False,shared),(True,m)):
      gain=sum(aa[k][0]>bb[k][0] for k in ks);loss=sum(aa[k][0]<bb[k][0] for k in ks)
      contrast.append(dict(model=model,language=lang,seed=mode,arm=a,reference=b,task=t,exact_token_match=exact,n=len(ks),gain=gain,loss=loss,net=gain-loss,delta_pp=pp(gain-loss,len(ks)),family_delta_counts=json.dumps({f:sum(aa[k][0]-bb[k][0] for k in ks if k[0]==f) for f in range(4)}),family_paired_n=json.dumps({f:sum(k[0]==f for k in ks) for f in range(4)})))
   qq=q.get(mode,{})
   quality.append(dict(model=model,language=lang,seed=mode,qualified=qq.get('qualified'),controls=json.dumps(qq.get('controls',{}))))
  for a,b in CONTRASTS:
   for t in TASKS[:3]:
    pairs=[(r,deck[r['id'].replace(':'+a+':',':'+b+':')]) for r in deck.values() if r['arm']==a and r['task']==t]
    diffs=collections.Counter(r['tokens']-s['tokens'] for r,s in pairs)
    matching.append(dict(model=model,language=lang,arm=a,reference=b,task=t,n=len(pairs),equal=diffs[0],length_difference_histogram=json.dumps(diffs)))
  # Independently compare original 3 exact reference arms to the historical primary and sampling files.
  for phase in ('primary','samples'):
   hist=ARCH/'primary_model_panel'/f'{model}.{phase}.jsonl'
   if not hist.exists():continue
   prev={(r['id'],str(r['mode'])):r for r in read_jsonl(hist)}
   for a in ARMS[:3]:
    for mode in map(str,MODES[:1] if phase=='primary' else MODES[1:]):
     comparisons=[]
     for (ident,s),r in runs.items():
      if s!=mode or ident not in deck:continue
      d=deck[ident]
      if d['arm']!=a:continue
      oldid=f"{lang}:{d['family']}:{d['world']}:0:{ARMS.index(a)}:{d['task']}"
      o=prev[oldid,mode]
      comparisons.append((r,o))
     parity.append(dict(model=model,language=lang,seed=mode,arm=a,n=len(comparisons),render_hash_match=sum(r['render_sha']==o['render_sha'] for r,o in comparisons),response_and_stop_match=sum(r['raw']==o['raw'] and r['stop']==o['stop'] for r,o in comparisons),correctness_match=sum(r['ok']==o['ok'] for r,o in comparisons)))
  for (ident,s),r in runs.items():
   d=deck.get(ident,orig.get(ident))
   assert d is not None,ident
   traces.append(dict(model=model,language=lang,seed=s,id=ident,family=d.get('family'),world=d.get('world'),task=d['task'],arm=d.get('arm','qualification'),prompt=d['prompt'],raw=r['raw'],stop=r['stop'],parsed=r['parsed'],gold=d['key'],correct=r['ok'],source=r['source'],render_sha=r['render_sha'],tokens=d.get('tokens'),rendered=d.get('rendered')))
  summary[f'{model}/{lang}']=dict(rows=len(runs),expected=4440,deck_sha256=sha(dp),complete=len(runs)==4440)
 emit_csv('seed_cells.csv',cells);emit_csv('paired_contrasts.csv',contrast);emit_csv('family_scores.csv',family);emit_csv('error_sources.csv',source);emit_csv('token_matching.csv',matching);emit_csv('qualification.csv',quality);emit_csv('historical_parity.csv',parity)
 # seed-interpretable aggregates only for five complete sampling repetitions for each 24-world stratum (matched may be smaller but identical across seeds).
 agg=[]
 grouped=collections.defaultdict(list)
 for r in contrast:
  if r['seed']!='greedy':grouped[tuple(r[k] for k in ('model','language','arm','reference','task','exact_token_match'))].append(r)
 for k,rs in grouped.items():
  model,lang,a,b,t,exact=k
  expected=next(m['equal'] if exact else m['n'] for m in matching if m['model']==model and m['language']==lang and m['arm']==a and m['reference']==b and m['task']==t) if t!='joint' else (24 if not exact else None)
  ns={r['n'] for r in rs}
  if len(rs)!=5 or len(ns)!=1 or not rs[0]['n'] or (expected is not None and rs[0]['n']!=expected) or (t=='joint' and not summary[f'{model}/{lang}']['complete']):continue
  ds=[r['delta_pp'] for r in rs]
  agg.append(dict(model=model,language=lang,arm=a,reference=b,task=t,exact_token_match=exact,n_per_seed=rs[0]['n'],n_seeds=5,mean_delta_pp=round(statistics.mean(ds),6),sample_sd_pp=round(statistics.stdev(ds),6),min_delta_pp=min(ds),max_delta_pp=max(ds),seed_deltas=json.dumps(ds)))
 emit_csv('sampling_contrasts.csv',agg)
 # Save full text and strict outcomes together in JSONL for replayability, no synthetic substitutions to raw outputs.
 with (OUT/'joined_transcripts.jsonl').open('w',encoding='utf8') as f:
  for row in traces:f.write(json.dumps(row,ensure_ascii=False)+'\n')
 (OUT/'progress.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
 print(json.dumps(summary,indent=2))
 return summary
if __name__=='__main__':main()


