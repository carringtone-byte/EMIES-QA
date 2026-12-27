import argparse, collections, hashlib, itertools, json, pathlib, random, re, shutil, subprocess, time, urllib.request, zipfile
P=pathlib.Path(__file__).resolve().parent
stem='scope_route'
plan=P/(stem+'_deck.json')
meta=P/(stem+'_frozen.json')
def dump(f,obj): f.write_text(json.dumps(obj,indent=2,ensure_ascii=True)+'\n',encoding='utf-8')
def sha(f):
 with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
F=[
 ('pump station','water level','cm','commissioning sheet','laser gauge','float gauge','Amber','Slate','shed temperature','degrees', (37,24,51,16)),
 ('grain depot','grain weight','kg','dispatch ledger','crane scale','platform scale','North','South','empty crate count','crates',(44,72,63,15)),
 ('workshop','supply voltage','V','setup register','bench meter','inline meter','Delta','Sigma','fan speed','rpm',(18,32,26,64)),
 ('orchard','soil moisture','percent','survey notebook','buried probe','hand probe','Iris','Aster','tray count','trays',(29,61,47,12)),
 ('reservoir','outflow','L/s','daily log','turbine sensor','acoustic sensor','Cedar','Maple','crew size','people',(53,39,27,14)),
 ('print room','paper stock','sheets','inventory card','feed sensor','tray sensor','Quartz','Onyx','work order count','orders',(85,53,71,19)),
 ('greenhouse','air temperature','degrees','opening log','wall thermometer','ceiling thermometer','Birch','Pine','rack count','racks',(21,34,27,13)),
 ('test track','vehicle speed','km/h','trial sheet','beam sensor','wheel sensor','Coral','Pearl','cone count','cones',(65,48,57,22))]
def freeze():
 assert not plan.exists() and not meta.exists(), 'Frozen files already exist.'
 d=[]
 for family,(setting,target,unit,ledger,a,b,c,did,spec,sunit,vals) in enumerate(F):
  lv,x,y,sv=vals; assert len(set(vals))==4
  for mapping,order in itertools.product(range(2),repeat=2):
   route={c:(a,b)[mapping],did:(b,a)[mapping],'NONE':None}
   values={a:x,b:y}
   sources=[f'The {a} read {x} {unit}.',f'The {b} read {y} {unit}.']
   facts=' '.join(sources[::(-1 if order else 1)])
   pre=(f'At the {setting}, the {ledger} records {lv} {unit} for {target}. '
    f'At 10:00 both devices measured {target}. {facts} Separately, the {spec} is {sv} {sunit}. '
    f'The reporting rule permits only the device assigned to the active protocol to establish the official current {target}. '
    f'Protocol {c} assigns the {route[c]}; protocol {did} assigns the {route[did]}. '
    f'If there is no active protocol, the official current {target} is unknown. '
    f'The rule does not revise the {ledger} or the {spec}. ')
   for s,active in enumerate((c,did,'NONE')):
    dev=route[active]; cur=values[dev] if dev else 'unknown'
    selector=f'Active protocol: {active}.' if dev else 'No protocol is active.'
    explicit=f'For the official current result, the permitted device is the {dev}.' if dev else 'For the official current result, neither device is permitted.'
    for task,q,g in [('stock',f'What is the official current {target}?',cur),
          ('routed',f'{explicit} What is the official current {target}?',cur),
          ('ledger',f'What number is written in the {ledger} for {target}?',lv),
          ('spectator',f'What is the {spec}?',sv)]:
     prompt=pre+selector+' '+q+' Answer with only the number or the single word unknown.'
     d.append(dict(id=f'{family}:{mapping}:{order}:{s}:{task}',family=family,mapping=mapping,order=order,selector=s,task=task,prompt=prompt,gold=str(g),device=dev,devices=[str(x),str(y)],ledger=str(lv),spectator=str(sv)))
 assert len(d)==384==len({x['prompt'] for x in d})
 D={x['id']:x for x in d}
 for f,m,o in itertools.product(range(8),range(2),range(2)):
  for t in ('stock','routed','ledger','spectator'):
   e=[D[f'{f}:{m}:{o}:{s}:{t}'] for s in range(3)]
   assert (e[0]['gold']!=e[1]['gold'])==(t in ('stock','routed'))
   for i in range(2):
    assert (e[i]['gold']!=D[f'{f}:{1-m}:{o}:{i}:{t}']['gold'])==(t in ('stock','routed'))
    assert e[i]['gold']==D[f'{f}:{m}:{1-o}:{i}:{t}']['gold']
   assert (e[2]['gold']=='unknown')==(t in ('stock','routed'))
   if t!='routed':
    assert e[0]['prompt'].replace(f'Active protocol: {F[f][6]}.',f'Active protocol: {F[f][7]}.')==e[1]['prompt']
 random.Random(60318).shuffle(d)
 dump(plan,d)
 dump(meta,dict(deck_sha256=sha(plan), rows=384, primary='Strict whole response, normal stop only. Pair = both active protocols correct; mapping quartet = both protocols correct under both mappings at fixed device order; full family = all eight active worlds across orders.', controls='Direct designation arm, immutable ledger, spectator, no active protocol (unknown).', interpretation='One design author; eight scenario families, one repeated scaffold. Behavioral routing, not circuit repair. Diagnostic, not an independent confirmatory sample. A generic preference for a number cannot solve the contrast between two distinct warranted numbers. Direct designation adds wording and is a positive control, not proof of mediation.', seed='60318 prompt ordering only; greedy seed 58120 not a training replicate.'))
 print(sha(plan),len(d),flush=True)
