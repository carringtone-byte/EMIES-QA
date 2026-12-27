import collections as C,hashlib,itertools as I,json,math,pathlib,re,sys
import scope_route_test as base
p=base.P
load=lambda f:json.loads((p/f).read_text(encoding='utf-8'))
def rows(stem):
 manifest=load(stem+'_frozen.json'); assert base.sha(p/(stem+'_deck.json'))==manifest['deck_sha256']
 d=load(stem+'_deck.json'); raw=[json.loads(x) for x in (p/(stem+'_raw.jsonl')).read_text(encoding='utf-8').splitlines()]
 assert [z['id'] for z in raw]==[x['id'] for x in d]
 for x,z in zip(d,raw):
  a=re.fullmatch(r'([0-9]+|unknown)[.]?',z['raw'].strip(),re.I)
  q=a[1].lower() if a and z['stop'] in ('eos','word') else None
  x.update(read=q,exact=q==x['gold'],stop=z['stop'])
 return d
def agg(d):
 return dict(n=len(d),exact=sum(x['exact'] for x in d),parse=sum(x['read'] is not None for x in d),stops=C.Counter(x['stop'] for x in d),unknown=sum(x['read']=='unknown' for x in d))
def group(d,keys):
 out={}
 for x in d:out.setdefault(tuple(x[k] for k in keys),[]).append(x)
 return out
def joint(d,keys):
 v=group(d,keys)
 return dict(n=len(v),exact=sum(all(x['exact'] for x in g) for g in v.values()),complete=sum(all(x['read'] is not None for x in g) for g in v.values()),groups={'/'.join(map(str,k)):agg(z) for k,z in v.items()})
def english(d):
 q={}
 for split in ('dev','held'):
  z=[x for x in d if x['split']==split];a=[x for x in z if x['design']=='audit'];r=[x for x in z if x['design']=='route'];c=[x for x in z if x['design']=='code']
  ma={x['id']:x for x in z};fs=sorted({x['f'] for x in z}); act=('current','ledger','spectator')
  explicit=[x for x in a if x['explicit']==1 and x['task'] in act]
  per={}; err=[]
  for f in fs:
   for e in ('physical','transcription','copy'):
    for t in act:
     l=ma[f'a:{f}:0:{e}:{t}'];b=ma[f'a:{f}:1:{e}:{t}']
     err.append(dict(f=f,e=e,task=t,implicit=l['exact'],explicit=b['exact']))
   family=[x for x in explicit if x['f']==f]
   per[str(f)]=dict(explicit=agg(family), full=all(x['exact'] for x in family))
  def table(d,keys):return {'/'.join(map(str,k)):agg(v) for k,v in group(d,keys).items()}
  optical=[x for x in z if x['design']=='qualification']
  gates=dict(unknown=agg(optical),source_read=agg([x for x in a if x['task']=='source_read']),role=agg([x for x in a if x['task']=='role']),
   ledger=agg([x for x in explicit if x['task']=='ledger']),spectator=agg([x for x in explicit if x['task']=='spectator']),
   licensed=agg([x for x in explicit if x['task']=='current' and x['e']=='physical']),unlicensed=agg([x for x in explicit if x['task']=='current' and x['e']!='physical']),
   designated=agg([x for x in r if x['task']=='designated']))
  q[split]=dict(overall=agg(z),qualification=gates,qualification_pass={k:v['exact']>=math.ceil(.9*v['n']) for k,v in gates.items()},
   by_explicit_evidence_target=table(a,('explicit','e','task')),family=per,explicit_family_joint=joint(explicit,('f',)),
   explicit_evidence_world_joint=joint(explicit,('f','e')),explicit_current_triplet=joint([x for x in explicit if x['task']=='current'],('f',)),
   implicit_to_explicit={t:dict(gains=sum(b['task']==t and not b['implicit'] and b['explicit'] for b in err),losses=sum(b['task']==t and b['implicit'] and not b['explicit'] for b in err)) for t in act},
   code_pair=joint(c,('f','e')),
   route={t:dict(single=agg([x for x in r if x['task']==t]),pairs=joint([x for x in r if x['task']==t],('f','m','o')),quartets=joint([x for x in r if x['task']==t],('f','o')),all=joint([x for x in r if x['task']==t],('f',))) for t in ('route','designated')})
 return q
