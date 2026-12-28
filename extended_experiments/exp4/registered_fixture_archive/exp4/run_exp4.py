"""Prospective attribution and value-disjoint recovery.
Usage: run_exp4.py register ... ; calibrate ... ; freeze ... ; heldout ... ; summarize ...
No weights download. NativeRunner from exp3 is copied and fingerprinted into locked run.
"""
from __future__ import annotations
import argparse
import collections
import hashlib
import inspect
import json
import math
import os
from pathlib import Path
import re
import shutil
import sys
import time
from prospective_core import *

HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent/'exp3'/'native_runner.py'

def get_model_hashes(model):
    p=Path(model)
    if not p.is_dir():raise ValueError('Native model must be local and present')
    files=sorted([x for x in p.iterdir() if x.is_file() and x.suffix in {'.safetensors','.bin','.json','.model','.txt'}],key=lambda x:x.name)
    if not any(x.suffix in {'.safetensors','.bin'} for x in files):raise FileNotFoundError('Native weights absent')
    result=[]
    for f in files:
        print('fingerprint:',f.name,flush=True)
        # Full file hash verifies archived pinned checkpoint; no downloads.
        h=hashlib.sha256()
        with f.open('rb') as stream:
            while b:=stream.read(4*1024*1024):h.update(b)
        result.append({'name':f.name,'sha256':h.hexdigest(),'bytes':f.stat().st_size})
    return result

def dataset_read(path):
    p=Path(path);return read_jsonl(p) if p.suffix=='.jsonl' else read_json(p)

def validate_pair(pair):
    req={'id','family','language','split','recipient','donor','control','recipient_values','donor_values'}
    if not req<=pair.keys():raise ValueError(('missing pair keys',pair.get('id'),sorted(req-pair.keys())))
    if pair['split']=='development' and pair['family'] not in DEV_IDS:raise ValueError('heldout leakage in dev split')
    if pair['split']=='heldout' and pair['family'] not in HELDOUT_IDS:raise ValueError('dev in heldout split')
    if pair['split'] not in ('development','heldout'):raise ValueError('unknown split')
    rv={str(x) for x in pair['recipient_values']};dv={str(x) for x in pair['donor_values']}
    if rv & dv or '0' in rv|dv or len(rv)!=4 or len(dv)!=4:raise ValueError(('not value disjoint',pair['id'],rv,dv))
    for role in ('recipient','donor','control'):
        for task in TASKS:
            case=pair[role][task]
            assert {'prompt','key','spans'}<=case.keys(),(pair['id'],role,task)
            assert str(case['key']) in ((rv if role=='recipient' else dv)|{'0'})
            for key,ab in case['spans'].items():
                if len(ab)!=2 or not 0<=ab[0]<=ab[1]<=len(case['prompt']):raise ValueError('invalid char spans')
    for t in TASKS:
        assert str(pair['donor'][t]['key'])==str(pair['control'][t]['key'])
    return pair

