"""Budgeted native Experiment 3 pilot, 2026-12-27. No GPU until explicit clearance.
Different FP16/BF16 arithmetic; never claim precision-equivalent activation studies.
Actual checksum verification, exact digit/EOS logP, deterministic sample/cut order,
append-only evidence. Parent controller stops at absolute deadline.
"""
from __future__ import annotations
import argparse, collections, copy, datetime, gc, hashlib, json, math, os, re, subprocess, sys, time, traceback
from pathlib import Path
import psutil
import torch
import benchmark_native_offload as bo
from native_runner import NativeRunner, SEEDS, hooks
from run_exp3_optimized import prep, quant_gate, load_rows
from run_exp3_crossover_parity import normalized
from batch_hybrid_scores import combine_caches
from batch_memo_generation import split_cache, native_greedy_logits, compare_greedy_logits
from native_padded_increment import padded_increment
from partial_suffix_prefix import capture_prefix_states

SENTINELS=tuple(bo.DEFAULT_IDS)
SAMPLE_WORLDS=('01',)  # both arms for one fixed world in each of 4 original families
CUT_ORDER=(18,0,35,9,27,4,13,22,31,2,6,11,15,20,24,29,33,1,3,5,7,8,10,12,14,16,17,19,21,23,25,26,28,30,32,34)
REGION_ORDER=('instruction','evidence','question','final')
ARMS=('original_none','original_mention')
TOL=.06
GIB=1024**3

def digest(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):h.update(b)
    return h.hexdigest()
bo.digest=digest # Python 3.10 compatibility: hashlib.file_digest is 3.11+

def now():return time.time()
def iso(t):return datetime.datetime.fromtimestamp(t,datetime.timezone.utc).isoformat()
def log(p,z):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);z['recorded_at_utc']=iso(now())
    with p.open('a',encoding='utf8') as f:
        f.write(json.dumps(z,ensure_ascii=False,allow_nan=False)+'\n');f.flush();os.fsync(f.fileno())
    print('ROW',z.get('kind'),z.get('stage'),z.get('id'),z.get('cut'),z.get('region'),z.get('status'),round(z.get('seconds',0),2),flush=True)
