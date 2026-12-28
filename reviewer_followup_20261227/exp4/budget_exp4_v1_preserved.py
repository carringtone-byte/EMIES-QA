"""Clock-bounded, separately registered EN-only E4 pilot, not full Experiment 4.
No E2 run/results paths are read. Register uses tokenizer-only structural deck.
Only native execution after explicit parent GPU window/CPU memory gate.
"""
from __future__ import annotations
import argparse, collections, datetime as dt, hashlib, json, math, os
from pathlib import Path
import random, statistics, subprocess, sys, time, traceback
from prospective_core import *
import run_exp4 as orig

HERE=Path(__file__).resolve().parent
VERSION="E4-12H-EN-PILOT-v1"
METHODS4=("signed_ig2","local_search2","norm_search4","random_search4")
DEV=("F00","F03")
TEST=("F01","F02")
SAMPLED_FAMILY="F01"
PIN="1cfa9a7208912126459214e8b04321603b3df60c"
NODES=2

class TimeBudget(RuntimeError):pass
class Clock:
    def __init__(self,root,end):
        self.root=Path(root);self.end=float(end);self.index=len(list((self.root/'events').glob('*.json')))
    def left(self):return self.end-time.time()
    def check(self,label):
        if self.left()<=10:raise TimeBudget(label)
    def event(self,label,**kw):
        self.index+=1
        json_dump(self.root/'events'/f'{self.index:06d}.json',{'event':label,'utc':dt.datetime.now(dt.timezone.utc).isoformat(),'seconds_remaining':max(0,self.left()),**kw})
    def call(self,label,f,*a,**kw):
        self.check(label); t=time.monotonic()
        self.event('start',operation=label)
        ret=f(*a,**kw)
        self.event('end',operation=label,seconds=time.monotonic()-t)
        return ret

def streaming_sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        while b:=f.read(4*1024*1024):h.update(b)
    return h.hexdigest()

def register(a):
    root=Path(a.run_dir); root.mkdir(parents=True,exist_ok=True)
    if (root/'LOCK.json').exists():raise FileExistsError('refuse to overwrite prospective lock')
    deck=read_json(a.dataset)
    if a.fixture:
        expected_dev=('F00',);expected_test=('F01',)
        if not all(z['id'].startswith('ENGINEERING:') for z in deck):raise ValueError('fixture requires synthetic deck')
    else:
        expected_dev=DEV;expected_test=TEST
        pre=read_json(Path(a.dataset).parent/'tokenizer_preflight.json')
        assert pre['status']=='tokenization_only_no_inference' and pre['pair_deck_sha256']==streaming_sha(a.dataset)
        enfreeze=read_json(HERE.parent/'exp2'/'english_only'/'freeze_manifest.json')
        assert enfreeze['status']=='ENGLISH_ONLY_PROSPECTIVE_FREEZE' and enfreeze['main_draft_sha256']==pre['source_files']['draft_deck.jsonl']
        assert pre['alignment_supplement_sha256'] is None
    selected={}
    for split,fams in [('development',expected_dev),('heldout',expected_test)]:
        chosen=[]
        for fam in fams:
            zz=[x for x in deck if x['language']=='en' and x['split']==split and x['family']==fam and x['within_family_order']==0]
            assert len(zz)==1,(fam,len(zz))
            p=orig.validate_pair(zz[0]);assert not p.get('neutral_punctuation_variant')
            chosen.append(p)
        json_dump(root/f'{split}.json',chosen);selected[split]=[x['id'] for x in chosen]
    model=Path(a.model_path)
    if not a.fixture:
        pin=read_json(model/'download_verified.json')
        assert pin['revision']==PIN and pin['repo']=='Qwen/Qwen3-4B'
    lock=dict(version=VERSION,status='fixture_only' if a.fixture else 'prospective_EN_only_pilot_not_bilingual_confirmatory',
         created_utc=dt.datetime.now(dt.timezone.utc).isoformat(),model_path=str(model.resolve()),
         model_label='RandomQwen3-fixture' if a.fixture else 'Qwen3-4B',
         source_deck_sha256=streaming_sha(a.dataset),selected=selected,
         split_sha256={k:streaming_sha(root/f'{k}.json') for k in selected},
         source_sha256={str(p.relative_to(HERE.parent)):streaming_sha(p) for p in [HERE/'budget_exp4.py',HERE/'run_exp4.py',HERE/'prospective_core.py',HERE/'shared_prefix_gradient.py',HERE.parent/'exp3'/'native_runner.py',HERE.parent/'exp3'/'benchmark_native_offload.py']},
         weights_pin_manifest_sha256=streaming_sha(model/'download_verified.json') if not a.fixture else None,
         methods=METHODS4,nodes=NODES,cut_rule='floor(3*n_layers/4), bounded to last layer input',
         token_budget=K,weighted_pass_budget=4,attribution_scope='one late cut; two development and two held-out families fixed before outcomes; not generalized',
         seeds_on_family=SAMPLED_FAMILY,seeds=SEEDS,terminal_score='log P(recipient answer+EOS) - logsumexp P(each of 8 rivals+EOS)',
         review_scope='EN independently authored, source+neutral variants unreviewed as new-family bilingual material; no SW inference or human review claim',
         heldout_access='not read by selection, no heldout full-swap effect or score informs any policy')
    json_dump(root/'LOCK.json',lock)
    print(json.dumps({'status':lock['status'],'selected':selected,'lock_sha256':streaming_sha(root/'LOCK.json')},indent=2),flush=True)