def register(a):
    root=Path(a.run_dir)
    if (root/'LOCK.json').exists():raise FileExistsError('Registration already exists; do not overwrite')
    ds=dataset_read(a.dataset)
    if not ds:raise ValueError('Empty dataset')
    for p in ds:validate_pair(p)
    if len({p['id'] for p in ds})!=len(ds):raise ValueError('Duplicate pair IDs')
    # Preflight certified human review. Engineering pilots explicitly separate.
    review=read_json(a.review_record) if a.review_record else {}
    if not a.draft and (review.get('status')!='human_review_complete' or review.get('dataset_sha256')!=file_sha(a.dataset)):
        raise ValueError('Actual review record for this exact pair dataset is required; --draft is engineering only')
    for lang in a.languages:
        for split,required in [('development',DEV_IDS),('heldout',HELDOUT_IDS)]:
            found={p['family'] for p in ds if p['split']==split and p['language']==lang}
            if not a.draft and found!=set(required):raise ValueError((lang,split,'absent families',sorted(set(required)-found)))
    root.mkdir(parents=True,exist_ok=True)
    runtime=Path(a.runtime or RUNTIME)
    shutil.copyfile(runtime,root/'native_runner_locked.py')
    split_hashes={};selected_punctuation=False;selected_ids=[]
    for split in ('development','heldout'):
        p=[x for x in ds if x['split']==split and x['language'] in a.languages]
        # Independent family first before additional world/reciprocal design cases.
        p=sorted(p,key=lambda r:(r.get('within_family_order',0),r['language'],r['family'],r['id']))
        if a.max_per_family:
            seen=collections.Counter()
            selected=[]
            for r in p:
                k=(r['language'],r['family'])
                if seen[k]<a.max_per_family:
                    selected.append(r);seen[k]+=1
            p=selected
        selected_punctuation=selected_punctuation or any(x.get('neutral_punctuation_variant') for x in p)
        selected_ids.extend(x['id'] for x in p)
        json_dump(root/f'{split}.json',p)
        split_hashes[split]=file_sha(root/f'{split}.json')
    if review.get('selected_pair_ids') is not None and sorted(selected_ids)!=sorted(review['selected_pair_ids']):
        raise ValueError('Review receipt scope and registered pair IDs differ')
    snapshot=root/'source_snapshot';snapshot.mkdir(exist_ok=False)
    for name in ('run_exp4.py','prospective_core.py','PROTOCOL.md','shared_prefix_gradient.py','prepare_pairs.py','prepare_review_receipt.py','README.md'):
        shutil.copyfile(HERE/name,snapshot/name)
    lock={
      'status':'registered_draft_engineering_only' if a.draft else 'registered',
      'analysis_scope':'punctuation_sensitivity' if selected_punctuation else 'primary_strict_alignment',
      'dataset_sha256':file_sha(a.dataset),'split_file_sha256':split_hashes,
      'model':a.model,'model_path':str(Path(a.model_path).resolve()),'model_hashes':get_model_hashes(a.model_path),
      'device':a.device,'dtype':a.dtype,'threads':a.threads,'languages':a.languages,
      'candidate_batch':a.candidate_batch,'checkpoint_grad':a.checkpoint_grad,'generation_backend':a.generation_backend,'score_backend':a.score_backend,'capture_backend':a.capture_backend,'same_cut_sensitivity':a.same_cut_sensitivity,
      'shared_prefix_sha256':file_sha(HERE/'shared_prefix_gradient.py') if ('shared' in (a.score_backend,a.capture_backend)) else None,
      'nodes':4,'mask_size':K,'seeds':list(SEEDS),'greedy':True,'temperature':.35,
      'core_sha256':file_sha(HERE/'prospective_core.py'),'runner_sha256':file_sha(HERE/'run_exp4.py'),
      'native_runtime_sha256':file_sha(root/'native_runner_locked.py'),
      'protocol_sha256':file_sha(HERE/'PROTOCOL.md'),'review_record':review,
      'cap_per_family':a.max_per_family,
      'created_unix':time.time(),
    }
    json_dump(root/'LOCK.json',lock)
    print('registered:',root,lock['status'],flush=True)

def open_lock(root):
    root=Path(root); lock=read_json(root/'LOCK.json')
    for file,expected in [('development.json',lock['split_file_sha256']['development']),('heldout.json',lock['split_file_sha256']['heldout']),('native_runner_locked.py',lock['native_runtime_sha256'])]:
        # Held-out bytes hashed for immutable provenance; contents never loaded in calibration.
        assert file_sha(root/file)==expected,('changed locked file',file)
    assert file_sha(HERE/'prospective_core.py')==lock['core_sha256']
    assert file_sha(HERE/'PROTOCOL.md')==lock['protocol_sha256']
    assert file_sha(HERE/'run_exp4.py')==lock['runner_sha256']
    if 'shared' in (lock.get('score_backend'),lock.get('capture_backend')):assert file_sha(HERE/'shared_prefix_gradient.py')==lock['shared_prefix_sha256']
    return lock

def init_runner(root,lock):
    import importlib.util
    spec=importlib.util.spec_from_file_location('native_runner_locked',str(Path(root)/'native_runner_locked.py'))
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    r=mod.NativeRunner(lock['model_path'],device=lock['device'],dtype=lock['dtype'],threads=lock['threads'],candidate_batch=lock['candidate_batch'],checkpoint_grad=lock['checkpoint_grad'])
    r.shared_verified=set();r.capture_verified=set()
    return r

def renders_and_prepare(r,p):
    e={};renders={}
    values=sorted({str(v) for v in p['recipient_values']+p['donor_values']+['0']},key=int)
    for d in ('recipient','donor','control'):
        e[d]={};renders[d]={}
        for task in TASKS:
            x=p[d][task]
            gold=str(p['recipient'][task]['key']) # recipient-correct objective for every replay; all candidates include donor values
            a=r.prepare(x['prompt'],p['language'],values,gold)
            text=a['prompt'];start=text.rfind(x['prompt'])
            assert start>=0
            offsets=r.t(text,add_special_tokens=False,return_offsets_mapping=True).offset_mapping
            spans={name:(start+lo,start+hi) for name,(lo,hi) in x['spans'].items()}
            renders[d][task]={'text':text,'ids':a['ids'],'offsets':offsets,'spans':spans}
            e[d][task]=a
    slots,reason=candidate_slots(renders)
    # Exact matched neutral cue on recipient's own values: no new authored text.
    # Needed only for held-out unpatched baseline, never for mask calibration.
    e['recipient_neutral']={}
    for t in TASKS:
        R=p['recipient'][t];D=p['donor'][t]
        lo,hi=R['spans']['cue'];a,b=D['spans']['cue']
        neutral_body=R['prompt'][:lo]+D['prompt'][a:b]+R['prompt'][hi:]
        e['recipient_neutral'][t]=r.prepare(neutral_body,p['language'],values,str(R['key']))
    return e,slots,reason

