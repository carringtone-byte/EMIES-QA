"""Human-reviewed or owner-authorized unvalidated, time-capped Qwen-only SW E2.

Separate prospective amendment: select arms via archived E1 fallback, never via
new E2 answers. Exact draft rows selected without wording change. Owner authorization
is not linguistic review. A separately reviewed future tranche uses a distinct directory.
"""
import argparse, collections, datetime as dt, hashlib, json, pathlib, re, shutil, subprocess, time
from generate import D, EX, PREFIX, SEEDS, T, CONTROL, ORIGINAL, sha, write_jsonl
from run import atomic, request, render, file_sha
from launch_english import W

BASE = D/'sw_qwen_budget'
REVIEWED_BASE = D/'sw_qwen_budget_reviewed'
OWNER_STATUS = 'OWNER_AUTHORIZED_DRAFT_UNVALIDATED'
REVIEW_STATUS = 'HUMAN_REVIEW_CONFIRMED_SW_QWEN_BUDGET'
MODEL = 'Qwen3-4B'
MODES = ['greedy']+SEEDS
EXTRAS = ['neutral_paraphrase','numeric_present','generic_label']
DEADLINE_UTC = dt.datetime.fromisoformat('2026-12-28T01:15:00+00:00') # 04:15 EAT
TIER_NAMES = {
    0:'all five qualification categories, every family',
    1:'primary scope-0 ledger: no cue versus mention',
    2:'scope-0 no cue versus mention, official and separate',
    3:'scope-0 directed lookup, all tasks',
    4:'scope-1 all original arms, all tasks',
    5:'scope-0 neutral paraphrase, all tasks',
    6:'scope-0 generic versus existing numerical label, all tasks',
}

def tier(r):
    if r['kind']=='control': return 0
    if r['s']==0 and r['arm'] in ('no_cue','mention'):
        return 1 if r['task']=='ledger' else 2
    if r['s']==0 and r['arm']=='lookup': return 3
    if r['s']==1: return 4
    if r['arm']=='neutral_paraphrase': return 5
    if r['arm'] in ('generic_label','numeric_present'):return 6
    raise ValueError(r['id'])

def ordered(r):
    return tier(r),r['family'],r.get('world',''),r['task'],r.get('s',-1),r.get('c',-1),r['id']

def select(rows):
    sw=[r for r in rows if r['language']=='sw' and (r['kind']=='control' or r['arm'] in ORIGINAL+EXTRAS)]
    assert len(sw)==3340==len({r['id'] for r in sw})
    fams={f'F{i:02d}' for i in range(20)}
    assert {r['family'] for r in sw}==fams
    c=collections.Counter((r['family'],r['task']) for r in sw if r['kind']=='control')
    assert c==collections.Counter({(f,t):1 for f in fams for t in CONTROL})
    k=collections.Counter((r['family'],r['s'],r['arm'],r['task']) for r in sw if r['kind']=='recipient')
    assert k==collections.Counter({(f,s,a,t):6 for f in fams for s in (0,1) for a in (ORIGINAL+EXTRAS if s==0 else ORIGINAL) for t in T})
    return sorted(sw,key=ordered)

def draft():
    m=json.loads((D/'draft_manifest.json').read_text(encoding='utf8'))
    for name,h in m['sha256'].items():assert sha(D/name)==h
    rows=[json.loads(s) for s in (D/'draft_deck.jsonl').read_text(encoding='utf8').splitlines()]
    evidence=json.loads((D/'fallback_controls.json').read_text(encoding='utf8'))
    assert evidence['exp2_extras']==EXTRAS
    return m,select(rows),evidence

def validate_review(m,sign):
    assert sign.get('confirmed_human_review') is True and sign.get('sha256')==m['sha256'], 'Actual human signoff must confirm exact reviewed artifact digests'
    assert all(isinstance(sign.get(k),str) and sign[k].strip() for k in ('review_date','reviewer_role_or_id','source_of_confirmation')), 'Review provenance missing'
    assert set(sign.get('family_approvals',{}))=={f'F{i:02d}' for i in range(20)} and all(v is True for v in sign['family_approvals'].values()), 'All 20 families need genuine signoff'