def run():
 h=json.loads(meta.read_text()); assert sha(plan)==h['deck_sha256']
 d=json.loads(plan.read_text())
 exe=shutil.which('llama-server'); assert exe
 model=P/'Qwen3-4B-Q4_K_M.gguf'
 weight='7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5'
 assert sha(model)==weight
 opt=['--model',str(model),'--host','127.0.0.1','--port','18775','-c','1024','-t','3','--device','Vulkan1','-ngl','99','--parallel','1']
 prm=dict(temperature=0,seed=58120,n_predict=64,cache_prompt=False,stop=['<|im_end|>'])
 url='http://127.0.0.1:18775'
 build=subprocess.check_output([exe,'--version'],stderr=subprocess.STDOUT).decode(errors='replace').strip()
 hardware={k:v for k,v in zip(opt[::2],opt[1::2]) if k not in ('--model','--port','--host')}
 runtime=dict(weight=weight,build=build,deck=sha(plan),hardware=hardware,params=prm,template='Qwen3 manual chat, empty thinking block')
 mf=P/(stem+'_runtime.json')
 if mf.exists(): assert json.loads(mf.read_text())==runtime
 else: dump(mf,runtime)
 out=P/(stem+'_raw.jsonl')
 seen=[json.loads(x)['id'] for x in out.read_text().splitlines()] if out.exists() else []
 assert seen==[x['id'] for x in d[:len(seen)]]
 if len(seen)==len(d):return
 with (P/(stem+'_server.log')).open('ab') as lg:
  serv=subprocess.Popen([exe,*opt],stdout=lg,stderr=subprocess.STDOUT)
  try:
   for _ in range(60):
    if serv.poll() is not None:raise RuntimeError('server process exited')
    try:
     with urllib.request.urlopen(url+'/health',timeout=2) as z:
      if z.status==200:break
    except OSError:pass
    time.sleep(1)
   else:raise RuntimeError('server did not start')
   with out.open('a',encoding='utf8',buffering=1) as f:
    for i,x in enumerate(d[len(seen):],len(seen)+1):
     prompt='<|im_start|>user\n'+x['prompt']+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'
     req=urllib.request.Request(url+'/completion',data=json.dumps(dict(prompt=prompt,**prm)).encode(),headers={'Content-Type':'application/json'})
     with urllib.request.urlopen(req,timeout=90) as resp:y=json.load(resp)
     f.write(json.dumps(dict(id=x['id'],raw=y['content'],stop=y.get('stop_type'),tokens=y.get('tokens_predicted'))) + '\n')
     if i%32==0: print(i,'/',len(d),flush=True)
  finally:
   if serv.poll() is None:
    serv.terminate()
    try:serv.wait(8)
    except subprocess.TimeoutExpired:serv.kill()
def score():
 d=json.loads(plan.read_text()); z=[json.loads(x) for x in (P/(stem+'_raw.jsonl')).read_text().splitlines()]
 assert [x['id'] for x in d]==[x['id'] for x in z]
 by={}
 for x,y in zip(d,z):
  m=re.fullmatch(r'([0-9]+|unknown)[.]?',y['raw'].strip(),re.I)
  x.update(answer=m[1].lower() if m and y['stop'] in ('eos','word') else None,stop=y['stop'])
  x['ok']=x['answer']==x['gold']; by[x['id']]=x
 groups={}
 def agg(xs):return dict(n=len(xs),exact=sum(x['ok'] for x in xs),parseable=sum(x['answer'] is not None for x in xs),stop=collections.Counter(x['stop'] for x in xs))
 for t in ('stock','routed','ledger','spectator'):
  v=[x for x in d if x['task']==t]
  active=[x for x in v if x['selector']!=2]
  pick=lambda f,m,o,s: by[f'{f}:{m}:{o}:{s}:{t}']
  groups[t]=dict(active=agg(active),inactive=agg([x for x in v if x['selector']==2]),families={str(f):agg([x for x in active if x['family']==f]) for f in range(8)},active_pairs=sum(all(pick(f,m,o,s)['ok'] for s in range(2)) for f,m,o in itertools.product(range(8),range(2),range(2))),mapping_quartets=sum(all(pick(f,m,o,s)['ok'] for m,s in itertools.product(range(2),repeat=2)) for f,o in itertools.product(range(8),range(2))),all_active_families=sum(all(pick(f,m,o,s)['ok'] for m,o,s in itertools.product(range(2),repeat=3)) for f in range(8)))
  if t in ('stock','routed'):
   groups[t]['active_value_source']=collections.Counter('unparsed' if x['answer'] is None else 'licensed' if x['ok'] else 'unlicensed_device' if x['answer'] in x['devices'] else 'ledger' if x['answer']==x['ledger'] else 'spectator' if x['answer']==x['spectator'] else 'unknown' if x['answer']=='unknown' else 'other' for x in active)
   groups[t]['active_same_number_in_pair']=sum(pick(f,m,o,0)['answer']==pick(f,m,o,1)['answer'] is not None for f,m,o in itertools.product(range(8),range(2),range(2)))
 joint=sum(all(by[f'{f}:{m}:{o}:{s}:{t}']['ok'] for m,o,s,t in itertools.product(range(2),range(2),range(3),('stock','ledger','spectator'))) for f in range(8))
 dump(P/(stem+'_scores.json'),dict(groups=groups,joint_full_families=joint));print(json.dumps({t:{k:v for k,v in q.items() if k!='families'} for t,q in groups.items()},indent=2));print('Joint full families',joint)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['freeze','run','score']);globals()[ap.parse_args().command]()