def tol(lock):
    return .02 if lock['dtype'] in ('float16','bfloat16') else .002

def base_meta(p,lock):
    return {'id':p['id'],'family':p['family'],'language':p['language'],'model':lock['model'],'split':p['split'],'world':p.get('world'),'pair_sha256':sha(p),'analysis_scope':lock.get('analysis_scope','primary_strict_alignment'),'neutral_extended_index':p.get('neutral_extended_index'),'neutral_punctuation_variant':bool(p.get('neutral_punctuation_variant')),'literal_boundary_audit':p.get('literal_boundary_audit')}

def capture_control(r,recipient,donor,cut,hR,hD,lock,recipient_cache=None,donor_cache=None):
    """Only invoked on dev, or heldout after frozen selection. Full-state parity is not target selection."""
    sr,lr=recipient_cache if recipient_cache is not None else r.capture_candidates(recipient,cut)
    sd,ld=donor_cache if donor_cache is not None else r.capture_candidates(donor,cut)
    base=r.score_dict(recipient,lr)
    identity=r.evaluate(recipient,cut,sr,h=hR)['score']
    empty=r.evaluate(recipient,cut,sr,h=hD,mask=[])['score']
    donor_native=r.score_dict(recipient,ld)
    teacher=r.evaluate(recipient,cut,sr,full_source=sd)['score']
    errors={'identity':abs(identity-base),'empty':abs(empty-base),'full_teacher':abs(teacher-donor_native)}
    return sr,sd,{'native_score':base,'identity':identity,'empty':empty,'full_teacher':teacher,'donor_native_score_same_objective':donor_native,'max_error':max(errors.values()),'errors':errors,'threshold':tol(lock),'pass':max(errors.values())<=tol(lock)}

def capture_backend(r,lock,e,cuts,lang,allow_initial_audit=True):
    if lock.get('capture_backend')!='shared':
        x=r.capture_candidates(e,cuts)
        return x,{'status':'direct'}
    from shared_prefix_gradient import capture_candidates_shared,verify_capture_shared,verify_capture_one
    low=lock['dtype'] in ('float16','bfloat16')
    state_tol=.02 if low else 1e-4
    rel_tol=.005 if low else 1e-5
    if lang not in r.capture_verified and allow_initial_audit:
        gate,_,x=verify_capture_shared(r,e,cuts,score_tol=tol(lock),state_tol=state_tol)
        # Candidate LP must pass, and absolute OR relative state error tolerance.
        gate['pass']=gate['max_candidate_lp_error']<=tol(lock) and (max(gate['state_max_errors'].values())<=state_tol or max(gate['state_relative_L2_errors'].values())<=rel_tol)
        gate['status']='passed_full_native_capture_audit' if gate['pass'] else 'failed'
        gate['relative_tol']=rel_tol
        if gate['pass']:r.capture_verified.add(lang)
        return x,gate
    x=capture_candidates_shared(r,e,cuts)
    gate=verify_capture_one(r,e,cuts,*x,score_tol=tol(lock),state_tol=state_tol,relative_tol=rel_tol)
    gate['status']='passed_gold_native_capture_audit' if gate['pass'] else 'failed'
    return x,gate

def score_backend(r,lock,e,cut,states,h,mask=None,grad=False):
    if lock.get('score_backend')!='shared':return r.evaluate(e,cut,states,h=h,mask=mask,grad=grad)
    from shared_prefix_gradient import shared_prefix_evaluate
    try:return shared_prefix_evaluate(r,e,cut,states,h,grad=grad,mask=mask)
    except ValueError as exc:
        if mask is not None and not grad and str(exc).startswith('Candidate-specific prompt state spread'):
            r.counts['shared_mask_fallback']+=1
            return r.evaluate(e,cut,states,h=h,mask=mask,grad=False)
        raise

