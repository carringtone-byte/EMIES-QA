"""Model-independent prospective mask selection and evaluation. No inference on import."""
from __future__ import annotations
import collections
import hashlib
import itertools
import json
import math
import random
import re
import statistics
from pathlib import Path

SEEDS=(17,29,43,71,101)
DEV_IDS=('F00','F03','F05','F07','F10','F13','F16','F18')
HELDOUT_IDS=tuple(f'F{i:02d}' for i in range(20) if f'F{i:02d}' not in DEV_IDS)
TASKS=('ledger','official','separate')
REGIONS=('context','evidence','instruction','rule','cue')
PRIMARY_METHODS=('signed','local','norm')
COMPUTE_METHODS=('local_compute','norm_compute','random_compute')
METHODS=PRIMARY_METHODS+COMPUTE_METHODS
K=3
SLOTS=8

def canonical(v):
    return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')
def sha(v):
    return hashlib.sha256(canonical(v)).hexdigest()
def file_sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def json_dump(path,obj):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(path.suffix+'.tmp')
    tmp.write_text(json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2),encoding='utf-8')
    tmp.replace(path)
def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def read_jsonl(path):
    p=Path(path)
    return [json.loads(line) for line in p.read_text(encoding='utf-8-sig').splitlines() if line.strip()] if p.exists() else []
def append_jsonl(path,obj):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('a',encoding='utf-8') as f:
        f.write(json.dumps(obj,ensure_ascii=False,sort_keys=True)+'\n');f.flush()