def validate_owner_permission(m,sign):
    assert sign.get('status')==OWNER_STATUS
    assert sign.get('confirmed_owner_permission') is True and sign.get('confirmed_human_review') is False
    assert sign.get('sha256')==m['sha256'], 'Certificate must pin exact original draft artifact digests'
    assert sign.get('source_message_id')=='[private message identifier withheld]'
    assert sign.get('source_quote')=='proceed with the kiswahili prompts you have my permission'
    assert sign.get('source_local_time')=='2026-12-27T23:41:17+03:00'
    assert sign.get('scope')=='Run exact unvalidated new Kiswahili prompt draft as-is under reduced Qwen-only time budget'
    assert sign.get('families')==[f'F{i:02d}' for i in range(20)]
    assert 'family_approvals' not in sign and 'reviewer_role_or_id' not in sign, 'Owner permission must not masquerade as linguistic review'

def plan(rows):
    c=collections.Counter(tier(r) for r in rows)
    return [dict(tier=i,description=TIER_NAMES[i],prompts=c[i],generations=c[i]*len(MODES),cumulative_generations=sum(c[j] for j in range(i+1))*len(MODES)) for i in sorted(c)]

def freeze(approval,unvalidated=False):
    m,rows,evidence=draft()
    sign=json.loads(pathlib.Path(approval).read_text(encoding='utf-8-sig'))
    base=BASE if unvalidated else REVIEWED_BASE
    if unvalidated:validate_owner_permission(m,sign)
    else:validate_review(m,sign)
    base.mkdir(exist_ok=True)
    path=base/'frozen_sw_deck.jsonl';mp=base/'freeze_manifest.json'
    manifest=dict(status=OWNER_STATUS if unvalidated else REVIEW_STATUS,model=MODEL,source_manifest=m,approval=sign,approval_certificate_sha256=sha(pathlib.Path(approval)),
      linguistic_validation='NOT PERFORMED: original draft; explicit owner authorization to proceed, not linguistic review' if unvalidated else 'Human-reviewed exact draft; documented approval',
      scope='Reduced Kiswahili-only Qwen3-4B tranche; original primary contrast, all 20 families and six worlds, six decoding settings; not full bilingual/model panel execution',
      selected_arms=ORIGINAL+EXTRAS,rows=len(rows),modes=MODES,tier_plan=plan(rows),deadline_ceiling_utc=DEADLINE_UTC.isoformat(),e1_control_selection=evidence)
    if path.exists() or mp.exists():
        assert path.exists() and mp.exists(),'Incomplete existing freeze; inspect explicitly'
        old=json.loads(mp.read_text(encoding='utf8'))
        assert old['sha256']==sha(path) and {k:v for k,v in old.items() if k!='sha256'}==manifest,'Immutable existing freeze differs'
    else:
        write_jsonl(path,rows);manifest['sha256']=sha(path);atomic(mp,manifest)
    return deck_check(base)

def deck_check(base=BASE):
    path=base/'frozen_sw_deck.jsonl';mp=base/'freeze_manifest.json'
    assert path.is_file() and mp.is_file(),'No authorised SW budget freeze; no inference authorised'
    manifest=json.loads(mp.read_text(encoding='utf8'))
    assert manifest['status']==(OWNER_STATUS if base==BASE else REVIEW_STATUS)
    m,rows,evidence=draft()
    if manifest['status']==OWNER_STATUS:validate_owner_permission(m,manifest['approval'])
    else:validate_review(m,manifest['approval'])
    assert manifest['source_manifest']==m and manifest['e1_control_selection']==evidence
    assert manifest['sha256']==sha(path)
    actual=[json.loads(s) for s in path.read_text(encoding='utf8').splitlines()]
    assert actual==rows
    assert manifest['tier_plan']==plan(rows) and manifest['modes']==MODES
    return rows,manifest

def now():return dt.datetime.now(dt.timezone.utc)
def deadline(s,max_minutes):
    d=dt.datetime.fromisoformat(s.replace('Z','+00:00'))
    assert d.tzinfo is not None,'Pass explicit time-zone offset'
    d=min(d.astimezone(dt.timezone.utc), DEADLINE_UTC, now()+dt.timedelta(minutes=max_minutes))
    return d