def shared_audit(r,lock,e,cut,states,hR,hD,lang,audit_gradient=True,mask_positions=None):
    if lock.get('score_backend')!='shared':return {'status':'direct'}
    from shared_prefix_gradient import shared_prefix_evaluate,verify_shared
    scorepar=[]
    for a in (0.,1.):
        h=hR.float()+a*(hD.float()-hR.float())
        v=r.evaluate(e,cut,states,h=h)
        w=shared_prefix_evaluate(r,e,cut,states,h)
        scorepar.append(max(abs(v['lp'][k]-w['lp'][k]) for k in v['lp']))
    outcome={'status':'passed' if max(scorepar)<=tol(lock) else 'failed','score_candidate_max_errors':scorepar,'threshold':tol(lock)}
    if mask_positions:
        try:
            a=r.evaluate(e,cut,states,h=hD,mask=mask_positions)
            b=shared_prefix_evaluate(r,e,cut,states,hD,mask=mask_positions)
            err=max(abs(a['lp'][k]-b['lp'][k]) for k in a['lp'])
            outcome['partial_mask_audit']={'positions':mask_positions,'max_lp_error':err}
            if err>tol(lock):outcome['status']='failed'
        except ValueError as exc:
            if str(exc).startswith('Candidate-specific prompt state spread'):
                outcome['partial_mask_audit']={'positions':mask_positions,'direct_replay_fallback_reason':str(exc)}
            else:raise
    if audit_gradient and (lang,cut) not in r.shared_verified and outcome['status']=='passed':
        grad_audits=[]
        for a in (0.,.375):
            state=hR.float()+a*(hD.float()-hR.float())
            grad_audits.append(verify_shared(r,e,cut,states,state,score_tol=tol(lock)))
        outcome['gradient_audits']=grad_audits
        if not all(x['pass'] for x in grad_audits):outcome['status']='failed'
        else:r.shared_verified.add((lang,cut))
    return outcome

def compute_search(r,R,cut,sr,hD,slots,credit,method,n_calls,pair_id,lock):
    """Wider dev-only exact search with equal attribution-call cap.
    Pure local uses one backward and has three forward replays left; norm
    and random have four. Score every tried mask with recipient margin.
    """
    order=sorted(slots,key=lambda slot:(-credit.get(slot,0.),slot))
    unique=[]
    for slot in order:
        if not any(slots[slot]==slots[x] for x in unique):unique.append(slot)
    if len(unique)<K:raise ValueError('Too few distinct positions')
    choices=[]
    if method=='random_compute':
        g=random.Random(int(sha([pair_id,cut,SEEDS[0]])[:16],16))
        combos=list(itertools.combinations(unique,K))
        choices=[list(z) for z in g.sample(combos,min(n_calls,len(combos)))]
    else:
        # Top three, then swap the lowest-ranked member with the next wider
        # candidates. If pool is small, log reduced distinct-call coverage.
        choices=[unique[:K]]+[unique[:K-1]+[x] for x in unique[K:K+n_calls-1]]
    tries=[]
    for mask in choices:
        pos=sorted(slots[x] for x in mask)
        sc=score_backend(r,lock,R,cut,sr,hD,mask=pos)['score']
        tries.append({'slots':mask,'positions':pos,'score':sc})
    floor=min(t['score'] for t in tries)-1.
    by={slot:floor for slot in slots}
    for slot in slots:
        vals=[t['score'] for t in tries if slots[slot] in t['positions']]
        if vals:by[slot]=max(vals)
    return by,tries

