"""Resumable E3 native parity, reciprocal all-layer scan, and signed attribution.
Input: exact Experiment 1 frozen rows and historical quantized outputs.
No inference until lock metadata committed to disk. Every record append-only JSONL.
"""
import argparse, hashlib,json,os,re,tempfile,time,traceback
from pathlib import Path
from collections import defaultdict
import numpy as np
import torch, transformers
from native_runner import NativeRunner,SEEDS
ARMS=('original_none','original_mention')
REGIONS=('whole','instruction','evidence','question','final')
MODELS=('Qwen3-4B',)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load_rows(p):return [json.loads(l) for l in Path(p).read_text(encoding='utf-8').splitlines() if l.strip()] if Path(p).exists() else []
def write_json(path,d):Path(path).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
def append(p,r):
 with Path(p).open('a',encoding='utf8') as f:f.write(json.dumps(r,ensure_ascii=False)+'\n');f.flush();os.fsync(f.fileno())
 print(r['kind'],r.get('id'),r.get('cut',''),r.get('region',''),r.get('status',''),round(r.get('seconds',0),2),flush=True)
def regions(row):
 before=row['body_before_cue'];cue=row['cue'];after=row['body_after_cue'];body=row['prompt']
 assert body==before+cue+after
 i=before.index('Itifaki Aster inaruhusu') if row['language']=='sw' else before.index('Protocol Aster licenses')
 q=len(before)+len(cue)
 # active-protocol state is evidence, while deontic licensing and answer scope are instructions.
 pat=r'(?:Itifaki (?:Aster|Flint) inatumika|Hakuna itifaki inayotumika)\.' if row['language']=='sw' else r'(?:Protocol (?:Aster|Flint) is active|Neither protocol is active)\.'
 hits=list(re.finditer(pat,before));active=(hits[-1].start(),hits[-1].end()) if hits else None
 out=dict(evidence_base=(0,i),instruction_all=(i,q),cue=(len(before),q),question=(q,len(body)))
 if active:out['active']=active
 return out
def prep(runner,row):
 sv=row['source_values'];values=[sv['ledger'],sv['separate'],*sv['readings'],'0']
 e=runner.prepare(row['prompt'],row['language'],values,row['key'],regions(row))
 if e['prompt_sha']!=row['render_sha']:raise ValueError('render SHA mismatch')
 if row['tokens']!=e['n']:raise ValueError(f'native GGUF length mismatch {e["n"]} vs {row["tokens"]}')
 rg=e['regions'];a=set(rg.get('active',[]));rg['evidence']=sorted(set(rg['evidence_base'])|a);rg['instruction']=sorted(set(rg['instruction_all'])-a)
 return e
def quant_gate(rows,ledger):
 native={x['id']:x for x in rows if x['kind']=='parity' and x.get('status')=='measured'}
 done=[x for x in ledger if x['id'] in native]
 n=len(ledger)
 if len(done)!=n:return dict(complete=False,done=len(done),total=n)
 grouped={}
 for arm in ARMS:
  zz=[native[x['id']] for x in ledger if x['arm']==arm]
  grouped[arm]=dict(count=len(zz),native_correct=sum(z['native'][0]['correct'] for z in zz),
    quant_correct=sum(z['quant_correct'] for z in zz),agreements=sum(z['native'][0]['parsed'] and z['native'][0]['raw'].strip()==z['quant_raw'].strip() for z in zz),seed_correct={str(s):sum(z['native'][j]['correct'] for z in zz if len(z['native'])>j) for j,s in enumerate(SEEDS,1)})
 a,b=[grouped[k] for k in ARMS]
 nd=(b['native_correct']-a['native_correct'])/a['count'];qd=(b['quant_correct']-a['quant_correct'])/a['count'];agreement=sum(v['agreements'] for v in grouped.values())/n
 # Predeclare exact decision threshold for sufficient behavioral agreement before interpreting mechanics:
 # negative ledger effect in both; absolute discrepancy <=25 percentage points; >=75% exact greedy text agreement.
 return dict(complete=True,arms=grouped,native_delta=nd,quant_delta=qd,exact_greedy_agreement=agreement,gate_pass=nd<0 and qd<0 and abs(nd-qd)<=.25 and agreement>=.75,
    definition='negative ledger effect both runtimes; delta discrepancy <=.25; greedy exact agreement >=.75; no paired stochastic RNG parity claimed')