def run(a):
    base=REVIEWED_BASE if a.reviewed_run else BASE
    rows,m=deck_check(base)
    d=deadline(a.deadline,min(60,a.max_minutes))
    remain=lambda: (d-now()).total_seconds()
    assert a.gpu_handoff_confirmed,'Confirm E2 English released the only GPU before starting'
    assert 0<a.max_minutes<=60
    assert remain()>5,'Compute window already closed'
    jobs=[(r,mode) for r in rows for mode in MODES]
    outdir=base/'runs';outdir.mkdir(exist_ok=True)
    stem='Qwen3-4B.sw.budget.both'; target=outdir/(stem+'.jsonl')
    w=W[MODEL];exe=a.server or shutil.which('llama-server')
    assert w.is_file() and exe
    flags=['--host','127.0.0.1','--port',str(a.port),'-c','1536','-t','4','--device','Vulkan1','-ngl','99','--parallel','1','--jinja']
    rt=dict(model=MODEL,linguistic_validation=m['linguistic_validation'],approval_status=m['status'],weights=w.name,weights_sha256=file_sha(w),server=pathlib.Path(exe).name,server_sha256=file_sha(exe),version=subprocess.check_output([exe,'--version'],stderr=subprocess.STDOUT,timeout=max(1,min(15,remain()))).decode(errors='replace').strip(),flags=flags,deck_sha256=m['sha256'],strict='one/two ASCII digits and eos/word stop',modes=MODES,seed_sampling=dict(temperature=.35,top_p=1,top_k=0,min_p=0),n_predict=16,grammar='root ::= [0-9] [0-9]?',demos=EX,format_prefix=PREFIX)
    # Runtime must match previously verified same-model EN inference on checkpoint/server.
    enrt=json.loads((D/'english_only'/'runs'/'Qwen3-4B.en.all.both.runtime.json').read_text(encoding='utf8'))
    for k in ('weights_sha256','server_sha256','version','modes','seed_sampling','grammar','n_predict','demos','format_prefix','strict'):assert rt[k]==enrt[k],k
    lp=outdir/(stem+'.runtime.json')
    if lp.exists():assert rt==json.loads(lp.read_text(encoding='utf8')),'Runtime changed during resume'
    else:atomic(lp,rt)
    previous=[]
    if target.exists():
        with target.open(encoding='utf8') as h:previous=[(r['id'],str(r['mode'])) for r in map(json.loads,h)]
    assert previous==[(r['id'],str(mode)) for r,mode in jobs[:len(previous)]],'Resume prefix mismatch'
    if len(previous)==len(jobs):
        print('Already complete',len(previous),flush=True);return
    try:request(a.port,'/health',timeout=1)
    except OSError:pass
    else:raise RuntimeError(f'Port {a.port} already serving; refuse competing/unknown process')
    def call(endpoint,body=None):
        left=remain()-5
        if left<=0:raise TimeoutError('Budget cutoff reached')
        return request(a.port,endpoint,body,timeout=min(120,left))
    completed=len(previous);reason='complete';started=now();proc=None;last=None
    print('SW budget RUN',completed,'/',len(jobs),'deadline',d.isoformat(),flush=True)
    try:
        if remain()<=5:raise TimeoutError('Budget exhausted during preflight')
        with (outdir/(stem+'.server.log')).open('ab') as log,target.open('a',encoding='utf8',buffering=1) as out:
            proc=subprocess.Popen([exe,'--model',str(w),*flags],stdout=log,stderr=log,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            while remain()>5:
                if proc.poll() is not None:raise RuntimeError(f'Server exited: {proc.returncode}')
                try:
                    if request(a.port,'/health',timeout=min(2,max(.1,remain()-5))).get('status')=='ok':break
                except OSError:pass
                time.sleep(min(1,max(.1,remain()-5)))
            else:raise TimeoutError('Budget expired during model startup')
            for i,(row,mode) in enumerate(jobs[len(previous):],len(previous)+1):
                if remain()<=5:raise TimeoutError('Budget cutoff reached before next completion')
                if last!=row['id']:
                    p=render(a.port,MODEL,EX['sw']+row['prompt'],PREFIX['sw'])
                    tokens=call('/tokenize',dict(content=p,add_special=True,parse_special=True))['tokens']
                    prompt_len=len(tokens);render_hash=hashlib.sha256(p.encode()).hexdigest()
                    last=row['id']
                base=dict(prompt=p,temperature=0 if mode=='greedy' else .35,seed=58120 if mode=='greedy' else mode,cache_prompt=mode!='greedy',n_predict=16,grammar=rt['grammar'],stop=['<|im_end|>'])
                if mode!='greedy':base.update(top_p=1,top_k=0,min_p=0)
                resp=call('/completion',base)
                raw=resp['content'];stop=resp['stop_type']
                okform=bool(re.fullmatch(r'[0-9]{1,2}',raw.strip())) and stop in ('eos','word')
                out.write(json.dumps(dict(id=row['id'],model=MODEL,mode=mode,raw=raw,stop=stop,parsed=okform,ok=int(okform and raw.strip()==row['key']),prompt_tokens=prompt_len,prompt_tokens_server=resp.get('tokens_evaluated'),render_sha=render_hash,rendered_prompt=p,tier=tier(row)),ensure_ascii=False,separators=(',',':'))+'\n')
                completed=i
                if i%100==0 or i==len(jobs):print('SW',i,len(jobs),'tier',tier(row),'remaining_s',round(remain()),flush=True)
    except (TimeoutError,OSError) as e:
        reason=f'time cap or runtime error: {type(e).__name__}: {e}'
    except Exception as e:
        reason=f'runtime error: {type(e).__name__}: {e}'
        raise
    finally:
        if proc is not None and proc.poll() is None:
            proc.terminate()
            try:proc.wait(timeout=max(.1,min(4,remain())))
            except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=4)
        counts=collections.Counter(tier(r) for r,mode in jobs[:completed])
        atomic(outdir/(stem+'.status.json'),dict(model=MODEL,approval_status=m['status'],linguistic_validation=m['linguistic_validation'],done=completed,expected=len(jobs),started_utc=started.isoformat(),ended_utc=now().isoformat(),deadline_utc=d.isoformat(),reason=reason,tier_completed=dict(counts),plan=m['tier_plan']))
        print('SW stopped',completed,len(jobs),reason,flush=True)