def calibrate_pair(r,p,lock):
    import torch
    start=time.monotonic();cnt=dict(r.counts);meta=base_meta(p,lock)
    try:e,slots,reason=renders_and_prepare(r,p)
    except (ValueError,AssertionError,NotImplementedError) as ex:return dict(meta,status='preparation_failed',reason=str(ex))
    if reason:return dict(meta,status='unaligned',reason=reason)
    R=e['recipient']['ledger'];D=e['donor']['ledger']
    if R['labels']!=D['labels']:return dict(meta,status='candidate_unaligned')
    cuts=cut_ids(len(r.layers));credits={};controls={};compute={}
    if lock['generation_backend']=='cached':
        a=r.generate(R,seed=None); b=r.generate_many(R,seeds=(None,))[0]
        if a['ids']!=b['ids']:
            return dict(meta,status='generation_backend_parity_failed',direct=a,cached=b)
    all_hr=r.capture_prompt(R,cuts);all_hd=r.capture_prompt(D,cuts)
    baseR,capR=capture_backend(r,lock,R,cuts,p['language'])
    if capR['status']=='failed':return dict(meta,status='shared_capture_parity_failed',capture_audit={'recipient':capR})
    baseD,capD=capture_backend(r,lock,D,cuts,p['language'])
    capture_audit={'recipient':capR,'donor':capD}
    if capR['status']=='failed' or capD['status']=='failed':
        return dict(meta,status='shared_capture_parity_failed',capture_audit=capture_audit)
    for cut in cuts:
        hR=all_hr[cut];hD=all_hd[cut]
        sr,sd,ctrl=capture_control(r,R,D,cut,hR,hD,lock,baseR,baseD)
        controls[str(cut)]=ctrl
        if not ctrl['pass']:
            return dict(meta,status='development_controls_failed',controls=controls,slots=slots)
        controls[str(cut)]['shared_backend_audit']=shared_audit(r,lock,R,cut,sr,hR,hD,p['language'],mask_positions=sorted(set(slots.values()))[:K])
        if controls[str(cut)]['shared_backend_audit']['status']=='failed':
            return dict(meta,status='shared_backend_parity_failed',controls=controls,slots=slots)
        delta=hD.float()-hR.float()
        before_local=dict(r.counts)
        tlocal=time.monotonic()
        local=(score_backend(r,lock,R,cut,sr,hR,grad=True)['grad']*delta).sum(-1)
        local_seconds=time.monotonic()-tlocal
        delta_counts=lambda before:{k:v-before.get(k,0) for k,v in r.counts.items() if v-before.get(k,0)}
        local_counts=delta_counts(before_local)
        before_signed=dict(r.counts)
        signed=torch.zeros_like(local)
        tsigned=time.monotonic()
        for node in range(lock['nodes']):
            h=hR.float()+(node+.5)/lock['nodes']*delta
            signed+=(score_backend(r,lock,R,cut,sr,h,grad=True)['grad']*delta).sum(-1)/lock['nodes']
        signed_seconds=time.monotonic()-tsigned
        signed_counts=delta_counts(before_signed)
        norm=torch.linalg.vector_norm(delta,dim=-1)
        credits[str(cut)]={m:{slot:float(arr[pos]) for slot,pos in slots.items()} for m,arr in [('signed',signed),('local',local),('norm',norm)]}
        compute[str(cut)]={}
        G=len(R['groups']);V=len(R['values'])
        def budget(backward,score,seconds,tries=None,counts=None):
            return {'gradient_calls':backward,'score_calls':score,
              'direct_equivalent_forward_groups':(backward+score)*G,
              'direct_equivalent_candidate_backwards':backward*V,
              'direct_equivalent_candidate_sequences':(backward+score)*V,
              'actual_count_deltas':counts or {},
              'actual_backward_calls':(counts or {}).get('shared_margin_backward',0)+(counts or {}).get('backward_calls',0),
              'shared_prefix_forward_tokens':(counts or {}).get('shared_prefix_forward',0)*R['n'],
              'shared_tail_forward_tokens':(counts or {}).get('shared_prefix_forward',0)*sum(g['length']*len(g['vals']) for g in R['groups'].values()),
              'suffix_layers':len(r.layers)-cut,'total_layers':len(r.layers),
              'seconds':seconds,'tried_masks':tries or []}
        compute[str(cut)]['signed']=budget(lock['nodes'],0,signed_seconds,counts=signed_counts)
        compute[str(cut)]['local']=budget(1,0,local_seconds,counts=local_counts)
        compute[str(cut)]['norm']=budget(0,0,0.)
        compute[str(cut)]['random']=budget(0,0,0.)
        for name,source,ncalls,prior in [('local_compute','local',lock['nodes']-1,1),('norm_compute','norm',lock['nodes'],0),('random_compute','norm',lock['nodes'],0)]:
            t0=time.monotonic();before_search=dict(r.counts)
            c,tries=compute_search(r,R,cut,sr,hD,slots,credits[str(cut)][source],name,ncalls,p['id'],lock)
            search_counts=collections.Counter(delta_counts(before_search));search_counts.update(local_counts if prior else {})
            credits[str(cut)][name]=c
            compute[str(cut)][name]=budget(prior,len(tries),time.monotonic()-t0+(local_seconds if prior else 0.),tries,dict(search_counts))
        # No ranking uses full swap score; reported development-only as closure diagnostic.
        full_prompt=score_backend(r,lock,R,cut,sr,hD)['score']
        controls[str(cut)].update({'full_prompt':full_prompt,'signed_sum':float(signed.sum()),'closure_residual':float(signed.sum())-(full_prompt-ctrl['identity'])})
    return dict(meta,status='measured',slots=slots,credits=credits,controls=controls,compute_budget=compute,capture_audit=capture_audit,seconds=time.monotonic()-start,
       cost={k:v-cnt.get(k,0) for k,v in r.counts.items()})

def calibrate(a):
    root=Path(a.run_dir);lock=open_lock(root)
    rows=read_json(root/'development.json')
    out=root/'development_traces.jsonl';done={x['id'] for x in read_jsonl(out)}
    todo=[z for z in rows if z['id'] not in done]
    if a.limit is not None:todo=todo[:a.limit]
    if not todo:print('No pending development pairs.',flush=True);return
    r=init_runner(root,lock)
    # Resume completed real-model gradient gates from prior durable dev rows.
    for z in read_jsonl(out):
        for cap in z.get('capture_audit',{}).values():
            if cap.get('status')=='passed_full_native_capture_audit':r.capture_verified.add(z['language'])
        for c,ctrl in z.get('controls',{}).items():
            audit=ctrl.get('shared_backend_audit',{})
            if audit.get('status')=='passed' and audit.get('gradient_audits') and all(x['pass'] for x in audit['gradient_audits']):
                r.shared_verified.add((z['language'],int(c)))
    for n,p in enumerate(todo,1):
        print('DEV',n,len(todo),p['id'],flush=True)
        z=calibrate_pair(r,p,lock);append_jsonl(out,z)
        print(z['status'],z.get('seconds',''),z.get('reason',''),flush=True)

