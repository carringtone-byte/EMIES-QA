from pathlib import Path
import argparse,json
p=argparse.ArgumentParser();p.add_argument('--deck',required=True);p.add_argument('--raw',required=True);p.add_argument('--contrast',required=True);p.add_argument('--out',required=True)
a=p.parse_args();arms=set(a.contrast.split(':'))
dr=json.loads(Path(a.deck).read_text(encoding='utf8'));by={x['id']:x for x in dr}
raw=[json.loads(x) for x in Path(a.raw).read_text(encoding='utf8').splitlines() if x.strip()]
refs={x['id']:x for x in raw if x['id'] in by and by[x['id']].get('task')=='ledger' and by[x['id']].get('arm') in arms and x['mode']=='greedy'}
assert len(refs)==48,('need all 48 fresh quantized ledger greedy endpoints',len(refs))
assert all(v['render_sha']==by[k]['render_sha'] for k,v in refs.items())
Path(a.out).write_text(json.dumps(refs,ensure_ascii=False,indent=2),encoding='utf8')
print('48 fresh quantized greedy references, exact hash verified')