def write(p,z):
    p=Path(p);t=p.with_suffix(p.suffix+'.tmp');t.write_text(json.dumps(z,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf8');os.replace(t,p)
def latest(p,kind,status='measured'):
    out={}
    if Path(p).exists():
        for line in Path(p).read_text(encoding='utf8').splitlines():
            try:z=json.loads(line)
            except json.JSONDecodeError:continue
            if z.get('kind')==kind and z.get('status')==status:out[z['id']]=z
    return out

class BudgetEnd(Exception):pass
class Clock:
    def __init__(self,end):self.end=float(end);self.times=collections.defaultdict(list)
    def remaining(self):return self.end-now()
    def check(self,unit='forward',fallback=1):
        t=self.times[unit];needed=max(fallback,max(t[-8:],default=0)*1.20)
        if self.remaining()<=needed+8:raise BudgetEnd(f'{unit}: remaining {self.remaining():.1f}s < required {needed+8:.1f}')
    def add(self,unit,dt):self.times[unit].append(float(dt))

def lp_error(a,b):
    assert set(a)==set(b)
    return max(abs(a[k]-b[k]) for k in a)

def result(r,e,pref,seed):
    zz=list(pref);term=bool(zz and zz[-1] in r.ends)
    raw=r.t.decode(zz[:-1] if term else zz,skip_special_tokens=False)
    parsed=term and bool(re.fullmatch('[0-9]{1,2}',raw.strip()))
    return dict(raw=raw,ids=zz,terminated=term,parsed=parsed,correct=parsed and raw.strip()==e['gold'],seed=seed)

@torch.no_grad()
def joint_trie(r,reqs,batch=3,clock=None,query_pad=1):
    """Exact shared autoregressive prefix tree for candidates AND seed generation.
    reqs: [(id, prepared_endpoint, (first_logit, cache), seeds, candidate_scoring)]
    Batches only equal lengths; no shared RNG; candidate LP unconditioned on grammar.
    Padded continuation prohibited in production unless separately real-gated;
    default=1. Prefix sharing avoids recomputing identical candidate/seed paths.
    """
    assert reqs and len({e['n'] for _,e,_,_,_ in reqs})==1
    n=reqs[0][1]['n'];info={k:e for k,e,_,_,_ in reqs}
    out={k:dict(lp={},generated_by_seed={},valid_greedy_audit={}) for k,e,_,ss,sc in reqs}
    roots=[]
    for k,e,(z,ca),seeds,score in reqs:
        modes=[]
        for seed in seeds:
            g=torch.Generator(device=r.dev)
            if seed is not None:g.manual_seed(int(seed))
            modes.append((seed,g))
        roots.append(dict(k=k,prefix=(),z=z,ca=ca,total=0.,cand=list(e['labels'].items()) if score else [],modes=modes))
    def visit(nodes):
        children=[]
        for node in nodes:
            k=node['k'];e=info[k];pref=node['prefix'];z=node['z'];lp=z.float().log_softmax(-1);d=len(pref)
            child=collections.defaultdict(lambda:dict(cand=[],modes=[]))
            for value,label in node['cand']:
                if len(label)==d:
                    out[k]['lp'][value]=node['total']+float(torch.logsumexp(lp[r.ends],0))
                else:child[label[d]]['cand'].append((value,label))
            valid=sorted(e['trie'].get(pref,r.ends))
            vi=torch.tensor(valid,device=r.dev,dtype=torch.long);scores=z[vi]
            for seed,g in node['modes']:
                if seed is None:
                    out[k]['valid_greedy_audit'][pref]=z.detach().float().cpu().clone()
                    j=int(scores.argmax())
                else:j=int(torch.multinomial(torch.softmax(scores/.35,0),1,generator=g))
                tok=valid[j];new=pref+(tok,)
                if tok in r.ends or len(new)>=6:
                    out[k]['generated_by_seed'][seed]=result(r,e,new,seed);r.counts['generate']+=1
                else:child[tok]['modes'].append((seed,g))
            for tok,q in child.items():
                children.append(dict(k=k,prefix=pref+(tok,),parent=node['ca'],tok=tok,total=node['total']+float(lp[tok]),cand=q['cand'],modes=q['modes']))
        for i in range(0,len(children),batch):
            chunk=children[i:i+batch]
            if clock:clock.check('increment',1)
            t=time.monotonic();ca=combine_caches([x['parent'] for x in chunk]);z,ca=padded_increment(r,ca,[x['tok'] for x in chunk],n+len(chunk[0]['prefix']),query_pad)
            if clock:clock.add('increment',time.monotonic()-t)
            rr=split_cache(ca)
            for j,x in enumerate(chunk):x['z']=z[j];x['ca']=rr[j];del x['parent']
            visit(chunk)
    visit(roots)
    for k,e,_,seeds,score in reqs:
        q=out[k];assert set(q['generated_by_seed'])==set(seeds)
        q['generated']=[q['generated_by_seed'][s] for s in seeds];del q['generated_by_seed']
        if score:
            assert set(q['lp'])==set(e['labels']) and all(math.isfinite(x) for x in q['lp'].values())
            q['score']=r.score_dict(e,q['lp'])
    return out

def visible(r,e,q):
    x=[]
    for pref,z in q['valid_greedy_audit'].items():
        valid=sorted(e['trie'].get(pref,r.ends));lp=z.log_softmax(-1)
        x.append(dict(prefix=list(pref),valid_tokens=valid,valid_logps=[float(lp[i]) for i in valid]))
    return x

def public(q):return {k:v for k,v in q.items() if k!='valid_greedy_audit'}

def prefill(r,es,clock):
    clock.check('prefill',1);t=time.monotonic()
    pr=r.causal_prefix_batch(es) if len(es)>1 else [r.causal_prefix(es[0])]
    clock.add('prefill',time.monotonic()-t)
    return pr

def same_generation(a,b):return a['ids']==b['ids'] and a['terminated']==b['terminated']
def cache_equal(p,q):
    if not torch.equal(p[0],q[0]):return False
    return all(torch.equal(a.keys,b.keys) and torch.equal(a.values,b.values) for a,b in zip(p[1].layers,q[1].layers))

@torch.no_grad()
def teacher(r,e,clock,cut=None,state=None,mask=None,full=None):
    """Direct independent teacher-forced all-candidate score. No cache sharing."""
    vals={}
    for key,g in e['groups'].items():
        clock.check('teacher',1);t=time.monotonic()
        if r.dev.type=='cpu' and r.dtype=='bfloat16' and psutil.virtual_memory().available/GIB<1.5:raise RuntimeError('BF16 CPU RAM safety gate below 1.5 GiB during scoring')
        def patch(_,args):
            z=args[0]
            if full is not None:return (r.load_state(full[key]).to(z.device,z.dtype),*args[1:])
            h=state.to(z.device,z.dtype);y=z.clone();idx=list(mask)
            if idx:y[:,idx]=h[idx]
            return (y,*args[1:])
        with hooks(*([(r.layers[cut],patch)] if cut is not None else [])):
            zz=r.m(input_ids=g['input'],attention_mask=torch.ones_like(g['input']),use_cache=False,logits_to_keep=g['length']+1).logits
        vals.update(zip(g['vals'],r.complete_lp(zz,g['tail']).tolist()));clock.add('teacher',time.monotonic()-t)
    return vals

def cross_gate(cpu,gpu):
    rows=[]
    for id in SENTINELS:
        if id not in cpu or id not in gpu:continue
        a,b=cpu[id],gpu[id];assert a['render_sha']==b['render_sha'] and a['tokens']==b['tokens']
        aa={tuple(z['prefix']):z for z in a['valid_logit_path']};bb={tuple(z['prefix']):z for z in b['valid_logit_path']}
        eq=aa.keys()==bb.keys();es=[]
        for k in aa.keys()&bb.keys():
            assert aa[k]['valid_tokens']==bb[k]['valid_tokens']
            es.extend(abs(u-v) for u,v in zip(aa[k]['valid_logps'],bb[k]['valid_logps']))
        # Compare like-for-like *direct teacher-forced* complete-answer scores.
        # FP16 memoized AR vs direct TF is separately gated on actual endpoints.
        # CPU BF16 is canonical HF generate + direct TF, never a claimed cached
        # AR score or cross-precision gradient equivalence.
        lp=lp_error(a['teacher_lp'],b['teacher_lp']);margin=abs(a['teacher_margin']-b['teacher_margin']);gen=same_generation(a['generated'][0],b['generated'][0])
        err=max(es,default=1e30)
        rows.append(dict(id=id,valid_LP_max_abs=err,complete_candidate_LP_max_abs=lp,margin_abs_diff=margin,actual_prefix_sets_equal=eq,exact_greedy_ids=gen,passed=eq and gen and err<=TOL and lp<=TOL and margin<=2*TOL))
    return dict(rows=rows,complete=len(rows)==len(SENTINELS),passed=len(rows)==len(SENTINELS) and all(x['passed'] for x in rows),scope='Local BF16 CPU/FP16 dispatch endpoint numerical sentinel: canonical CPU HF greedy vs gated FP16 cached greedy, complete direct teacher-forced scores compared like-for-like, separate actual FP16 cached-AR vs direct-TF .06 gate. No CPU BF16 cached-AR claim or activation/gradient equivalence.')

def rows_deck(a):
    deck=json.loads(Path(a.deck).read_text(encoding='utf8'));rows=[z for z in deck if z['task']=='ledger' and z['language']=='sw' and z['arm'] in ARMS];assert len(rows)==48
    rows.sort(key=lambda z:(z['world'],z['family'],ARMS.index(z['arm'])))
    return rows,{z['id']:z for z in deck}

def qualification_groups(rows,batch):
    # Fixed blocks preserve balanced family/world coverage under a truncated run.
    for i in range(0,len(rows),8):
        g=collections.defaultdict(list)
        for q in rows[i:i+8]:g[q['tokens']].append(q)
        for rr in g.values():
            for j in range(0,len(rr),batch):yield rr[j:j+batch]

def prepare_dump(a):
    d=Path(a.output);d.mkdir(parents=True,exist_ok=True)
    lock=dict(model=str(Path(a.model).resolve()),pin_manifest=digest(Path(a.model)/'download_verified.json'),deck=digest(a.deck),quant_reference=digest(a.quant_reference),cross_deck=digest(a.cross_deck),cross_raw=digest(a.cross_raw),script=digest(__file__),runner=digest(Path(__file__).with_name('native_runner.py')),resident_rank_script=digest(Path(__file__).with_name('resident_suffix_rank_budget.py')),runtime_settings=dict(threads=a.threads,prefill_batch=a.prefill_batch,increment_batch=a.increment_batch,cap_gib=a.cap_gib),versions=bo.versions(),seeds=list(SEEDS),sentinels=list(SENTINELS),seed_sample_worlds=list(SAMPLE_WORLDS),cut_order=list(CUT_ORDER),region_order=list(REGION_ORDER),threshold=dict(candidate_lp=TOL,margin=2*TOL,greedy_agreement=.75,delta_discrepancy=.25),scope='12h-window pilot; separate arithmetic conditions, fixed balanced sample, no claims for unmeasured rows.')
    p=d/'protocol_lock.json'
    if p.exists():assert json.loads(p.read_text(encoding='utf8'))==lock
    else:write(p,lock)
    return d

def sentinel(r,a,rows,stage,clock):
    dest=Path(a.output)/f'{stage}.jsonl';done=latest(dest,'sentinel')
    for id in SENTINELS:
        if id in done:continue
        clock.check('endpoint',10);t=time.monotonic();e=prep(r,rows[id])
        if stage=='bf16_cpu':
            # Canonical independent native HF generate; no repeated manual BF16
            # cache continuation, which was pathologically slow on AVX2/CPU.
            # Direct teacher forcing is exact complete-answer probability; use
            # same direct-TF scoring for cross-precision comparison.
            clock.check('singleton',10);st=time.monotonic();g,raw=native_greedy_logits(r,e);clock.add('singleton',time.monotonic()-st)
            audit={tuple(g['ids'][:j]):z for j,z in enumerate(raw)}
            v=visible(r,e,{'valid_greedy_audit':audit})
            log(dest,dict(kind='sentinel_partial',stage=stage,id=id,status='generated_before_teacher_score',render_sha=e['prompt_sha'],tokens=e['n'],gold=e['gold'],generated=[g],valid_logit_path=v,seconds=time.monotonic()-t))
            lp=teacher(r,e,clock);margin=r.score_dict(e,lp)
            z=dict(kind='sentinel',stage=stage,id=id,status='measured' if all(math.isfinite(q) for q in lp.values()) else 'control_failed',render_sha=e['prompt_sha'],tokens=e['n'],gold=e['gold'],generated=[g],valid_logit_path=v,lp=lp,score=margin,teacher_lp=lp,teacher_margin=margin,greedy_path='canonical HF generate output_logits; exact native BF16 checkpoint',candidate_score_path='direct teacher-forced complete LP incl EOS; no cached BF16 AR comparison claimed',seconds=time.monotonic()-t)
            log(dest,z);clock.add('endpoint',z['seconds'])
            if z['status']!='measured':raise RuntimeError('non-finite BF16 endpoint score')
            continue
        pr=prefill(r,[e],clock)[0]
        q=joint_trie(r,[(id,e,pr,(None,),True)],a.increment_batch,clock)[id]
        clock.check('singleton',10);t1=time.monotonic();ref,logits=native_greedy_logits(r,e);clock.add('singleton',time.monotonic()-t1)
        chk=compare_greedy_logits(r,e,q['generated'][0],ref,q['valid_greedy_audit'],logits,TOL)
        # Independent complete-answer direct TF control, mandatory not waived.
        lp=teacher(r,e,clock);err=lp_error(q['lp'],lp)
        ok=chk['passed'] and err<=TOL
        z=dict(kind='sentinel',stage=stage,id=id,status='measured' if ok else 'control_failed',render_sha=e['prompt_sha'],tokens=e['n'],gold=e['gold'],**public(q),valid_logit_path=visible(r,e,q),singleton=chk,teacher_lp=lp,teacher_margin=r.score_dict(e,lp),teacher_lp_error=err,seconds=time.monotonic()-t)
        log(dest,z);clock.add('endpoint',z['seconds'])
        if not ok:raise RuntimeError(f'{stage} sentinel numerical control failed: {id}')
    return latest(dest,'sentinel')

def gate_summary(records,rows):
    z=quant_gate(list(records.values()),rows)
    # Explicit denominators for the intentionally small fixed seed subset.
    z['seed_sample_worlds']=list(SAMPLE_WORLDS)
    z['seed_sample_counts']={}
    for arm in ARMS:
        q=[records[x['id']] for x in rows if x['arm']==arm and x['world'] in SAMPLE_WORLDS and x['id'] in records]
        z['seed_sample_counts'][arm]={str(seed):dict(n=sum(len(x['native'])>i for x in q),correct=sum(x['native'][i]['correct'] for x in q if len(x['native'])>i)) for i,seed in enumerate(SEEDS,1)}
    z['seed_scope']='Only one fixed world/family/arm (4 prompts/arm), not all 24 worlds per seed.'
    return z

def parity(r,a,rows,by,gpu,clock):
    dest=Path(a.output)/'parity_fp16.jsonl';refs=json.loads(Path(a.quant_reference).read_text(encoding='utf8'));done=latest(dest,'parity')
    for id,z in gpu.items():
        if id in done:continue
        row=by[id];ref=refs[id]
        # The seed subset includes these two endpoints; only reuse if all modes present.
        if row['world'] in SAMPLE_WORLDS:continue
        log(dest,dict(kind='parity',stage='fp16_offload',id=id,status='measured',native=z['generated'],quant_raw=ref['raw'],quant_correct=bool(ref['ok']),quant_stop=ref['stop'],render_sha=z['render_sha'],tokens=z['tokens'],origin='exact_identical_FP16_sentinel'))
    done=latest(dest,'parity')
    for rr in qualification_groups([x for x in rows if x['id'] not in done],a.prefill_batch):
        clock.check('parity_batch',5);t=time.monotonic();es=[prep(r,x) for x in rr];prs=prefill(r,es,clock)
        req=[(x['id'],e,z,(None,)+SEEDS if x['world'] in SAMPLE_WORLDS else (None,),False) for x,e,z in zip(rr,es,prs)]
        v=joint_trie(r,req,a.increment_batch,clock)
        # Independent singleton raw-logit parity for first actual batched call.
        # Recheck once each distinct prefill batch size, not after every row.
        checked={x.get('prefill_batch_size') for x in latest(dest,'parity').values() if x.get('batch_singleton_control',{}).get('passed')}
        ctl=None
        if len(rr) not in checked:
            clock.check('singleton',5);st=time.monotonic();ref,lg=native_greedy_logits(r,es[0]);clock.add('singleton',time.monotonic()-st)
            y=v[rr[0]['id']];ctl=compare_greedy_logits(r,es[0],y['generated'][0],ref,y['valid_greedy_audit'],lg,TOL)
            if not ctl['passed']:
                log(dest,dict(kind='parity_batch',stage='fp16_offload',id=rr[0]['id'],status='control_failed',ids=[x['id'] for x in rr],control=ctl,outputs={k:public(q) for k,q in v.items()}));raise RuntimeError('actual FP16 batch-singleton parity failed')
        for j,(x,e) in enumerate(zip(rr,es)):
            id=x['id'];ref=refs[id];assert ref['render_sha']==e['prompt_sha'];q=v[id]
            z=dict(kind='parity',stage='fp16_offload',id=id,status='measured',native=q['generated'],quant_raw=ref['raw'],quant_correct=bool(ref['ok']),quant_stop=ref['stop'],render_sha=e['prompt_sha'],tokens=e['n'],prefill_batch_size=len(rr),seed_sample=x['world'] in SAMPLE_WORLDS,seconds=(time.monotonic()-t)/len(rr))
            if j==0 and ctl:z['batch_singleton_control']=ctl
            log(dest,z)
        clock.add('parity_batch',time.monotonic()-t)
        write(Path(a.output)/'fp16_behavior_gate.json',gate_summary(latest(dest,'parity'),rows))
    return gate_summary(latest(dest,'parity'),rows)

def exact_pair(r,a,b):
    e,f=prep(r,a),prep(r,b)
    changed=[i for i,(u,v) in enumerate(zip(e['ids'],f['ids'])) if u!=v]
    if e['n']!=f['n'] or e['labels']!=f['labels'] or e['regions']!=f['regions'] or not set(changed)<=set(e['regions']['cue']):
        return None,dict(lengths=[e['n'],f['n']],changed=changed,strict=False)
    return (e,f),dict(length=e['n'],changed=changed,strict=True)

def select_pairs(a,by):
    c=[normalized(x) for x in json.loads(Path(a.cross_deck).read_text(encoding='utf8')) if x['task']=='ledger']
    cmap={(x['family'],x['world'],x['arm'],x['spaces']):x for x in c}
    # Fixed predeclared pair priorities independent of future native outcomes.
    # First same single-space neutral vs mention, then mixed historical.
    for f,w in [(0,'01'),(1,'01'),(0,'11'),(1,'11')]:
        yield 'balanced_one_space',cmap[(f,w,'neutral_paraphrase',1)],cmap[(f,w,'original_mention',1)]
        yield 'historical_mixed',by[f'sw:{f}:{w}:original_none:ledger'],by[f'sw:{f}:{w}:original_mention:ledger']

def direct_pref(r,e,cut,h,mask,clock):
    clock.check('prefill',2);t=time.monotonic();pr=r.causal_prefix(e,cut,h,mask);clock.add('prefill',time.monotonic()-t);return pr

def score_requests(r,items,clock,a,seeds=(None,)):
    # Exact memoized branch paths; all scoring and generation completed per request.
    return joint_trie(r,[(k,e,pr,seeds,True) for k,e,pr in items],a.increment_batch,clock)

def patch_pair(r,a,pair_id,contrast,es,gate,clock,cut_order=CUT_ORDER):
    dest=Path(a.output)/'patch_fp16.jsonl';e,f=es;n=e['n'];whole=list(range(n));t=time.monotonic()
    clock.check('prefill',5);p,hs=capture_prefix_states(r,e,cut_order)
    clock.check('prefill',5);q,ht=capture_prefix_states(r,f,cut_order)
    # Require measured full candidate controls on both actual endpoints.
    base=score_requests(r,[('a',e,p),('b',f,q)],clock,a,(None,)+SEEDS)
    true=[teacher(r,u,clock) for u in es];err=[lp_error(base[k]['lp'],v) for k,v in zip(('a','b'),true)]
    log(dest,dict(kind='pair_baseline',stage='fp16_offload',id=pair_id,contrast=contrast,status='measured' if max(err)<=TOL else 'control_failed',endpoints=[public(base[k]) for k in ('a','b')],teacher_lp=true,teacher_lp_error=err,diagnostic_only=not gate,seconds=time.monotonic()-t))
    if max(err)>TOL:return
    # Full candidate state donor swap for independent true whole-sequence control
    # at the predeclared midpoint. Whole-prompt swaps do NOT replace answer tails.
    clock.check('teacher',5);st1,lp1=r.capture_candidates(e,[18]);clock.check('teacher',5);st2,lp2=r.capture_candidates(f,[18])
    full=[teacher(r,e,clock,18,full=st2[18]),teacher(r,f,clock,18,full=st1[18])]
    full_err=[lp_error(full[0],lp2),lp_error(full[1],lp1)]
    good=max(full_err)<=TOL
    log(dest,dict(kind='teacher_full_sequence_control',id=pair_id,stage='fp16_offload',cut=18,status='measured' if good else 'control_failed',candidate_lp=full,donor_lp=[lp2,lp1],max_errors=full_err,diagnostic_only=not gate))
    if not good:return
    for cut in cut_order:
        clock.check('patch_cut',8);t=time.monotonic();c=[]
        # Every measured cut includes actual direct full/identity/empty prompt controls.
        # Compute exact K/V stitch for full prompt and compare native direct full hook.
        items=[]
        for k,u,own,donor,h,dh in [('a',e,p,q,hs[cut],ht[cut]),('b',f,q,p,ht[cut],hs[cut])]:
            ident=direct_pref(r,u,cut,h,whole,clock);empty=direct_pref(r,u,cut,dh,[],clock);direct=direct_pref(r,u,cut,dh,whole,clock);sp=r.splice_full_prompt(own,donor,cut)
            ctl=dict(direction=k,identity_bitwise=cache_equal(own,ident),empty_bitwise=cache_equal(own,empty),full_stitch_bitwise=cache_equal(sp,direct))
            alt=[]
            if not ctl['identity_bitwise']:alt.append(('identity',u,ident))
            if not ctl['empty_bitwise']:alt.append(('empty',u,empty))
            if not ctl['full_stitch_bitwise']:alt.append(('stitch',u,sp))
            main=score_requests(r,[('full',u,direct)]+alt,clock,a,(None,)+SEEDS if cut==18 else (None,))
            for label,key in [('identity','identity_bitwise'),('empty','empty_bitwise'),('stitch','full_stitch_bitwise')]:
                ref=main['full'] if label=='stitch' else base[k]
                if ctl[key]:ctl[label+'_lp_error']=0.;ctl[label+'_generation_exact']=True
                else:
                    ctl[label+'_lp_error']=lp_error(main[label]['lp'],ref['lp']);ctl[label+'_generation_exact']=same_generation(main[label]['generated'][0],ref['generated'][0])
            # Direct teacher-forced prompt-only patched complete answer, no approximation.
            lpt=teacher(r,u,clock,cut,dh,whole);ctl['prompt_teacher_lp_error']=lp_error(main['full']['lp'],lpt)
            ctl['passed']=max(ctl[label+'_lp_error'] for label in ('identity','empty','stitch'))<=TOL and all(ctl[label+'_generation_exact'] for label in ('identity','empty','stitch')) and ctl['prompt_teacher_lp_error']<=TOL
            c.append(ctl);items.append(main['full'])
        ok=all(x['passed'] for x in c)
        log(dest,dict(kind='patch',stage='fp16_offload',id=pair_id,contrast=contrast,cut=cut,region='whole',status='measured' if ok else 'control_failed',controls=c,endpoint_scores=[base[k]['score'] for k in ('a','b')],patched=[public(x) for x in items],effects=[x['score']-base[k]['score'] for x,k in zip(items,('a','b'))],diagnostic_only=not gate,seconds=time.monotonic()-t));clock.add('patch_cut',time.monotonic()-t)
        if not ok:continue
        if cut not in (18,0,35):continue
        # Regional masks at fixed 3 sentinel cuts, independent of observed effect size.
        for region in REGION_ORDER:
            clock.check('patch_region',6);t=time.monotonic();mask=e['regions'][region];pr=direct_pref(r,e,cut,ht[cut],mask,clock);qr=direct_pref(r,f,cut,hs[cut],mask,clock)
            z=score_requests(r,[('a',e,pr),('b',f,qr)],clock,a,(None,)+SEEDS if cut==18 else (None,))
            lp=[teacher(r,e,clock,cut,ht[cut],mask),teacher(r,f,clock,cut,hs[cut],mask)]
            err=[lp_error(z[k]['lp'],v) for k,v in zip(('a','b'),lp)];good=max(err)<=TOL
            log(dest,dict(kind='patch',stage='fp16_offload',id=pair_id,contrast=contrast,cut=cut,region=region,mask=mask,status='measured' if good else 'control_failed',candidate_teacher_parity_errors=err,endpoint_scores=[base[k]['score'] for k in ('a','b')],patched=[public(z[k]) for k in ('a','b')],effects=[z[k]['score']-base[k]['score'] for k in ('a','b')],diagnostic_only=not gate,seconds=time.monotonic()-t));clock.add('patch_region',time.monotonic()-t)

def worker(a):
    d=prepare_dump(a);clock=Clock(a.end_epoch);rows,by=rows_deck(a)
    if a.stage=='rank_fp16':
        from resident_suffix_rank_budget import run_rank
        try:run_rank(a,clock)
        except BudgetEnd as ex:log(d/'rank_fp16.jsonl',dict(kind='budget',stage=a.stage,id='end',status='time_budget_stop',reason=str(ex),remaining_seconds=clock.remaining()))
        return
    started=time.monotonic();pin=bo.verify_checkpoint(a.model)
    if a.stage=='bf16_cpu':
        free=psutil.virtual_memory().available/GIB;assert free>=12,('BF16 CPU RAM gate',free)
        r=NativeRunner(a.model,'cpu','bfloat16',a.threads,5);details=dict(dtype='bfloat16',device='cpu')
    else:
        assert a.gpu_window_authorized and torch.cuda.is_available()
        free=psutil.virtual_memory().available/GIB;gpu_free=torch.cuda.mem_get_info(0)[0]/GIB
        assert free>=9 and gpu_free>=max(4.5,a.cap_gib+1.),('RAM/VRAM gate',free,gpu_free)
        r,details=bo.init_offload(a.model,a.cap_gib,12.,'float16',max(2,a.threads));r.candidate_batch=2
    log(d/f'{a.stage}.jsonl',dict(kind='runtime',stage=a.stage,id='model',status='loaded',publisher=pin,details=details,resources=bo.mem(a.stage!='bf16_cpu'),seconds=time.monotonic()-started))
    try:
        s=sentinel(r,a,by,a.stage,clock)
        if a.stage=='bf16_cpu':return
        cg=cross_gate(latest(d/'bf16_cpu.jsonl','sentinel'),s);write(d/'cross_precision_gate.json',cg)
        # If parity stage exceeds budget, raw rows still retained. No primary mechanism inference.
        qg=parity(r,a,rows,by,s,clock);write(d/'fp16_behavior_gate.json',qg)
        gate=cg['passed'] and qg.get('gate_pass',False)
        # Native FP16 numerical controls remain mandatory. Cross-precision or native-vs-quant
        # behavioral failure permits only explicitly labeled diagnostic measurements.
        if not gate and not a.diagnostic_if_gate_fails:return
        # Determine the first structurally aligned pair of each contrast before
        # observing any full-swap or gradient effect. Balanced contrast is a
        # post-hoc wording diagnostic; no principal clean lexical mechanism claim.
        selected={};cross_q={z['id']:z for z in load_rows(a.cross_raw) if z['mode']=='greedy'}
        for contrast,x,y in select_pairs(a,by):
            if contrast in selected:continue
            pq,align=exact_pair(r,x,y);pair_id=x['id']+'::'+y['id']
            diag=(not gate) or contrast!='historical_mixed'
            if contrast=='balanced_one_space':
                refs=[cross_q[z['id']] for z in (x,y)]
                assert all(k['render_sha']==z['render_sha'] for k,z in zip(refs,(x,y)))
                align['quant_greedy']=[dict(raw=k['raw'],ok=k['ok'],stop=k['stop']) for k in refs]
            log(d/'patch_fp16.jsonl',dict(kind='pair_alignment',id=pair_id,stage=a.stage,contrast=contrast,status='eligible' if pq else 'excluded',alignment=align,diagnostic_only=diag))
            if pq:selected[contrast]=(x,y,pq,pair_id,diag)
            if len(selected)==2:break
        # Fixed cut31 resident suffix rank payload before optional breadth.
        if 'balanced_one_space' in selected and clock.remaining()>900:
            from resident_suffix_rank_budget import prepare_rank_payload
            x,y,pq,pid,diag=selected['balanced_one_space']
            # Budget payload construction (full checkpoint forward, not suffix estimate).
            sub=Clock(min(clock.end,now()+min(1200,clock.remaining()*.30)));sub.times=clock.times
            try:prepare_rank_payload(r,a,(x,y),pq,pid,'balanced_one_space',diag,sub)
            except BudgetEnd as ex:log(d/'patch_fp16.jsonl',dict(kind='budget',id=pid,status='rank_payload_time_budget_stop',reason=str(ex)))
        # Balanced & historical coverage receive proportional wall-clock slices;
        # stop a long pair rather than use all time on one contrast.
        for i,contrast in enumerate(('balanced_one_space','historical_mixed')):
            if contrast not in selected:continue
            x,y,pq,pid,diag=selected[contrast]
            if clock.remaining()<=90:break
            end_i=clock.end if i else min(clock.end,now()+clock.remaining()*.50)
            sub=Clock(end_i);sub.times=clock.times
            try:patch_pair(r,a,pid,contrast,pq,not diag,sub)
            except BudgetEnd as ex:log(d/'patch_fp16.jsonl',dict(kind='budget',id=pid,contrast=contrast,status='pair_time_budget_stop',reason=str(ex),remaining_seconds=clock.remaining()))
    except BudgetEnd as ex:
        log(d/f'{a.stage}.jsonl',dict(kind='budget',stage=a.stage,id='end',status='time_budget_stop',reason=str(ex),remaining_seconds=clock.remaining()))
    finally:del r;gc.collect()

def supervise(a):
    d=Path(a.output);d.mkdir(parents=True,exist_ok=True)
    end=min(now()+a.wall_minutes*60,a.end_epoch) if a.end_epoch else now()+a.wall_minutes*60
    if end<=now()+30:raise SystemExit('Expired budget')
    assert a.gpu_window_authorized, 'GPU clearance from parent required; do not launch during E2'
    p=d/'controller.jsonl';log(p,dict(kind='controller',id='start',status='started',deadline_utc=iso(end),cpu_minutes=a.cpu_minutes,scope='hard timeout around owned child processes, no other processes touched'))
    base=[sys.executable,'-u',str(Path(__file__).resolve()),'--model',a.model,'--deck',a.deck,'--quant-reference',a.quant_reference,'--cross-deck',a.cross_deck,'--cross-raw',a.cross_raw,'--output',a.output,'--threads',str(a.threads),'--increment-batch',str(a.increment_batch),'--prefill-batch',str(a.prefill_batch),'--cap-gib',str(a.cap_gib),'--gpu-window-authorized']
    if a.diagnostic_if_gate_fails:base.append('--diagnostic-if-gate-fails')
    reserve=min(a.rank_minutes*60,max(0,(end-now())*.22))
    for stage,stage_end in [('bf16_cpu',min(end-reserve,now()+a.cpu_minutes*60)),('fp16_offload',end-reserve),('rank_fp16',end)]:
        if stage_end<=now()+30:continue
        with (d/f'{stage}.stdout.log').open('ab') as f:
            cmd=base+['--stage',stage,'--end-epoch',str(stage_end)];t=now();pr=subprocess.Popen(cmd,stdout=f,stderr=f,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            log(p,dict(kind='child',stage=stage,id=str(pr.pid),status='started',stage_end_utc=iso(stage_end)))
            try:rc=pr.wait(timeout=max(1,stage_end-now()));status='completed' if rc==0 else 'failed'
            except subprocess.TimeoutExpired:
                pr.terminate()
                try:pr.wait(timeout=4)
                except subprocess.TimeoutExpired:pr.kill();pr.wait()
                rc=pr.returncode;status='hard_timeout'
            log(p,dict(kind='child',stage=stage,id=str(pr.pid),status=status,returncode=rc,seconds=now()-t))
    log(p,dict(kind='controller',id='end',status='returned',deadline_utc=iso(end)))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--stage',choices=['controller','bf16_cpu','fp16_offload','rank_fp16'],default='controller')
    p.add_argument('--model',required=True);p.add_argument('--deck',required=True);p.add_argument('--quant-reference',required=True);p.add_argument('--cross-deck',required=True);p.add_argument('--cross-raw',required=True);p.add_argument('--output',required=True)
    p.add_argument('--wall-minutes',type=float,default=180);p.add_argument('--cpu-minutes',type=float,default=32);p.add_argument('--rank-minutes',type=float,default=35);p.add_argument('--end-epoch',type=float)
    p.add_argument('--threads',type=int,default=6);p.add_argument('--cap-gib',type=float,default=4.);p.add_argument('--prefill-batch',type=int,default=2);p.add_argument('--increment-batch',type=int,default=3);p.add_argument('--gpu-window-authorized',action='store_true');p.add_argument('--diagnostic-if-gate-fails',action='store_true')
    a=p.parse_args()
    if a.stage=='controller':supervise(a)
    else:
        assert a.end_epoch and a.end_epoch>now()
        try:worker(a)
        except Exception as ex:
            log(Path(a.output)/f'{a.stage}.jsonl',dict(kind='exception',stage=a.stage,id='error',status='failed',error=repr(ex),traceback=traceback.format_exc()));raise
if __name__=='__main__':main()

