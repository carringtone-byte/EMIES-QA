"""Behavior-screened additional holdout cohort; masks remain frozen from original two dev families.
Pilot outcomes motivated this extension, not choice of specific cases. No activation intervention is
computed until all screened baselines for the language are committed and eligibility list sealed.
"""
import argparse, collections, datetime as dt, subprocess, sys, time, traceback
from types import SimpleNamespace
from pathlib import Path
from prospective_core import *
import budget_exp4_additive_diagnostic as B
HERE=Path(__file__).resolve().parent
DEADLINE=dt.datetime.fromisoformat('2026-12-28T07:35:00+00:00').timestamp()
ORDERS=(0,3,4,7)
def register(lang):
    base=HERE/f'Qwen4_{lang.upper()}_12h_additive_diagnostic'
    # Read only registered IDs, not heldout outcomes; preflight source tokenization only.
    L=B.open_lock(base)
    used={p.split(':')[1] for p in L['selected']['heldout']}
    deck=HERE/f'Qwen4_budget_{lang}_preflight'/'pair_deck.json'
    src=read_json(deck)
    candidates=[B.orig.validate_pair(p) for p in src if p['language']==lang and p['split']=='heldout' and p['family'] not in used and p['within_family_order'] in ORDERS and p['tokenizer_preflight_eligible'] and not p.get('neutral_punctuation_variant')]
    candidates.sort(key=lambda x:(x['family'],x['within_family_order']))
    out=HERE/f'Qwen4_{lang.upper()}_screened_extension';out.mkdir(exist_ok=False)
    json_dump(out/'SCREEN_DECK.json',candidates)
    json_dump(out/'EXTENSION_LOCK.json',dict(language=lang,original_run=base.name,original_lock_sha256=B.streaming_sha(base/'LOCK.json'),deck_sha256=B.streaming_sha(out/'SCREEN_DECK.json'),full_tokenizer_preflight_sha256=B.streaming_sha(deck),original_heldout_excluded=sorted(used),source_sha256=B.streaming_sha(__file__),screening_rule='Greedy unpatched recipient official+separate correct and ledger wrong; neutral recipient and neutral donor all three correct. One first eligible fixed-order pair per independent family. Every screened pair retained; no intervention or heldout full-swap score used in eligibility. Frozen original dev-only policies never changed. All selected pairs evaluated with all five seeds and greedy; selection conditional on greedy.',orders=ORDERS,pair_ids=[z['id'] for z in candidates],created_utc=dt.datetime.now(dt.timezone.utc).isoformat(),scope='post-pilot conditional additional holdout cohort; not original pre-registered cohort; within-FP16 additive diagnostic only; no new Kiswahili validation'))
    print(lang,len(candidates),flush=True)