def freeze(a):
    root=Path(a.run_dir);lock=open_lock(root)
    tr=read_jsonl(root/'development_traces.jsonl')
    expected=read_json(root/'development.json')
    ids={x['id'] for x in expected}
    if {x['id'] for x in tr}!=ids:raise ValueError('Must attempt every registered development pair before freezing')
    if len(tr)!=len(ids):raise ValueError('Duplicate dev traces')
    if any(x['split']!='development' or x['family'] not in DEV_IDS for x in tr):raise ValueError('Held-out leak')
    policies={}
    for lang in lock['languages']:
        subset=[r for r in tr if r['language']==lang]
        families=sorted({r['family'] for r in expected if r['language']==lang})
        if not subset:raise ValueError('No dev trace for language '+lang)
        policies[lang]=select_development(subset,lock['model'],lang,families,same_cut_sensitivity=lock['same_cut_sensitivity'])
    sealed={'status':'sealed','registration_sha256':file_sha(root/'LOCK.json'),'development_trace_sha256':file_sha(root/'development_traces.jsonl'),
     'policies':policies,'created_unix':time.time(),'draft_engineering_only':lock['status']!='registered'}
    if (root/'FROZEN_POLICY.json').exists():raise ValueError('Refusing to rewrite sealed policy')
    json_dump(root/'FROZEN_POLICY.json',sealed)
    print('Frozen before heldout evaluation:',root/'FROZEN_POLICY.json',flush=True)

def generate_batch(r,e,lock,seeds,cut=None,h=None,pos=None,rv=(),dv=()):
    if lock['generation_backend']=='cached':
        rows=r.generate_many(e,seeds=tuple(seeds),cut=cut,h=h,mask=pos)
    else:
        rows=[r.generate(e,cut=cut,h=h,mask=pos,seed=seed) for seed in seeds]
    ret={}
    for seed,z in zip(seeds,rows):
        z['class']=classify(z['raw'],e['gold'],dv,rv)
        z['numeric_without_termination']=not z.get('terminated') and bool(re.fullmatch(r'[0-9]+',z['raw'].strip()))
        z['generation_backend']=lock['generation_backend']
        ret[str(seed)]=z
    return ret