def cut_ids(n_layers):
    return sorted(set([max(0,min(n_layers-1,n_layers*q//4)) for q in (1,2,3)]))

def numeric_neighbor_tokens(rendered_text,offsets):
    """Permit no token intersecting a numeric literal, nor adjacent to one."""
    bad=set()
    for hit in re.finditer(r'(?<!\w)[0-9]+(?!\w)',rendered_text):
        for i,(a,b) in enumerate(offsets):
            if a< hit.end() and b>hit.start():
                bad.update([i-1,i,i+1])
    return bad

def token_span(offsets,start,end):
    return tuple(i for i,(a,b) in enumerate(offsets) if a>=start and b<=end and b>a)

def shared_prefix_length(sequences):
    return sum(1 for xs in itertools.takewhile(lambda z:len(set(z))==1,zip(*sequences)))

def candidate_slots(renders):
    """Renders keyed by direction (recipient, donor, control) then task.
    Each render: text, ids, offsets, spans (char offsets).
    Strict exact lengths across direction within each task and token positions
    across named homologous spans plus identical task-shared prefix.
    Excludes numeric neighborhoods in all contexts, question and output.
    """
    if not all(k in renders for k in ('recipient','donor','control')):
        return {},'missing_direction'
    tasks=TASKS
    for task in tasks:
        if len({len(renders[d][task]['ids']) for d in renders})!=1:
            return {},'unequal_rendered_length_'+task
    shared=min(shared_prefix_length([renders[d][t]['ids'] for t in tasks]) for d in renders)
    base=renders['recipient']['ledger']
    slots={}
    excluded=set()
    for d in renders:
        for t in tasks:
            z=renders[d][t]
            excluded |= numeric_neighbor_tokens(z['text'],z['offsets'])
    for region in REGIONS:
        variants=[]
        for d in renders:
            for t in tasks:
                z=renders[d][t]; span=z['spans'].get(region)
                if span is None:
                    variants=[];break
                variants.append(token_span(z['offsets'],*span))
            if not variants:break
        if not variants or not all(x==variants[0] for x in variants):continue
        pos=[x for x in variants[0] if x<shared and x not in excluded]
        if not pos:continue
        # Fixed fractional quantile: select index nearest target quantile, tie smaller absolute index.
        for j in range(SLOTS):
            target=(j+.5)*len(pos)/SLOTS-.5
            q=min(range(len(pos)),key=lambda i:(abs(i-target),i))
            slots[f'{region}:{j}']=pos[q]
    if len(set(slots.values()))<K:
        return {},'fewer_than_three_aligned_nonnumeric_context_tokens'
    return slots,None

def select_development(rows,model,language,expected_dev,same_cut_sensitivity=False):
    """All supplied observations must be development-only. No reading of held-out results.
    For each family aggregate percentile ranks across valid observations.
    Distinct slots in calibration are checked per observation, and the highest
    ranked three with different structural keys are selected. Evaluation rejects
    aliased absolute positions, rather than posthoc allowing a replacement.
    """
    assert expected_dev and set(expected_dev)<=set(DEV_IDS)
    assert rows and all(r['model']==model and r['language']==language and r['family'] in expected_dev for r in rows)
    if set(r['family'] for r in rows)!=set(expected_dev):
        raise ValueError('Unattempted development family')
    observed=[r for r in rows if r['status']=='measured']
    if not observed:
        return {'status':'no_eligible_development_family','model':model,'language':language}
    observed_families=sorted({r['family'] for r in observed})
    cuts=sorted(set.intersection(*(set(map(int,r['credits'])) for r in observed)))
    policies={}
    def layerslots(method,cut):
        # A slot must appear in every eligible calibration row at this layer.
        lists=[r['credits'][str(cut)][method] for r in observed]
        slots=set.intersection(*(set(x) for x in lists))
        if len(slots)<K:return None
        per_family=collections.defaultdict(list)
        for r,v in zip(observed,lists):
            s=sorted(slots,key=lambda x:(-v[x],x))
            rank={p:1-i/max(1,len(s)-1) for i,p in enumerate(s)}
            # Average ties (not arbitrary rank credit for identical slot values).
            for v0,grp in itertools.groupby(sorted(slots,key=lambda x:v[x],reverse=True),key=lambda x:v[x]):
                gg=list(grp); avg=statistics.mean(rank[x] for x in gg)
                for x in gg:rank[x]=avg
            per_family[r['family']].append(rank)
        quality={s:statistics.mean(statistics.mean(r[s] for r in family) for family in per_family.values()) for s in slots}
        shortlist=sorted(slots,key=lambda x:(-quality[x],x))
        chosen=[]
        for slot in shortlist:
            if all(all(r['slots'][slot]!=r['slots'][x] for x in chosen) for r in observed):
                chosen.append(slot)
            if len(chosen)==K:break
        if len(chosen)<K:return None
        return {'cut':cut,'slots':chosen,'score':statistics.mean(quality[x] for x in chosen),'rank_quality':quality}
    for method in METHODS:
        cand=[p for c in cuts if (p:=layerslots(method,c)) is not None]
        if not cand:
            return {'status':'no_common_distinct_slots','model':model,'language':language,'method':method}
        policies[method]=min(cand,key=lambda p:(-p['score'],p['cut'],tuple(p['slots'])))
    common_cut=cuts[len(cuts)//2]
    if same_cut_sensitivity:
        for method in METHODS:
            p=layerslots(method,common_cut)
            if p is None:return {'status':'no_common_midpoint_slots','model':model,'language':language,'method':method,'cut':common_cut}
            policies['samecut:'+method]=p
    # Random selection uses precisely the common eligible calibration slot universe and the same 3-token budget.
    all_slots=sorted(set.intersection(*(set(r['slots']) for r in observed)))
    for seed in SEEDS:
        g=random.Random(seed); chosen=[]; order=all_slots.copy();g.shuffle(order)
        for p in order:
            if all(all(r['slots'][p]!=r['slots'][q] for q in chosen) for r in observed):
                chosen.append(p)
            if len(chosen)==K:break
        if len(chosen)!=K:raise ValueError('Random common distinct slots unavailable')
        policies[f'random:{seed}']={'cut':g.choice(cuts),'slots':chosen}
        if same_cut_sensitivity:policies[f'samecut:random:{seed}']={'cut':common_cut,'slots':chosen}
    return {'status':'sealed','model':model,'language':language,'expected_dev':list(expected_dev),'measured_dev':observed_families,'policies':policies,'dev_observations':len(observed),'common_midpoint_cut':common_cut if same_cut_sensitivity else None,'dev_trace_sha':sha(rows)}

def compile_positions(policy,slots):
    if any(x not in slots for x in policy['slots']):return None,'frozen_slot_unavailable'
    pos=[slots[x] for x in policy['slots']]
    if len(pos)!=K or len(set(pos))!=K:return None,'frozen_slot_alias'
    return sorted(pos),None

def classify(raw,recipient_key,donor_vals,recipient_vals):
    """Strict complete output, classify donor leakage separately."""
    x=str(raw).strip()
    if x==str(recipient_key):return 'correct_recipient'
    if not re.fullmatch(r'[0-9]+',x):return 'other'
    if x=='0':return 'abstain'
    if x in {str(v) for v in donor_vals}:return 'donor_leak'
    if x in {str(v) for v in recipient_vals}:return 'recipient_wrong_field'
    return 'other_numeric'

def summarise_trial(row):
    if row['status']!='measured':return None
    base=row['baseline'];out=row['intervention']
    if not all(t in base and t in out for t in TASKS):return None
    def good(x):return x['class']=='correct_recipient' and x.get('terminated',False)
    baseline_correct={t:good(base[t]) for t in TASKS}
    patched_correct={t:good(out[t]) for t in TASKS}
    same_correct={t:good(row['same_condition'][t]) for t in TASKS} if 'same_condition' in row else {t:False for t in TASKS}
    repairable=not baseline_correct['ledger'] and baseline_correct['official'] and baseline_correct['separate']
    neutral_recipient_joint=all(good(row.get('neutral_recipient',{}).get(t,{'class':'missing','terminated':False})) for t in TASKS)
    neutral_donor_joint=all(good(row.get('neutral_donor',{}).get(t,{'class':'missing','terminated':False})) for t in TASKS)
    mention_donor_joint=all(good(row.get('mention_donor',{}).get(t,{'class':'missing','terminated':False})) for t in TASKS)
    strict=repairable and neutral_recipient_joint and neutral_donor_joint
    return {
      'baseline_ledger':int(baseline_correct['ledger']),
      'patched_ledger':int(patched_correct['ledger']),
      'baseline_joint':int(all(baseline_correct.values())),
      'patched_joint':int(all(patched_correct.values())),
      'eligible':int(repairable),
      'selective_recovery':int(repairable and all(patched_correct.values())),
      'neutral_recipient_joint':int(neutral_recipient_joint),'neutral_donor_joint':int(neutral_donor_joint),'mention_donor_joint':int(mention_donor_joint),
      'interference_eligible':int(strict),'strict_selective_recovery':int(strict and all(patched_correct.values())),
      'same_condition_strict_recovery':int(strict and all(same_correct.values())),
      'donor_leak':int(any(out[t]['class']=='donor_leak' for t in TASKS)),
      'official_collateral':int(baseline_correct['official'] and not patched_correct['official']),
      'separate_collateral':int(baseline_correct['separate'] and not patched_correct['separate']),
      'same_condition_joint':int(all(same_correct.values())),
      'same_condition_selective_recovery':int(repairable and all(same_correct.values())),
      'same_condition_official_collateral':int(baseline_correct['official'] and not same_correct['official']),
      'same_condition_separate_collateral':int(baseline_correct['separate'] and not same_correct['separate']),
      'same_condition_donor_leak':int(any(row['same_condition'][t]['class']=='donor_leak' for t in TASKS)) if 'same_condition' in row else 0,
    }

def paired_inference(diffs,seed=20261227,nboot=10000):
    x=list(diffs)
    if not x:return {'n':0,'mean':None,'ci95':None,'p_signflip':None}
    n=len(x);avg=statistics.mean(x);g=random.Random(seed)
    boot=sorted(statistics.mean(g.choices(x,k=n)) for _ in range(nboot))
    if n<=20:
        extreme=0
        for z in itertools.product((-1,1),repeat=n):
            v=abs(sum(a*b for a,b in zip(x,z))/n)
            extreme+=v>=abs(avg)-1e-12
        p=extreme/(2**n)
    else:
        extreme=sum(abs(sum(a*g.choice((-1,1)) for a in x)/n)>=abs(avg)-1e-12 for _ in range(nboot))
        p=(1+extreme)/(nboot+1)
    return {'n':n,'mean':avg,'ci95':[boot[int(.025*nboot)],boot[min(nboot-1,int(.975*nboot))]],'p_signflip':p}

def summary(rows):
    group=collections.defaultdict(list); exclusions=collections.Counter()
    for r in rows:
        base=(r.get('model'),r.get('language'),r.get('method'),str(r.get('seed')))
        y=summarise_trial(r)
        if y is None:exclusions[(base,r.get('status'))]+=1;continue
        group[base].append((r['family'],y))
    def record(base,data):
        fams=collections.defaultdict(list)
        for f,y in data:fams[f].append(y)
        stats={k:statistics.mean(statistics.mean(r[k] for r in vv) for vv in fams.values()) for k in data[0][1]}
        repairable=sum(y['eligible'] for _,y in data);recovered=sum(y['selective_recovery'] for _,y in data)
        strict=sum(y['interference_eligible'] for _,y in data);strict_rec=sum(y['strict_selective_recovery'] for _,y in data)
        family_valid={}
        for f,vv in fams.items():
            num=sum(v['selective_recovery'] for v in vv);den=sum(v['eligible'] for v in vv);control_num=sum(v['same_condition_selective_recovery'] for v in vv);strict_num=sum(v['strict_selective_recovery'] for v in vv);strict_den=sum(v['interference_eligible'] for v in vv);strict_control_num=sum(v['same_condition_strict_recovery'] for v in vv)
            family_valid[f]={'n':len(vv),'recovery':num/den if den else None,'same_condition_recovery':control_num/den if den else None,'eligible':den,
            'strict_recovery':strict_num/strict_den if strict_den else None,'strict_same_condition_recovery':strict_control_num/strict_den if strict_den else None,'strict_n':strict_den,
            'joint_delta':statistics.mean(v['patched_joint']-v['baseline_joint'] for v in vv),
            'joint_vs_same_condition':statistics.mean(v['patched_joint']-v['same_condition_joint'] for v in vv),
            'donor_leak':statistics.mean(v['donor_leak'] for v in vv)}
        eligible_families=[v['recovery'] for v in family_valid.values() if v['recovery'] is not None]
        return {'stratum':list(base),'n_families':len(fams),'trials':len(data),'family_level':stats,'conditional_recovery':recovered/repairable if repairable else None,'conditional_n':repairable,'recovered_n':recovered,'strict_interference_eligible_n':strict,'strict_recovered_n':strict_rec,'strict_conditional_recovery':strict_rec/strict if strict else None,'family_mean_conditional_recovery':statistics.mean(eligible_families) if eligible_families else None,'paired_joint_effect':paired_inference([v['joint_delta'] for v in family_valid.values()]),
          'paired_joint_vs_same_condition':paired_inference([v['joint_vs_same_condition'] for v in family_valid.values()]),
          'paired_selective_recovery_vs_same_condition':paired_inference([v['recovery']-v['same_condition_recovery'] for v in family_valid.values() if v['recovery'] is not None]),
          'paired_strict_recovery_vs_same_condition':paired_inference([v['strict_recovery']-v['strict_same_condition_recovery'] for v in family_valid.values() if v['strict_recovery'] is not None]),
          'family_results':family_valid}
    by_seed=[record(b,d) for b,d in sorted(group.items(), key=lambda z:str(z[0]))]
    # Greedy is primary and sampling is separately pooled within family.
    pooled=collections.defaultdict(list)
    for b,d in group.items():
        if b[-1]!='greedy':pooled[b[:3]].extend(d)
    aggregate=[record(b,d) for b,d in sorted(pooled.items(),key=lambda z:str(z[0]))]
    # Compare on common pair-and-seed support, then family means. Do not mistake
    # missing or failed alignment trials across selectors for paired success.
    paired=[]
    strata=collections.defaultdict(dict)
    for r in rows:
        y=summarise_trial(r)
        if y is None:continue
        k=(r['model'],r['language'],'greedy' if str(r['seed'])=='greedy' else 'sampling')
        strata[k].setdefault(r['method'],{})[(r['family'],r['id'],str(r['seed']))]=y
    for k,methods in sorted(strata.items(),key=lambda z:str(z[0])):
        for left,right in itertools.combinations(sorted(methods),2):
            L,R=methods[left],methods[right]
            common=sorted(set(L)&set(R)); family_joint=collections.defaultdict(list); family_recovery=collections.defaultdict(list); family_strict=collections.defaultdict(list)
            for case in common:
                a,b=L[case],R[case];assert a['baseline_joint']==b['baseline_joint']
                family_joint[case[0]].append(a['patched_joint']-b['patched_joint'])
                assert a['eligible']==b['eligible']
                if a['eligible']:family_recovery[case[0]].append(a['selective_recovery']-b['selective_recovery'])
                assert a['interference_eligible']==b['interference_eligible']
                if a['interference_eligible']:family_strict[case[0]].append(a['strict_selective_recovery']-b['strict_selective_recovery'])
            paired.append({'stratum':list(k),'methods':[left,right],'common_trials':len(common),
              'joint_contrast':paired_inference([statistics.mean(x) for x in family_joint.values()]),
              'conditional_recovery_contrast':paired_inference([statistics.mean(x) for x in family_recovery.values()]),
              'strict_recovery_contrast':paired_inference([statistics.mean(x) for x in family_strict.values()])})
    return {'by_seed':by_seed,'pooled_sampling_seeds_by_family':aggregate,'paired_selectors':paired,'exclusions':[{'stratum':list(k[0]),'reason':k[1],'count':v} for k,v in exclusions.items()]}
