import json,statistics as st,itertools
from pathlib import Path
root=Path.home()/'Documents/GitHub/ACME-Paper-III/reviewer_followup_20261227'
p=root/'exp1/Qwen3-4B.sw.whitespace.raw.jsonl'
raw=[json.loads(x) for x in p.read_text(encoding='utf8').splitlines() if ':ledger:' in x]
by={tuple(x['id'].split(':')[1:3]+[x['id'].split(':')[3],int(x['id'].split(':')[-1][-1]),str(x['mode'])]):x for x in raw}
modes=['greedy','17','29','43','71','101'];worlds=[str(f) for f in range(4)]
result={}
for mode in modes:
 effect=[]
 for f,w in itertools.product(worlds,['00','01','02','10','11','12']):
  g=lambda arm,s:by[(f,w,arm,s,mode)]['ok']
  a,b,c,d=g('original_none',1),g('original_none',2),g('original_mention',1),g('original_mention',2)
  n1,n2=g('neutral_paraphrase',1),g('neutral_paraphrase',2)
  effect.append((f,w,dict(cue_at_1=c-a,cue_at_2=d-b,space_none=b-a,space_mention=d-c,interaction=(d-b)-(c-a),neutral_at_1=n1-a,neutral_at_2=n2-b,space_neutral=n2-n1)))
 result[mode]={k:dict(mean=st.mean(x[2][k] for x in effect),family_means={f:st.mean(x[2][k] for x in effect if x[0]==f) for f in worlds},gain=sum(x[2][k]>0 for x in effect),loss=sum(x[2][k]<0 for x in effect)) for k in effect[0][2]}
allseeds={k:dict(mean=st.mean(result[m][k]['mean'] for m in modes[1:]),sample_sd=st.stdev(result[m][k]['mean'] for m in modes[1:]),seed_values=[result[m][k]['mean'] for m in modes[1:]]) for k in result['greedy']}
out=dict(per_mode=result,five_seed_sensitivity=allseeds)
(root/'exp3/QWEN_SW_FACTORIAL_AUDIT.json').write_text(json.dumps(out,indent=2),encoding='utf8')
print(json.dumps(allseeds,indent=2))