def heldout_pair(r,p,lock,policy):
    start=time.monotonic();cnt=dict(r.counts);meta=base_meta(p,lock)
    if policy['status']!='sealed':return [dict(meta,status='no_frozen_policy',reason=policy['status'])]
    try:e,slots,reason=renders_and_prepare(r,p)
    except (ValueError,AssertionError,NotImplementedError) as ex:return [dict(meta,status='preparation_failed',reason=str(ex))]
    seeds=[None,*SEEDS]
    rv=p['recipient_values'];dv=p['donor_values']
    pre={t:generate_batch(r,e['recipient'][t],lock,seeds,rv=rv,dv=dv) for t in TASKS}
    baseline={str(seed):{t:pre[t][str(seed)] for t in TASKS} for seed in seeds}
    pn={t:generate_batch(r,e['recipient_neutral'][t],lock,seeds,rv=rv,dv=dv) for t in TASKS}
    neutral_recipient={str(seed):{t:pn[t][str(seed)] for t in TASKS} for seed in seeds}
    db={}
    for role in ('donor','control'):
        dd={}
        for t in TASKS:
            own_gold={**e[role][t],'gold':str(p[role][t]['key'])}
            dd[t]=generate_batch(r,own_gold,lock,seeds,rv=dv,dv=rv)
        db[role]={str(seed):{t:dd[t][str(seed)] for t in TASKS} for seed in seeds}
    # Keep all baseline results in exclusions; alignment filters affect only intervention eligibility.
    if reason:return [dict(meta,status='unaligned',reason=reason,baseline=baseline,neutral_recipient=neutral_recipient,neutral_donor=db['donor'],mention_donor=db['control'])]
    rows=[];caches={};native_controls={};gen_cache={};logical_generations=0
    cuts=sorted({int(q['cut']) for q in policy['policies'].values()})
    for cut in cuts:caches[cut]={};native_controls[cut]={}
    for t in TASKS:
        R=e['recipient'][t];D=e['donor'][t];C=e['control'][t]
        if R['labels']!=D['labels'] or R['labels']!=C['labels']:
            for cut in cuts:native_controls[cut][t]={'pass':False,'reason':'candidate_unaligned'}
            continue
        hrs=r.capture_prompt(R,cuts);hds=r.capture_prompt(D,cuts);hcs=r.capture_prompt(C,cuts)
        baseR,capR=capture_backend(r,lock,R,cuts,p['language'],allow_initial_audit=False)
        baseD,capD=capture_backend(r,lock,D,cuts,p['language'],allow_initial_audit=False)
        if capR['status']=='failed' or capD['status']=='failed':
            for cut in cuts:native_controls[cut][t]={'pass':False,'capture_audit':{'recipient':capR,'donor':capD},'reason':'shared_capture_parity_failed'}
            continue
        for cut in cuts:
            hr,hd,hc=hrs[cut],hds[cut],hcs[cut]
            sr,sd,ctrl=capture_control(r,R,D,cut,hr,hd,lock,baseR,baseD)
            ctrl['capture_audit']={'recipient':capR,'donor':capD}
            ctrl['shared_backend_audit']=shared_audit(r,lock,R,cut,sr,hr,hd,p['language'],audit_gradient=False,mask_positions=sorted(set(slots.values()))[:K])
            if ctrl['shared_backend_audit']['status']=='failed':ctrl['pass']=False
            caches[cut][t]=(hr,hd,hc,sr)
            native_controls[cut][t]=ctrl
    masks=policy['policies']
    methods=[*METHODS,'random']
    if lock['same_cut_sensitivity']:methods+=['samecut:'+m for m in (*METHODS,'random')]
    for method in methods:
        for seed in seeds:
            # Greedy random baseline uses the first registered random policy; sampled seeds use their own.
            is_random=method in ('random','samecut:random')
            selector=masks[method] if not is_random else masks[f'{method}:{SEEDS[0] if seed is None else seed}']
            cut=selector['cut'];pos,error=compile_positions(selector,slots)
            z=dict(meta,method=method,seed='greedy' if seed is None else seed,selector=selector,baseline=baseline[str(seed)],neutral_recipient=neutral_recipient[str(seed)],neutral_donor=db['donor'][str(seed)],mention_donor=db['control'][str(seed)],native_controls=native_controls[cut],positions=pos)
            if error:
                rows.append(dict(z,status=error));continue
            if not all(native_controls[cut][t]['pass'] for t in TASKS):
                rows.append(dict(z,status='heldout_controls_failed'));continue
            outputs={};same={};self_control={};margins={}
            for t in TASKS:
                R=e['recipient'][t];hr,hd,hc,sr=caches[cut][t]
                for role,state,dest in [('treatment',hd,outputs),('same_condition',hc,same),('identity',hr,self_control)]:
                    gkey=(role,cut,tuple(pos),t,seed)
                    logical_generations+=1
                    if gkey not in gen_cache:
                        batch_seeds=seeds if not is_random else [seed]
                        todo=[ss for ss in batch_seeds if (role,cut,tuple(pos),t,ss) not in gen_cache]
                        got=generate_batch(r,R,lock,todo,cut,state,pos,rv,dv)
                        for ss in todo:gen_cache[(role,cut,tuple(pos),t,ss)]=got[str(ss)]
                    dest[t]=gen_cache[gkey]
                # Save actual complete-answer score on greedy only; repeated sampling does not change exact score.
                if seed is None:
                    pp=score_backend(r,lock,R,cut,sr,hd,mask=pos)
                    qq=score_backend(r,lock,R,cut,sr,hc,mask=pos)
                    margins[t]={'treatment':pp['score'],'same_condition':qq['score'],'treatment_candidate_logp':pp['lp'],'same_condition_candidate_logp':qq['lp']}
            if any(self_control[t]['ids']!=baseline[str(seed)][t]['ids'] for t in TASKS):
                rows.append(dict(z,status='identity_generation_failed',intervention=outputs,same_condition=same,identity=self_control,margins=margins));continue
            rows.append(dict(z,status='measured',intervention=outputs,same_condition=same,identity=self_control,margins=margins))
    cost={k:v-cnt.get(k,0) for k,v in r.counts.items()}
    elapsed=time.monotonic()-start
    for z in rows:z['pair_total_seconds']=elapsed;z['pair_cost_totals']=cost;z['logical_intervention_generations']=logical_generations;z['distinct_intervention_generations']=len(gen_cache)
    return rows