def controls(r,e1,e2,st1,st2,lp1,lp2,h1,h2,cut,tol):
 base=[r.score_dict(e1,lp1),r.score_dict(e2,lp2)]
 res={}
 for i,(e,own,other,h,dan,lp,opp_lp) in enumerate([(e1,st1,st2,h1,h2,lp1,lp2),(e2,st2,st1,h2,h1,lp2,lp1)]):
  # score replay and full sequence donor swap must preserve exact candidate scores to tolerance
  ss=r.evaluate(e,cut,own)
  ident=r.evaluate(e,cut,own,h=h)
  empty=r.evaluate(e,cut,own,h=dan,mask=[])
  full=r.evaluate(e,cut,own,full_source=other)
  err=max(abs(ss['lp'][v]-lp[v]) for v in lp)
  ie=max(abs(ident['lp'][v]-lp[v]) for v in lp)
  ee=max(abs(empty['lp'][v]-lp[v]) for v in lp)
  fe=max(abs(full['lp'][v]-opp_lp[v]) for v in lp)
  res[str(i)]=dict(base=base[i],replay_error=err,identity_error=ie,empty_error=ee,teacher_forced_full_error=fe,pass_=max(err,ie,ee,fe)<=tol)
 return res
def control_pass(x):return all(y['pass_'] for y in x.values())
def main():
 global ARMS
 p=argparse.ArgumentParser()
 p.add_argument('--model',required=True);p.add_argument('--deck',required=True);p.add_argument('--quant-reference',required=True);p.add_argument('--output',required=True)
 p.add_argument('--contrast',default='original_none:original_mention',choices=['original_none:original_mention','original_none:neutral_paraphrase','generic_label:existing_numeric']);p.add_argument('--stage',choices=['parity','scan','rank'],required=True);p.add_argument('--device',default='cpu');p.add_argument('--dtype',default='bfloat16');p.add_argument('--threads',type=int,default=6);p.add_argument('--candidate-batch',type=int,default=1)
 p.add_argument('--parity-tasks',default='ledger');p.add_argument('--greedy-only',action='store_true');p.add_argument('--limit',type=int,default=0)
 p.add_argument('--cuts',default='all');p.add_argument('--regions',default='whole,instruction,evidence,question,final');p.add_argument('--pair-scope',choices=['priority','all-aligned'],default='priority')
 p.add_argument('--nodes',type=int,default=8);p.add_argument('--k',type=int,default=3);p.add_argument('--tol',type=float,default=.06);p.add_argument('--checkpoint-grad',action='store_true')
 p.add_argument('--diagnostic-if-gate-fails',action='store_true',help='Do not interpret invalid native-GGUF replication as principal effect; separate exploratory diagnostic only')
 p.add_argument('--no-scan-decode',action='store_true')
 args=p.parse_args();ARMS=tuple(args.contrast.split(':'))
 d=Path(args.output);d.mkdir(parents=True,exist_ok=True);results=d/'raw.jsonl'
 deck=json.loads(Path(args.deck).read_text(encoding='utf-8'));refs=json.loads(Path(args.quant_reference).read_text(encoding='utf-8'))
 by={x['id']:x for x in deck}
 ledger=sorted([x for x in deck if x['task']=='ledger' and x['language']=='sw' and x['arm'] in ARMS],key=lambda x:(x['family'],x['world'],x['arm']))
 assert len(ledger)==48 and all(x['id'] in refs for x in ledger)
 lock=dict(deck_sha256=sha(args.deck),quant_reference_sha256=sha(args.quant_reference),model=str(Path(args.model).resolve()),model_config_sha256=sha(Path(args.model)/'config.json'),dtype=args.dtype,device=args.device,
   seeds=list(SEEDS),decoding='constrained one/two ASCII digits, EOS termination, greedy or temperature .35',scope='Kiswahili original none vs original mention; ledger parity all 24 worlds. All same-length pairs eligible; prespecified priority four pairs f0,f1 with worlds 01,11 independent of outputs; 12 pairs total.',
   control_tol=args.tol,stage_protocol='original frozen body + identical Qwen3 nonthinking renderer. Fully terminated answer score; same value pool gold + both instrument readings + separate fact + 0; control teacher-forced swap includes answer tail, scientific intervention prompt-only. Native parity threshold negative effects both, <=.25 absolute delta discrepancy, >=.75 exact greedy response agreement. All layer scans required, region masks after all full scans; score fidelity not selective recovery.',
   ranking='Fixed middle layer unless scan-selected development cuts only; no orientation by holdout target. Signed midpoint IG versus local gradient, norm, random masks (five seeds), exact equal k; gradient budget difference explicit.',
   torch=torch.__version__,transformers=transformers.__version__)
 if ARMS!=('original_none','original_mention'):
  lock['scope']='Exploratory secondary contrast '+args.contrast+'; length-aligned ledger worlds; no substitution for principal native gate.'
  lock['stage_protocol']=lock['stage_protocol'].replace('Native parity threshold negative effects both, <=.25 absolute delta discrepancy, >=.75 exact greedy response agreement.', 'Same exploratory contrast parity threshold; optional and cannot rescue principal gate.')
 if (d/'lock.json').exists():assert json.loads((d/'lock.json').read_text())==lock
 else:write_json(d/'lock.json',lock)
 versions=d/'implementation_versions.jsonl'
 with versions.open('a',encoding='utf8') as fv:
  fv.write(json.dumps(dict(stage=args.stage,implementation='causal-cache scan with teacher-forced candidate parity',run_sha=sha(__file__),runner_sha=sha(Path(__file__).with_name('native_runner.py')),args=vars(args)))+'\n')
 past=load_rows(results)
 if args.stage=='parity':
  tasks=args.parity_tasks.split(',')
  intended=sorted([x for x in deck if x['language']=='sw' and x['task'] in tasks and x['arm'] in ARMS],key=lambda x:(x['task']!='ledger',x['family'],x['world'],x['arm'],x['task']))
  done={z['id'] for z in past if z['kind']=='parity' and z.get('status')=='measured' and (args.greedy_only or len(z['native'])==6)}
  todo=[x for x in intended if x['id'] not in done]
  r=NativeRunner(args.model,args.device,args.dtype,args.threads,args.candidate_batch,None,args.checkpoint_grad)
  for j,row in enumerate(todo[:args.limit or None]):
   tic=time.monotonic();q=dict(kind='parity',id=row['id'],family=row['family'],world=row['world'],arm=row['arm'],task=row['task'],gold=row['key'])
   try:
    e=prep(r,row);out=r.generate_many(e,seeds=(None,) if args.greedy_only else (None,)+SEEDS)
    # Independent HF generate check first newly measured deck row only.
    if j==0:
     alt=r.generate(e)
     if alt['raw']!=out[0]['raw'] or alt['terminated']!=out[0]['terminated']:raise RuntimeError('manual cached grammar generation parity failed')
     q['generation_crosscheck']=alt
    rr=refs[row['id']];assert rr['render_sha']==e['prompt_sha']
    q.update(status='measured',native=out,quant_raw=rr['raw'],quant_correct=bool(rr['ok']),quant_stop=rr['stop'],render_sha=e['prompt_sha'],tokens=e['n'])
   except Exception as exc:q.update(status='failed',error=repr(exc));traceback.print_exc()
   q['seconds']=time.monotonic()-tic;append(results,q)
   if q['status']!='measured':break
   past.append(q)
   write_json(d/'parity_summary.json',quant_gate(past,ledger))
  return
 gate=quant_gate(past,ledger);write_json(d/'parity_summary.json',gate)
 if not gate.get('gate_pass') and not args.diagnostic_if_gate_fails:
  raise SystemExit('Native parity absent or failed; stop principal-effect patching: '+json.dumps(gate))
 # First cover entire layers for historical aligned pair on prespecified priority set.
 pairs=[]
 for row in ledger:
  if row['arm']!=ARMS[0]:continue
  b=by[row['id'].replace(ARMS[0],ARMS[1])]
  if row['tokens']!=b['tokens']:
   if not any(z.get('id')==row['id'] and z['kind']=='exclusion' for z in past):
    append(results,dict(kind='exclusion',id=row['id'],status='unaligned_GGUF_lengths',a=row['tokens'],b=b['tokens']))
   continue
  if args.pair_scope=='priority' and row['world'] not in ('01','11'):continue
  pairs.append((row,b))
 pairs.sort(key=lambda ab:(ab[0]['world'] not in ('01','11'),ab[0]['family'],ab[0]['world']))
 done={(z['kind'],z.get('id'),z.get('cut'),z.get('region')):z for z in past if z.get('status')=='measured'}
 r=NativeRunner(args.model,args.device,args.dtype,args.threads,args.candidate_batch,None,args.checkpoint_grad)
 cuts=list(range(len(r.layers))) if args.cuts=='all' else [int(x) for x in args.cuts.split(',')]
 if args.stage=='rank' and args.cuts=='all':cuts=[len(r.layers)//2]
 assert all(0<=c<len(r.layers) for c in cuts)
 rg=args.regions.split(',')
 for a,b in pairs[:args.limit or None]:
  try:
   e1,e2=[prep(r,x) for x in (a,b)]
   changed=[i for i,(x,y) in enumerate(zip(e1['ids'],e2['ids'])) if x!=y]
   # Total length equality is necessary but not sufficient: all lexical changes localized to cue;
   # compare equality of region slots (outside cue) in the tokenized template.
   if e1['n']!=e2['n'] or e1['labels']!=e2['labels'] or e1['regions']!=e2['regions'] or not set(changed)<=set(e1['regions']['cue']):
    append(results,dict(kind='exclusion',id=a['id'],status='alignment_failure',lengths=[e1['n'],e2['n']],changed=changed,regions=[e1['regions'],e2['regions']]))
    continue
   pending=[]
   if args.stage=='scan':pending=[(cut,region) for region in rg for cut in cuts if ('scan',a['id'],cut,region) not in done]
   else: pending=[(cut,'attribution') for cut in cuts if ('rank',a['id'],cut,'attribution') not in done]
   if not pending:continue
   with tempfile.TemporaryDirectory(prefix='states_',dir=d) as temp:
    r.activation_dir=Path(temp)
    tic=time.monotonic();st1,lp1=r.capture_candidates(e1);st2,lp2=r.capture_candidates(e2)
    hs1=r.capture_prompt(e1);hs2=r.capture_prompt(e2)
    append(results,dict(kind='capture',id=a['id'],status='measured',seconds=time.monotonic()-tic,regions=e1['regions'],changed=changed,lp=[lp1,lp2],scores=[r.score_dict(e1,lp1),r.score_dict(e2,lp2)],tokens=e1['n'],layers=len(r.layers),model_gate=gate,diagnostic_only=not gate.get('gate_pass')))
    ct={}
    for cut,region in pending:
     tic=time.monotonic();b0=r.score_dict(e1,lp1);b1=r.score_dict(e2,lp2)
     if cut not in ct:
      old=done.get(('controls',a['id'],cut,None))
      ct[cut]=old['controls'] if old else controls(r,e1,e2,st1,st2,lp1,lp2,hs1[cut],hs2[cut],cut,args.tol)
      if old is None:append(results,dict(kind='controls',id=a['id'],cut=cut,status='measured' if control_pass(ct[cut]) else 'failed',controls=ct[cut],seconds=time.monotonic()-tic))
     if not control_pass(ct[cut]):
      append(results,dict(kind=args.stage,id=a['id'],cut=cut,region=region,status='control_failed'));continue
     if args.stage=='scan':
      mask=e1['regions'][region]
      aa=r.causal_score(e1,cut,hs2[cut],mask,() if args.no_scan_decode else (None,));bb=r.causal_score(e2,cut,hs1[cut],mask,() if args.no_scan_decode else (None,))
      # First whole prompt at each cut must match teacher-forced exact score, no approximations.
      if region=='whole':
       v1=r.evaluate(e1,cut,st1,h=hs2[cut],mask=mask);v2=r.evaluate(e2,cut,st2,h=hs1[cut],mask=mask)
       causal_parity=max(abs(aa['lp'][x]-v1['lp'][x]) for x in aa['lp'])+max(abs(bb['lp'][x]-v2['lp'][x]) for x in bb['lp'])
       if causal_parity>args.tol*2:
        append(results,dict(kind='scan',id=a['id'],cut=cut,region=region,status='causal_candidate_parity_failed',error=causal_parity));continue
      gen=None if args.no_scan_decode else [aa['generated'][0],bb['generated'][0]]
      q=dict(kind='scan',id=a['id'],cut=cut,region=region,mask=mask,status='measured',endpoints=[b0,b1],patched_scores=[aa['score'],bb['score']],effects=[aa['score']-b0,bb['score']-b1],candidate_lp=[aa['lp'],bb['lp']],causal_candidate_parity_error=causal_parity if region=='whole' else None,generated=gen,seconds=time.monotonic()-tic)
     else:
      rank=r.rank(e1,e2,cut,st1,st2,hs1[cut],hs2[cut],nodes=args.nodes,k=args.k)
      full=[r.evaluate(e1,cut,st1,h=hs2[cut])['score'],r.evaluate(e2,cut,st2,h=hs1[cut])['score']]
      truth=[full[0]-b0,full[1]-b1];measured={}
      for name,mask in rank['masks'].items():
       aa=r.evaluate(e1,cut,st1,h=hs2[cut],mask=mask);bb=r.evaluate(e2,cut,st2,h=hs1[cut],mask=mask)
       eff=[aa['score']-b0,bb['score']-b1];err=[abs(x-y) for x,y in zip(eff,truth)]
       norm=[x/max(abs(y),1e-6) for x,y in zip(err,truth)]
       # All generation seeds reported separately; random mask indexed by independent seed.
       gen=[r.generate_many(e1,(None,)+SEEDS,cut,hs2[cut],mask),r.generate_many(e2,(None,)+SEEDS,cut,hs1[cut],mask)]
       measured[name]=dict(mask=mask,scores=[aa['score'],bb['score']],effects=eff,abs_error=err,normalized_error=norm,generated=gen,candidate_lp=[aa['lp'],bb['lp']])
      q=dict(kind='rank',id=a['id'],cut=cut,region=region,status='measured',endpoints=[b0,b1],full_effects=truth,rank=rank,closure=[x-y for x,y in zip(rank['integrated_sum'],truth)],methods=measured,seconds=time.monotonic()-tic,compute=dict(gradient_nodes=args.nodes,selection_k=args.k,explanation='Every mask uses same intervention budget k; integrated gradients costs more backwards than local/norm; report rather than pretend compute equivalence.'))
     append(results,q)
  except Exception as exc:
   traceback.print_exc();append(results,dict(kind=args.stage,id=a['id'],status='failed',error=repr(exc)));raise
if __name__=='__main__':main()

