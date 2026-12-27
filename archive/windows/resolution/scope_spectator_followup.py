"""Post-result, paired wording diagnostic, separately locked before new inference."""
import itertools,json,random,re,sys
import scope_route_test as base
p=base.P
original=json.loads((p/'scope_route_deck.json').read_text())
lookup={r['id']:r for r in original}
base.stem='scope_spectator'
base.plan=p/'scope_spectator_deck.json'
base.meta=p/'scope_spectator_frozen.json'
def freeze():
 assert not base.plan.exists() and not base.meta.exists()
 d=[]
 for f in range(8):
  for active,t in itertools.product((True,False),('stock','spectator')):
   # Orthogonally balanced across f for mapping, device order and active protocol.
   k=f'{f}:{f%2}:{(f//2)%2}:{(f//4)%2 if active else 2}:{t}'
   r=lookup[k]
   for direct,late in itertools.product(range(2),repeat=2):
    q=r['prompt']
    fact=re.search(r' Separately, the (.*?) is \d+ [^\.]+\.',q)
    assert fact
    field=fact[1]
    # The selected question stays identical. The rule clarification never states the fact's value.
    if late:q=q.replace(fact[0],'',1)
    pre,after=q.rsplit(' What ',1)
    if direct:pre+=f' The protocol applies only to the official current result; report the {field} from its own record regardless of protocol status.'
    if late:pre+=fact[0]
    new=pre+' What '+after
    assert (new==r['prompt'])==(direct==late==0)
    d.append(dict(r,id=k+f':{direct}:{late}',original_id=k,prompt=new,direct=direct,late=late))
 assert len(d)==128==len({r['prompt'] for r in d})
 random.Random(82518).shuffle(d)
 base.dump(base.plan,d)
 base.dump(base.meta,dict(deck_sha256=base.sha(base.plan),primary='Strict completed response, paired on the original prompt. Compare explicit scope reminder, later spectator fact, and both; also score matched official-result query to detect degradation. Eight authored families and two protocol states. Follow-up prompted by aggregate original failures, not confirmatory replication.',factor_choice='Each family chosen once per state; mapping, order and active protocol balanced by family index, not response.'))
 print(len(d),base.sha(base.plan),flush=True)
def score():
 d=json.loads(base.plan.read_text())
 assert base.sha(base.plan)==json.loads(base.meta.read_text())['deck_sha256']
 raw=list(map(json.loads,(p/'scope_spectator_raw.jsonl').read_text().splitlines()))
 old={r['id']:r for r in map(json.loads,(p/'scope_route_raw.jsonl').read_text().splitlines())}
 assert [a['id'] for a in d]==[a['id'] for a in raw]
 out={}
 by={}
 both=0
 for x,y in zip(d,raw):
  z=re.fullmatch(r'([0-9]+|unknown)[.]?',y['raw'].strip(),re.I)
  x['readout']=z[1].lower() if z and y['stop'] in ('eos','word') else None
  x['exact']=x['readout']==x['gold']
  if x['direct']==x['late']==0:
   a=old[x['original_id']]
   both+=a['raw']==y['raw'] and a['stop']==y['stop']
  by[x['id']]=x
 for t,per,sal in itertools.product(('stock','spectator'),range(2),range(2)):
  xs=[x for x in d if x['task']==t and x['direct']==per and x['late']==sal]
  metrics=lambda ys:dict(n=len(ys),exact=sum(x['exact'] for x in ys),unknown=sum(x['readout']=='unknown' for x in ys),parseable=sum(x['readout'] is not None for x in ys),
        wrong_to_right=sum(x['exact'] and not by[x['original_id']+':0:0']['exact'] for x in ys),
        right_to_wrong=sum(not x['exact'] and by[x['original_id']+':0:0']['exact'] for x in ys))
  out[f'{t}:{per}:{sal}']=dict(total=metrics(xs),active=metrics([x for x in xs if x['selector']!=2]),inactive=metrics([x for x in xs if x['selector']==2]))
 result=dict(original_exact_raw_and_stop_replay=both,original_replay_n=32,arms=out)
 base.dump(p/'scope_spectator_scores.json',result)
 print(json.dumps(result,indent=2),flush=True)
if __name__=='__main__':
 dict(freeze=freeze,run=base.run,score=score)[sys.argv[1]]()