def heldout(a):
    root=Path(a.run_dir);lock=open_lock(root)
    pol=read_json(root/'FROZEN_POLICY.json')
    assert pol['registration_sha256']==file_sha(root/'LOCK.json')
    assert pol['development_trace_sha256']==file_sha(root/'development_traces.jsonl')
    if pol['draft_engineering_only'] and not a.allow_draft_pilot:raise ValueError('Draft engineering-only; no heldout scientific claim. Use explicit pilot flag only in separate output folder.')
    out=root/('draft_heldout_pilot.jsonl' if pol['draft_engineering_only'] else 'heldout_recovery.jsonl')
    cases=read_json(root/'heldout.json')
    # Atomic per-pair commit: interruption cannot make a partial pair look complete.
    pairdir=root/('draft_pair_results' if pol['draft_engineering_only'] else 'pair_results')
    pairdir.mkdir(exist_ok=True)
    pending=[p for p in cases if not (pairdir/(sha(p['id'])+'.json')).exists()]
    if a.limit is not None:pending=pending[:a.limit]
    if pending:
        r=init_runner(root,lock)
        for i,p in enumerate(pending,1):
            print('HELDOUT after sealed policy',i,len(pending),p['id'],flush=True)
            z=heldout_pair(r,p,lock,pol['policies'][p['language']])
            json_dump(pairdir/(sha(p['id'])+'.json'),z)
            print(collections.Counter(q['status'] for q in z),flush=True)
    # Reconstruct durable output JSONL from per-pair files, never include incomplete partial files.
    rows=[]
    for p in cases:
        f=pairdir/(sha(p['id'])+'.json')
        if f.exists():rows.extend(read_json(f))
    temp=out.with_suffix('.tmp')
    temp.write_text(''.join(json.dumps(z,ensure_ascii=False,sort_keys=True)+'\n' for z in rows),encoding='utf-8')
    temp.replace(out)
    print('Completed pair count',len({x['id'] for x in rows}), '/',len(cases),flush=True)

def summarize(a):
    root=Path(a.run_dir);lock=open_lock(root)
    isdraft=lock['status']!='registered'
    f=root/('draft_heldout_pilot.jsonl' if isdraft else 'heldout_recovery.jsonl')
    rows=read_jsonl(f)
    s=summary(rows)
    s.update({'status':'draft_engineering_only' if isdraft else 'scientific','registered_heldout_pairs':len(read_json(root/'heldout.json')),'attempted_heldout_pairs':len({r['id'] for r in rows}),'raw_rows':len(rows),'model':lock['model'],'same_cut_sensitivity':lock['same_cut_sensitivity'],'analysis_scope':lock['analysis_scope']})
    dev=read_jsonl(root/'development_traces.jsonl')
    budget=collections.defaultdict(lambda:collections.Counter())
    for rec in dev:
        if rec['status']!='measured':continue
        for cut,by_method in rec['compute_budget'].items():
            for method,z in by_method.items():
                dest=budget[(rec['language'],method)]
                for k in ('gradient_calls','score_calls','direct_equivalent_forward_groups','direct_equivalent_candidate_backwards','direct_equivalent_candidate_sequences','actual_backward_calls','shared_prefix_forward_tokens','shared_tail_forward_tokens','seconds'):dest[k]+=z[k]
                for k,v in z['actual_count_deltas'].items():dest['actual_'+k]+=v
    s['development_attribution_compute']=[{'language':k[0],'method':k[1],**v} for k,v in sorted(budget.items())]
    json_dump(root/'summary.json',s);print(json.dumps({'status':s['status'],'attempted':s['attempted_heldout_pairs'],'registered':s['registered_heldout_pairs'],'rows':len(rows)},indent=2))

def main():
    p=argparse.ArgumentParser();s=p.add_subparsers(dest='stage',required=True)
    q=s.add_parser('register');q.add_argument('--run-dir',required=True);q.add_argument('--dataset',required=True);q.add_argument('--model',required=True);q.add_argument('--model-path',required=True);q.add_argument('--runtime');q.add_argument('--review-record');q.add_argument('--draft',action='store_true');q.add_argument('--device',default='cpu');q.add_argument('--dtype',default='float32');q.add_argument('--threads',type=int,default=4);q.add_argument('--languages',nargs='+',default=['sw','en']);q.add_argument('--max-per-family',type=int,default=1);q.add_argument('--candidate-batch',type=int,default=1);q.add_argument('--checkpoint-grad',action='store_true');q.add_argument('--generation-backend',choices=['cached','direct'],default='cached');q.add_argument('--score-backend',choices=['direct','shared'],default='direct');q.add_argument('--same-cut-sensitivity',action=argparse.BooleanOptionalAction,default=True);q.add_argument('--capture-backend',choices=['direct','shared'],default='direct')
    for stage in ('calibrate','freeze','heldout','summarize'):
        q=s.add_parser(stage);q.add_argument('--run-dir',required=True)
        if stage in ('calibrate','heldout'):q.add_argument('--limit',type=int)
        if stage=='heldout':q.add_argument('--allow-draft-pilot',action='store_true')
    a=p.parse_args();globals()[a.stage](a)
if __name__=='__main__':main()