def self_test():
    m,rows,_=draft()
    p=plan(rows)
    assert [x['generations'] for x in p]==[600,1440,2880,2160,6480,2160,4320]
    assert sum(x['generations'] for x in p)==20040
    # Template is explicitly not signoff: refusal, with no write or inference.
    template=json.loads((D/'HUMAN_REVIEW_CONFIRMATION_TEMPLATE.json').read_text(encoding='utf8'))
    try:validate_review(m,template)
    except AssertionError:pass
    else:raise AssertionError('Failed to refuse unsigned template')
    try:validate_owner_permission(m,template)
    except AssertionError:pass
    else:raise AssertionError('Failed to refuse unsigned template as an owner waiver')
    assert all(r['language']=='sw' and not r['id'].endswith(':donor') for r in rows)
    assert deadline('2026-12-28T11:35:00+03:00',60)<=DEADLINE_UTC
    print('PASS: plan counts, tier order, strict SW-only scope, unreviewed freeze refusal, timezone-aware deadline. No model load, freeze or generation.')

def main():
    ap=argparse.ArgumentParser();cmd=ap.add_mutually_exclusive_group(required=True)
    cmd.add_argument('--plan',action='store_true');cmd.add_argument('--self-test',action='store_true');cmd.add_argument('--freeze',metavar='REAL_SIGNOFF_JSON');cmd.add_argument('--freeze-unvalidated',metavar='OWNER_CERTIFICATE_JSON');cmd.add_argument('--run',action='store_true')
    ap.add_argument('--deadline',default='2026-12-28T04:15:00+03:00');ap.add_argument('--max-minutes',type=float,default=60)
    ap.add_argument('--reviewed-run',action='store_true',help='Use separate actually human-reviewed freeze instead of owner-authorized unvalidated tranche');ap.add_argument('--gpu-handoff-confirmed',action='store_true');ap.add_argument('--port',type=int,default=18823);ap.add_argument('--server')
    a=ap.parse_args()
    if a.self_test:self_test()
    elif a.plan:
        m,rows,evidence=draft();print(json.dumps(dict(status='PLAN; NOT FROZEN OR RUN',draft_sha256=m['sha256'],selected_arms=ORIGINAL+EXTRAS,tiers=plan(rows),max_minutes=60,deadline_ceiling_utc=DEADLINE_UTC.isoformat()),indent=2))
    elif a.freeze:
        rows,m=freeze(a.freeze);print('Human-reviewed SW budget freeze',len(rows),m['sha256'])
    elif a.freeze_unvalidated:
        rows,m=freeze(a.freeze_unvalidated,unvalidated=True)
        print('Owner-authorized SW budget freeze; DRAFT UNVALIDATED',len(rows),m['sha256'])
    else:run(a)
if __name__=='__main__':main()