def worker(lang):
    root=HERE/f'Qwen4_{lang.upper()}_screened_extension';lock=read_json(root/'EXTENSION_LOCK.json');base=HERE/lock['original_run'];L=B.open_lock(base)
    assert lock['source_sha256']==B.streaming_sha(__file__) and lock['original_lock_sha256']==B.streaming_sha(base/'LOCK.json') and lock['deck_sha256']==B.streaming_sha(root/'SCREEN_DECK.json')
    p=read_json(base/'FROZEN_POLICY.json');assert p['selected_without_heldout'] and p['status']=='sealed' and p['lock_sha256']==lock['original_lock_sha256']
    json_dump(root/'FROZEN_POLICY_COPY.json',p)
    for folder in ('screen','events','heldout_results'):(root/folder).mkdir(exist_ok=True)
    C=B.Clock(root,DEADLINE);a=SimpleNamespace(runtime='resident16',gpu_window_authorized=True,threads=4,candidate_batch=1,cap_gib=3.5,gate_json=None)
    try:
        r,l,cut=B.init(root,L,a,C)
        l['analysis_scope']+='; POST_PILOT_GREEDY_BEHAVIOR_SCREENED_EXTENSION'
        deck=read_json(root/'SCREEN_DECK.json')
        for q in deck:
            C.check('screen')
            dest=root/'screen'/f'{sha(q["id"])}.json'
            if dest.exists():continue
            e,slots=B.prep(r,q,C);rv,dv=q['recipient_values'],q['donor_values'];out={}
            for role in ('recipient','recipient_neutral','donor'):
                out[role]={}
                for task in TASKS:
                    z=e[role][task];own=role=='donor'
                    if own:z={**z,'gold':str(q[role][task]['key'])}
                    out[role][task]=B.gen(r,z,C,q['id']+':screen:'+role+':'+task,[None],rv=dv if own else rv,dv=rv if own else dv)['None']
            good=lambda z:z['class']=='correct_recipient' and z['terminated']
            R=out['recipient'];eligible=not good(R['ledger']) and good(R['official']) and good(R['separate']) and all(good(out[role][t]) for role in ('recipient_neutral','donor') for t in TASKS)
            json_dump(dest,dict(id=q['id'],family=q['family'],world=q['world'],eligible=eligible,baselines=out,pair_sha256=sha(q)))
            C.event('screen_commit',pair=q['id'],eligible=eligible)
        chosen={}
        for q in deck:
            z=read_json(root/'screen'/f'{sha(q["id"])}.json')
            if z['eligible'] and q['family'] not in chosen:chosen[q['family']]=q
        seal=dict(selected=[z['id'] for z in chosen.values()],all_screened=len(deck),eligible_pairs=sum(read_json(root/'screen'/f'{sha(q["id"])}.json')['eligible'] for q in deck),policy_sha256=B.streaming_sha(root/'FROZEN_POLICY_COPY.json'),screen_sha256={q['id']:B.streaming_sha(root/'screen'/f'{sha(q["id"])}.json') for q in deck},sealed_before_any_patch=True)
        json_dump(root/'SCREEN_SEAL.json',seal)
        for q in chosen.values():
            C.check('heldout');l['seed_family']=q['family']
            dest=root/'heldout_results'/f'{sha(q["id"])}.json'
            if dest.exists():continue
            z=B.heldout(r,l,cut,q,p['policies'],C);json_dump(dest,z);C.event('heldout_commit',id=q['id'],counts=dict(collections.Counter(a['status'] for a in z)))
        json_dump(root/'status.json',{'state':'complete'})
    except B.TimeBudget as e:json_dump(root/'status.json',{'state':'time_budget_stop','operation':str(e)})
    except Exception as e:json_dump(root/'status.json',{'state':'failed','error':repr(e),'traceback':traceback.format_exc()});raise
    finally:
        rows=[z for f in (root/'heldout_results').glob('*.json') for z in read_json(f)]
        s=summary(rows);s.update(screened=len(list((root/'screen').glob('*.json'))),raw_rows=len(rows),status=read_json(root/'status.json') if (root/'status.json').exists() else {},selected=read_json(root/'SCREEN_SEAL.json')['selected'] if (root/'SCREEN_SEAL.json').exists() else [])
        json_dump(root/'summary.json',s)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('stage',choices=['register','worker','queue']);a.add_argument('lang',choices=['en','sw','both']);args=a.parse_args()
    if args.stage=='register':
        for lang in ('en','sw') if args.lang=='both' else (args.lang,):register(lang)
    elif args.stage=='worker':worker(args.lang)
    else:
        # Rank worker is queued behind SW, so wait for exact terminal rank result plus GPU idle.
        import psutil
        rank_log=HERE.parent/'exp3/native_additive_rank_handoff.log'
        while time.time()<DEADLINE-180:
            if rank_log.exists() and 'worker exit' in rank_log.read_text(encoding='utf8',errors='replace'):
                used=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.used','--format=csv,noheader,nounits'],text=True).strip())
                if used<500 and psutil.virtual_memory().available/2**30>=9:break
            time.sleep(10)
        for lang in ('en','sw') if args.lang=='both' else (args.lang,):
            if time.time()>=DEADLINE-60:break
            root=HERE/f'Qwen4_{lang.upper()}_screened_extension'
            with (root/'worker.log').open('ab') as f:
                proc=subprocess.Popen([sys.executable,'-u',__file__,'worker',lang],stdout=f,stderr=f,cwd=HERE,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                print('worker',lang,proc.pid,flush=True)
                try:rc=proc.wait(timeout=max(1,DEADLINE-time.time()))
                except subprocess.TimeoutExpired:proc.terminate();proc.wait(10);rc=124;json_dump(root/'status.json',{'state':'hard_budget_stop'})
                print('exit',lang,rc,flush=True)