def open_lock(root):
    root=Path(root);l=read_json(root/'LOCK.json')
    assert l['version']==VERSION
    for k,v in l['split_sha256'].items():assert streaming_sha(root/f'{k}.json')==v
    for k,v in l['source_sha256'].items():assert streaming_sha(HERE.parent/k)==v,(k,'source changed')
    return l

def init(root,L,a,C):
    import psutil, torch
    sys.path.insert(0,str(HERE.parent/'exp3'))
    from native_runner import NativeRunner
    from benchmark_native_offload import verify_checkpoint,init_offload
    fixture=L['status']=='fixture_only'
    assert (a.runtime=='fixture')==fixture
    free=psutil.virtual_memory().available/2**30
    if not fixture:
        C.check('publisher hash verification')
        pinned=C.call('publisher_verify',verify_checkpoint,L['model_path'])
        assert streaming_sha(Path(L['model_path'])/'download_verified.json')==L['weights_pin_manifest_sha256']
        C.event('publisher_verified',pin=pinned)
    if a.runtime=='offload16':
        assert a.gpu_window_authorized,'GPU must be free and parent have explicitly handed over'
        assert a.gate_json,'exact offload CPU-v-GPU sentinel gate artifact required'
        gate=read_json(a.gate_json)
        assert gate.get('complete') and gate.get('numerical_score_sentinel_pass') and gate.get('behavioral_sentinel_pass')
        assert free>=9.0
        assert torch.cuda.mem_get_info()[0]/2**30>=max(5.0,a.cap_gib+.8)
        r,meta=C.call('load_offload',init_offload,L['model_path'],a.cap_gib,12.0,'float16',a.threads)
        # Accelerate-dispatched manual suffix is not validated. Direct native
        # full-forward hook only. Shared capture can still use whole native model.
        r.candidate_batch=a.candidate_batch
        backend='direct';capture='shared'; dtype='float16'
        C.event('offload_config',gate_sha256=streaming_sha(a.gate_json),meta=meta)
    else:
        dtype='float32' if a.runtime in ('cpu32','fixture') else 'bfloat16'
        min_ram=20 if dtype=='float32' else 12
        if not fixture:assert free>=min_ram,('RAM gate',free,min_ram)
        r=C.call('load_native_cpu',NativeRunner,L['model_path'],device='cpu',dtype=dtype,threads=a.threads,candidate_batch=a.candidate_batch)
        backend='shared';capture='shared'
    r.shared_verified=set();r.capture_verified=set()
    n=len(r.layers);cut=min(n-1,n*3//4)
    lock=dict(model=L['model_label'],dtype=dtype,score_backend=backend,capture_backend=capture,generation_backend='cached',analysis_scope=L['status'])
    C.event('runtime_init',runtime=a.runtime,hardware_ram_gib=free,cut=cut,n_layers=n,score_backend=backend,capture_backend=capture,candidate_batch=a.candidate_batch,temperature=.35)
    return r,lock,cut

def gen(r,e,C,label,seeds,cut=None,h=None,mask=None,rv=(),dv=()):
    x=C.call(label,r.generate_many_memo,e,seeds=tuple(seeds),cut=cut,h=h,mask=mask)
    for z in x:z['class']=classify(z['raw'],e['gold'],dv,rv)
    C.event('generation',operation=label,seed_rows=x)
    return {str(z['seed']):z for z in x}

def score(r,lock,R,cut,sr,h,C,label,mask=None,grad=False):
    z=C.call(label,orig.score_backend,r,lock,R,cut,sr,h,mask=mask,grad=grad)
    C.event('score',operation=label,margin=z['score'],candidate_logps=z['lp'],positions=mask,gradient=grad)
    return z

def distinct_rank(slots,credit):
    order=sorted(slots,key=lambda s:(-float(credit[s]),s));unique=[]
    for k in order:
        if slots[k] not in [slots[x] for x in unique]:unique.append(k)
    if len(unique)<K+3:raise ValueError('insufficient distinct mask variations')
    return unique

def search(r,lock,R,cut,sr,hD,slots,credit,method,n,pid,C):
    order=distinct_rank(slots,credit)
    if method=='random_search4':
        rng=random.Random(int(sha([pid,'budget_e4_random'])[:16],16))
        masks=[list(x) for x in rng.sample(list(itertools.combinations(order,K)),n)]
    else:masks=[order[:K]]+[order[:K-1]+[x] for x in order[K:K+n-1]]
    assert len(masks)==n
    trials=[]
    for i,mask in enumerate(masks):
        pos=sorted(slots[k] for k in mask)
        s=score(r,lock,R,cut,sr,hD,C,f'{pid}:{method}:search{i}',mask=pos)
        trials.append({'slots':mask,'positions':pos,'score':s['score']})
    floor=min(t['score'] for t in trials)-1
    values={s:max([t['score'] for t in trials if slots[s] in t['positions']] or [floor]) for s in slots}
    return values,trials

def prep(r,p,C):
    e,slots,why=orig.renders_and_prepare(r,p)
    if why:raise ValueError(why)
    if len(set(slots.values()))<K+3:raise ValueError('insufficient distinct trial positions')
    C.event('aligned',pair=p['id'],slots=slots,rendered={role:{t:{'prompt':q['prompt'],'ids':list(q['ids']),'gold':q['gold'],'candidate_labels':q['labels']} for t,q in rows.items()} for role,rows in e.items()})
    return e,slots

def calibrate(r,l,cut,p,C):
    import torch
    key=p['id']; meta=orig.base_meta(p,l);t0=time.monotonic()
    e,slots=prep(r,p,C);R=e['recipient']['ledger'];D=e['donor']['ledger']
    assert R['labels']==D['labels']
    # Actual native cached generation vs ordinary HF generation.
    direct=C.call(key+':direct_greedy',r.generate,R,seed=None)
    cached=gen(r,R,C,key+':memo_greedy',(None,))['None']
    C.event('generation_backend_audit',pair=key,direct=direct,cached=cached,passed=direct['ids']==cached['ids'])
    if direct['ids']!=cached['ids']:return dict(meta,status='generation_backend_parity_failed')
    hr=C.call(key+':capture_R',r.capture_prompt,R,cut);hd=C.call(key+':capture_D',r.capture_prompt,D,cut)
    baseR,auditR=C.call(key+':candidate_capture_R',orig.capture_backend,r,l,R,[cut],'en')
    baseD,auditD=C.call(key+':candidate_capture_D',orig.capture_backend,r,l,D,[cut],'en')
    C.event('capture_audit',pair=key,recipient=auditR,donor=auditD)
    if any(x.get('status')=='failed' for x in (auditR,auditD)):return dict(meta,status='capture_parity_failed',capture_audit=[auditR,auditD])
    sr,sd,control=C.call(key+':identity_empty_full_teacher',orig.capture_control,r,R,D,cut,hr,hd,l,baseR,baseD)
    C.event('native_controls',pair=key,control=control)
    if not control['pass']:return dict(meta,status='development_controls_failed',control=control)
    # For shared suffix path, validate actual direct score and gradient at
    # endpoint/interior and sparse replay. No fixture result substituted.
    audit=C.call(key+':actual_shared_audit',orig.shared_audit,r,l,R,cut,sr,hr,hd,'en',mask_positions=sorted(set(slots.values()))[:K])
    C.event('shared_attribution_audit',pair=key,audit=audit)
    if audit.get('status')=='failed':return dict(meta,status='shared_backend_parity_failed',audit=audit)
    delta=hd.float()-hr.float()
    credits={};cost={}
    def count_before():return time.monotonic(),dict(r.counts)
    def count_end(before,grad,fw,trials=()):
        t,n=before;return dict(gradient_calls=grad,exact_mask_score_calls=fw,weighted_forward_backward_pass_proxy=2*grad+fw,actual_seconds=time.monotonic()-t,actual_count_delta={k:v-n.get(k,0) for k,v in r.counts.items() if v!=n.get(k,0)},trials=list(trials))
    def as_credit(g):return {slot:float(g[pos]) for slot,pos in slots.items()}
    bt=count_before();signed=torch.zeros(hr.shape[0])
    for node in (.25,.75):
        data=score(r,l,R,cut,sr,hr.float()+node*delta,C,f'{key}:IG:{node}',grad=True)
        signed+=(data['grad']*delta).sum(-1)/2
    credits['signed_ig2']=as_credit(signed);cost['signed_ig2']=count_end(bt,2,0)
    bt=count_before()
    local=score(r,l,R,cut,sr,hr,C,key+':local',grad=True)
    c=as_credit((local['grad']*delta).sum(-1))
    credits['local_search2'],trial=search(r,l,R,cut,sr,hd,slots,c,'local_search2',2,key,C)
    cost['local_search2']=count_end(bt,1,2,trial)
    norm=as_credit(torch.linalg.vector_norm(delta,dim=-1))
    for m in ('norm_search4','random_search4'):
        bt=count_before()
        credits[m],trial=search(r,l,R,cut,sr,hd,slots,norm,m,4,key,C)
        cost[m]=count_end(bt,0,4,trial)
    C.event('development_compute',pair=key,cost=cost)
    return dict(meta,status='measured',slots=slots,credits=credits,control=control,shared_audit=audit,cut=cut,compute_budget=cost,seconds=time.monotonic()-t0)

def freeze(root,L):
    # Only registered development file and its traces are opened.
    rows=read_json(root/'development.json');ids={p['id'] for p in rows}
    traces=[read_json(root/'development_results'/f'{sha(i)}.json') for i in sorted(ids)]
    assert {z['id'] for z in traces}==ids and all(z['split']=='development' for z in traces)
    out=root/'FROZEN_POLICY.json'
    if out.exists():return read_json(out)
    if not all(z['status']=='measured' for z in traces):
        seal=dict(status='no_eligible_complete_development_battery',policies={})
    else:
        common=set.intersection(*(set(z['slots']) for z in traces))
        pol={}
        for m in METHODS4:
            ranks=[]
            for z in traces:
                vals=z['credits'][m];rank={}
                for x in common:
                    lower=sum(vals[j]<vals[x] for j in common)
                    equal=sum(vals[j]==vals[x] for j in common)
                    rank[x]=(lower+.5*(equal-1))/max(1,len(common)-1)
                ranks.append(rank)
            avg={s:statistics.mean(v[s] for v in ranks) for s in common}
            chosen=[]
            for s in sorted(common,key=lambda s:(-avg[s],s)):
                if all(all(z['slots'][s]!=z['slots'][q] for q in chosen) for z in traces):chosen.append(s)
                if len(chosen)==K:break
            if len(chosen)!=K:break
            pol[m]={'slots':chosen,'cut':traces[0]['cut'],'family_mean_percentile':{s:avg[s] for s in chosen}}
        assert len({z['cut'] for z in traces})==1
        seal=dict(status='sealed' if len(pol)==len(METHODS4) else 'common_distinct_slots_unavailable',policies=pol)
    seal.update(lock_sha256=streaming_sha(root/'LOCK.json'),development_trace_sha256={z['id']:sha(z) for z in traces},
       selected_without_heldout=True,expected_dev=sorted(ids),created_utc=dt.datetime.now(dt.timezone.utc).isoformat())
    json_dump(out,seal);return seal

def heldout(r,l,cut,p,policy,C):
    # No held-out full swap read until after policy seal. Here full teacher
    # control is computed only as numerical validation, not for selection.
    key=p['id'];meta=orig.base_meta(p,l);e,slots=prep(r,p,C)
    seeds=[None,*SEEDS] if p['family']==SAMPLED_FAMILY else [None]
    rv,dv=p['recipient_values'],p['donor_values']
    base={}
    for role in ('recipient','recipient_neutral','donor','control'):
        base[role]={}
        for task in TASKS:
            z=e[role][task];own=role in ('donor','control')
            if own:z={**z,'gold':str(p[role][task]['key'])}
            base[role][task]=gen(r,z,C,f'{key}:{role}:{task}:base',seeds,rv=dv if own else rv,dv=rv if own else dv)
    caches={};ledger_controls={}
    for task in TASKS:
        R,D,S=[e[role][task] for role in ('recipient','donor','control')]
        if R['labels']!=D['labels'] or R['labels']!=S['labels']:return [dict(meta,status='candidate_unaligned',task=task,base=base)]
        hr=C.call(key+':'+task+':capture_R',r.capture_prompt,R,cut)
        hd=C.call(key+':'+task+':capture_D',r.capture_prompt,D,cut)
        hs=C.call(key+':'+task+':capture_S',r.capture_prompt,S,cut)
        # Full-score controls on the ledger task; collateral tasks are
        # actual generated outcomes with exact identity+empty token control.
        if task=='ledger':
            cr,auditR=C.call(key+':heldout_capture_R',orig.capture_backend,r,l,R,[cut],'en',False)
            cd,auditD=C.call(key+':heldout_capture_D',orig.capture_backend,r,l,D,[cut],'en',False)
            if any(z.get('status')=='failed' for z in (auditR,auditD)):return [dict(meta,status='heldout_capture_parity_failed',base=base,audits=[auditR,auditD])]
            sr,sd,ledger_controls=C.call(key+':heldout_identity_empty_full_teacher',orig.capture_control,r,R,D,cut,hr,hd,l,cr,cd)
            C.event('heldout_ledger_controls',pair=key,controls=ledger_controls)
            if not ledger_controls['pass']:return [dict(meta,status='heldout_ledger_controls_failed',base=base,controls=ledger_controls)]
        else:sr=None
        empty=gen(r,R,C,key+':'+task+':empty',seeds,cut,hd,[],rv,dv)
        if any(empty[str(s)]['ids']!=base['recipient'][task][str(s)]['ids'] for s in seeds):
            return [dict(meta,status='heldout_empty_generation_failed',task=task,base=base,empty=empty)]
        caches[task]=(R,hr,hd,hs,sr)
    rows=[]
    for m in METHODS4:
        q=policy[m]; assert q['cut']==cut
        pos,err=compile_positions(q,slots)
        if err:rows.extend(dict(meta,status=err,method=m,seed='greedy' if s is None else s) for s in seeds);continue
        treatments={};same={};ident={};margin={}
        for task,(R,hr,hd,hs,sr) in caches.items():
            treatments[task]=gen(r,R,C,key+':'+m+':'+task+':treatment',seeds,cut,hd,pos,rv,dv)
            same[task]=gen(r,R,C,key+':'+m+':'+task+':same_condition',seeds,cut,hs,pos,rv,dv)
            ident[task]=gen(r,R,C,key+':'+m+':'+task+':identity',seeds,cut,hr,pos,rv,dv)
            if task=='ledger':
                z=score(r,l,R,cut,sr,hd,C,key+':'+m+':ledger:score',mask=pos)
                w=score(r,l,R,cut,sr,hs,C,key+':'+m+':ledger:same_score',mask=pos)
                margin=dict(treatment=z['score'],same_condition=w['score'],treatment_candidate_lp=z['lp'],same_condition_candidate_lp=w['lp'])
        for s in seeds:
            j=str(s); status='measured' if all(ident[t][j]['ids']==base['recipient'][t][j]['ids'] for t in TASKS) else 'heldout_identity_generation_failed'
            row=dict(meta,status=status,method=m,seed='greedy' if s is None else s,selector=q,positions=pos,
                     baseline={t:base['recipient'][t][j] for t in TASKS},
                     neutral_recipient={t:base['recipient_neutral'][t][j] for t in TASKS},
                     neutral_donor={t:base['donor'][t][j] for t in TASKS},mention_donor={t:base['control'][t][j] for t in TASKS},
                     intervention={t:treatments[t][j] for t in TASKS},same_condition={t:same[t][j] for t in TASKS},
                     identity={t:ident[t][j] for t in TASKS},ledger_controls=ledger_controls,margins=margin)
            rows.append(row)
    return rows

def summarize(root):
    root=Path(root);L=open_lock(root)
    dev=[read_json(p) for p in (root/'development_results').glob('*.json')]
    rows=[z for p in (root/'heldout_results').glob('*.json') for z in read_json(p)]
    status=read_json(root/'status.json') if (root/'status.json').exists() else {}
    s=summary(rows);s.update(scope=L['status'],status=status,registered=L['selected'],development_attempted=len(dev),development_measured=sum(z['status']=='measured' for z in dev),
          heldout_attempted=len({z['id'] for z in rows}),heldout_measured_families=len({z['id'] for z in rows if z['status']=='measured'}),
          raw_rows=len(rows),note='Two development/two heldout pilot families; no population claim; seed robustness only F01. Complete outcomes and raw partial operations stored separately. Physical compute not assumed equal from theoretical pass budget.')
    json_dump(root/'summary.json',s);return s

def worker(a):
    root=Path(a.run_dir);L=open_lock(root);C=Clock(root,a.end_epoch)
    if (root/'status.json').exists() and read_json(root/'status.json').get('state')=='complete':
        raise RuntimeError('complete run already exists')
    for folder in ('development_results','heldout_results'): (root/folder).mkdir(exist_ok=True)
    # Runtime must not change across resumes.
    cfg=dict(runtime=a.runtime,threads=a.threads,candidate_batch=a.candidate_batch,gate_json_sha256=streaming_sha(a.gate_json) if a.gate_json else None,cap_gib=a.cap_gib)
    cr=root/'RUNTIME_LOCK.json'
    if cr.exists():assert read_json(cr)==cfg
    else:json_dump(cr,cfg)
    try:
        r,l,cut=init(root,L,a,C)
        for p in read_json(root/'development.json'):
            dest=root/'development_results'/f'{sha(p["id"])}.json'
            if dest.exists():continue
            C.check('development');out=calibrate(r,l,cut,p,C);json_dump(dest,out)
            C.event('dev_commit',id=p['id'],status=out['status'])
        pol=freeze(root,L)
        if pol['status']!='sealed':
            json_dump(root/'status.json',{'state':'stopped_no_eligible_policy','reason':pol['status']});summarize(root);return
        assert pol['selected_without_heldout'] and pol['lock_sha256']==streaming_sha(root/'LOCK.json')
        for p in read_json(root/'heldout.json'):
            C.check('heldout')
            dest=root/'heldout_results'/f'{sha(p["id"])}.json'
            if dest.exists():continue
            out=heldout(r,l,cut,p,pol['policies'],C);json_dump(dest,out)
            C.event('heldout_commit',id=p['id'],counts=dict(collections.Counter(z['status'] for z in out)))
        json_dump(root/'status.json',{'state':'complete','note':'registered pilot battery attempted, not full E4'})
    except TimeBudget as e:
        json_dump(root/'status.json',{'state':'time_budget_stop','operation':str(e)})
    except Exception as e:
        json_dump(root/'status.json',{'state':'runtime_or_control_error','error':repr(e),'traceback':traceback.format_exc()})
        raise
    finally:summarize(root)

def run(a):
    root=Path(a.run_dir);open_lock(root)
    hard=dt.datetime.fromisoformat(a.hard_stop_utc.replace('Z','+00:00')).timestamp()
    end=min(time.time()+a.budget_minutes*60,hard)
    if end<=time.time()+20:raise ValueError('deadline already reached/insufficient time')
    cmd=[sys.executable,'-u',str(__file__),'worker','--run-dir',str(root),'--runtime',a.runtime,'--threads',str(a.threads),'--candidate-batch',str(a.candidate_batch),'--cap-gib',str(a.cap_gib),'--end-epoch',str(end)]
    if a.gpu_window_authorized:cmd+=['--gpu-window-authorized']
    if a.gate_json:cmd+=['--gate-json',a.gate_json]
    with (root/'worker.log').open('ab') as f:
        child=subprocess.Popen(cmd,stdout=f,stderr=subprocess.STDOUT,cwd=HERE)
        try:code=child.wait(timeout=max(1,end-time.time()))
        except subprocess.TimeoutExpired:
            child.kill();child.wait(timeout=30)
            json_dump(root/'status.json',{'state':'hard_budget_watchdog_kill','pid':child.pid,'deadline_utc':dt.datetime.fromtimestamp(end,dt.timezone.utc).isoformat(),'note':'Atomic completed pairs and individual operations retained; incomplete pair not counted.'})
            code=124
    summarize(root)
    print('worker exit',code,read_json(root/'status.json'),flush=True)
    if code not in (0,124):raise SystemExit(code)

def main():
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='stage',required=True)
    q=sub.add_parser('register');q.add_argument('--dataset',required=True);q.add_argument('--run-dir',required=True);q.add_argument('--model-path',required=True);q.add_argument('--fixture',action='store_true')
    for stage in ('worker','run'):
        q=sub.add_parser(stage);q.add_argument('--run-dir',required=True);q.add_argument('--runtime',choices=['cpu32','cpu16','offload16','fixture'],required=True);q.add_argument('--threads',type=int,default=4);q.add_argument('--candidate-batch',type=int,default=1);q.add_argument('--cap-gib',type=float,default=4.0);q.add_argument('--gate-json');q.add_argument('--gpu-window-authorized',action='store_true')
        if stage=='worker':q.add_argument('--end-epoch',type=float,required=True)
        else:q.add_argument('--budget-minutes',type=float,default=165);q.add_argument('--hard-stop-utc',default='2026-12-28T08:25:00Z')
    q=sub.add_parser('summarize');q.add_argument('--run-dir',required=True)
    a=p.parse_args()
    if a.stage=='summarize':summarize(a.run_dir)
    else:globals()[a.stage](a)
if __name__=='__main__':main()