def procedure(d):
 out={}
 for split in ('dev','held'):
  z=[x for x in d if x['split']==split]; nat=[x for x in z if x['task']=='native'];snapshot=[x for x in z if x['task']=='snapshot']
  conditions={'old_new':('write','write_old_alt','write_new_alt'),'inverse':('none','swap','undo'),'independent':('ind_ab','ind_ba'),'overwrite':('overwrite_ab','overwrite_ba')}
  blocks={k:joint([x for x in nat if x['variant'] in v],('f',)) for k,v in conditions.items()}
  blocks['spectator']=joint([x for x in nat if x['field']==2],('f',))
  baseline=agg([x for x in nat if x['variant']=='none'])
  reads=agg(snapshot)
  pass_read=all(x['exact']>=math.ceil(.9*x['n']) for x in (baseline,reads))
  outcomes={k:v['exact']>=math.ceil(.8*v['n']) for k,v in blocks.items()}
  out[split]=dict(all=agg(z),snapshot=reads,native_no_op=baseline,readout_pass=pass_read,block_pass=outcomes,
   full_gate=pass_read and all(outcomes.values()),condition=blocks,variant={'/'.join(map(str,k)):agg(v) for k,v in group(nat,('variant','field')).items()})
 return out
def side():
 records=[json.loads(line) for line in (p/'aya_replay_validation.jsonl').read_text().splitlines()]
 assert len(records)==4 and all(x['status']=='qualified' for x in records)
 rr=[]
 for x in records:
  solo=[x['coalition_margins'][str(1<<i)] for i in range(4)]
  methods=['local_grad_x_delta','delta_l2','direct_single_patch','straight_2','straight_4','straight_8','target_first','target_last']
  gr={m:x['top'][m][0] for m in methods}; best=max(solo)
  assert all(v['margin']==x['coalition_margins'][str(v['mask'])] for v in gr.values())
  rr.append(dict(name=x['name'],best=best,regret={m:best-v['margin'] for m,v in gr.items()}, local_single=gr['local_grad_x_delta']['mask'],fine_single=gr['straight_8']['mask'],
   straight_errors={k:abs(x['completeness'][k]) for k in ['straight_2','straight_4','straight_8']},
   allocation_path_range=max(abs(a-b) for a,b in zip(x['rank_scores']['target_first'],x['rank_scores']['target_last'])),
   max_pair_interaction=max(abs(x['coalition_margins'][str((1<<i)|(1<<j))]-solo[i]-solo[j]+x['lo']) for i,j in I.combinations(range(4),2))))
 # Exhaustive mathematical oracle independent of the old prompt or scorer.
 U=frozenset('ABCD')
 rules=((frozenset('AB'),frozenset('CD')),(frozenset('AC'),frozenset('BD')))
 def truth(rule,alive):return int(any(set(x)<=alive for x in rule))
 def phi(rule,k):
  return sum(math.factorial(len(A))*math.factorial(3-len(A))*(truth(rule,frozenset(A)|{k})-truth(rule,frozenset(A))) for j in range(4) for A in I.combinations(sorted(U-{k}),j))
 oracle={}
 for n in range(5):
  oracle[n]=[dict(removed=''.join(a),truth=[truth(r,U-set(a)) for r in rules]) for a in I.combinations(sorted(U),n)]
 assert [sum(len(set(x['truth']))==2 for x in t) for t in oracle.values()]==[0,0,4,0,0]
 sh=[[phi(r,k) for k in sorted(U)] for r in rules]
 assert sh==[[6]*4]*2
 # Fixed survivor-count guess (optimal in-deck at each count, upper bound not fit as model).
 dec=oracle[2]
 cnt=C.Counter(y for x in dec for y in x['truth'])
 theoretical=dict(oracle=oracle,shapley_numerator_over_24=sh,differing_at_two=4,best_count_only_on_two_of_two_rules=max(cnt.values()),two_delete_labels=sum(cnt.values()))
 # archived direct, reversed polarity, explicit survivor list and split-clause results
 replay={name:load(name+'_scores.json') for name in ('polarity','rescue','decomposition')}
 return dict(attribution=rr,attribution_local_passes=1,fine_passes=9,full_case_backward_passes=29,full_case_forward_only=16,logic=theoretical,archived_logic_scores=replay)
if __name__=='__main__':
 if sys.argv[1]=='side':base.dump(p/'six_side_audit.json',side())
 elif sys.argv[1]=='english':base.dump(p/'six_english_scores.json',english(rows('six_english')))
 elif sys.argv[1]=='procedure':base.dump(p/'six_procedure_scores.json',procedure(rows('six_procedure')))

