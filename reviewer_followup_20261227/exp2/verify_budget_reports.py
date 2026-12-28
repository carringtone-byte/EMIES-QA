"""Outcome-blind E2 stream provenance verification and optional parent-only reports.
E4 selectors must not open the reports. No raw answer fields read by verifier.
"""
import argparse, collections, csv, hashlib, json, pathlib, time
from generate import D, EX, PREFIX, SEEDS
from run import MODELS, deck_check, atomic
from launch_english import W
from score import summarize
MODES=['greedy']+SEEDS
ROOT=D/'english_only'; REP=ROOT/'reports_parent_only'
def ordered(rows):
    return sorted(rows,key=lambda r:(r['kind']!='control',r['language'],r['family'],r.get('world',''),r.get('task',''),r.get('s',-1),r.get('c',-1)))
def verify_stream(rows,path,model,lang='en',collect=False):
    n=0;digest=hashlib.sha256();jobs=[(r,m) for r in rows for m in MODES]
    output=[];last_tokens={};start_size=path.stat().st_size;counted=0;verified=0
    with path.open('rb') as h:
        while counted<start_size:
            line=h.readline(start_size-counted)
            if not line:break
            counted+=len(line)
            if not line.endswith(b'\n'):break
            digest.update(line);verified+=len(line)
            assert n<len(jobs),'More rows than frozen job order'
            y=json.loads(line);row,mode=jobs[n]
            assert y['id']==row['id'] and y['mode']==mode and y['model']==model,('job ordering mismatch',n)
            p=y['rendered_prompt']
            assert isinstance(p,str) and EX[lang]+row['prompt'] in p and p.endswith(PREFIX[lang]),('render body mismatch',n)
            if model=='Qwen3-4B':
                expected='<|im_start|>user\n'+EX[lang]+row['prompt']+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'+PREFIX[lang]
                assert p==expected,('Qwen template mismatch',n)
            ph=hashlib.sha256(p.encode()).hexdigest();assert ph==y['render_sha'],('render SHA mismatch',n)
            toks=y['prompt_tokens'];assert isinstance(toks,int) and toks>0,('invalid token count',n)
            meta=dict(id=row['id'],tokens=toks,render_sha=ph)
            if n%len(MODES)==0:last_tokens=meta
            else:assert last_tokens==meta,('same row mode render drift',n)
            n+=1
            if collect:output.append(y)
    complete=n==len(jobs) and verified==start_size and path.stat().st_size==start_size
    result=dict(file=str(path),rows=n,expected=len(jobs),complete=complete,prefix_sha256=digest.hexdigest(),snapshot_bytes=start_size,verified_bytes=verified)
    if complete:result['file_sha256']=digest.hexdigest()
    return result,output

def rt_verify(rt,manifest,model):
    e1=json.loads((D.parent/'exp1'/(model.replace('.','_')+'.runtime.json')).read_text(encoding='utf8'))
    assert rt['model']==model and rt['deck_sha256']==manifest['sha256']
    assert rt['weights_sha256']==e1['sha256'] and rt['version'].strip()==e1['version'].strip()
    assert rt['weights']==W[model].name and len(rt['server_sha256'])==64
    assert rt['modes']==MODES and rt['demos']==EX and rt['format_prefix']==PREFIX
    assert rt['seed_sampling']==dict(temperature=.35,top_p=1,top_k=0,min_p=0) and rt['n_predict']==16 and rt['grammar']=='root ::= [0-9] [0-9]?'
    flags=rt['flags'];old=e1['flags'];assert flags[:3]+flags[4:]==old[:3]+old[4:],'Flags differ from E1 other than port'
    return dict(model=model,weights_sha256=rt['weights_sha256'],server_sha256=rt['server_sha256'],runtime_version=rt['version'],deck_sha256=manifest['sha256'],modes=rt['modes'],runtime_flags=flags)

def en_verify(models,collect=False):
    rows,m=deck_check(True);rows=ordered(rows);summaries=[];results={}
    for model in models:
        stem=model.replace('.','_')+'.en.all.both';path=ROOT/'runs'/(stem+'.jsonl');rp=ROOT/'runs'/(stem+'.runtime.json')
        if not path.exists():
            summaries.append(dict(model=model,rows=0,expected=len(rows)*len(MODES),complete=False,status='not started'));continue
        assert rp.is_file(),'Output stream without runtime manifest'
        rt=json.loads(rp.read_text(encoding='utf8'));provenance=rt_verify(rt,m,model)
        info,out=verify_stream(rows,path,model,collect=False)
        info.update(provenance);summaries.append(info)
        if collect and info['complete']:
            again,out=verify_stream(rows,path,model,collect=True)
            assert again=={k:v for k,v in info.items() if k in again}
            results[model]=out
    return rows,m,summaries,results

def write_report(deck,out,provenance,dest,english_only,sw_unvalidated=False):
    dest.mkdir(exist_ok=True,parents=True)
    report,fam=summarize(deck,out,english_only=english_only);report['verified_output_streams']=provenance
    if sw_unvalidated:
        report['scope']='English frozen data plus owner-authorized Kiswahili draft, NOT linguistically validated; SW analyses exploratory'
        report['primary']='Original prespecified Kiswahili scope-0 greedy Qwen3 ledger mention-minus-no cue contrast; draft exploratory result only, not a confirmatory linguistic generalization'
        report['gate']='Model performance on 90/100 pooled and at least 15/20 each control category assessed separately in each language. No bilingual linguistic validation or bilingual qualification claim.'
        report['linguistic_validation']='OWNER_AUTHORIZED_DRAFT_UNVALIDATED'
        for x in report['results']:
            x['bilingually_qualified']=None
            x['qualification_scope']='Evaluated-language performance controls only; no bilingual qualification claim'
            x['linguistic_validation']='Draft unvalidated' if x['language']=='sw' else 'English prospective tranche'
        lookup={(x['model'],x['language'],x['mode']):x for x in report['results']}
        for seed in report['seed_summary']:
            for mode,res in seed['seeds'].items():
                res['qualified']=lookup[seed['model'],seed['language'],mode]['qualified']
                res['qualification_scope']='per-language performance controls only'
            seed['qualifying_runs']=sum(v['qualified'] for v in seed['seeds'].values())
        for x in fam:x['linguistic_validation']='Draft unvalidated' if x['language']=='sw' else 'English prospective tranche'
    atomic(dest/'scores.json',report)
    with (dest/'family.csv').open('w',encoding='utf-8-sig',newline='') as h:
        if fam:
            w=csv.DictWriter(h,fieldnames=list(fam[0]));w.writeheader();w.writerows(fam)
    lines=['# Experiment 2 result report (parent only)','',report['scope'],'',f"Prespecified primary: {report['primary']}",'',report['gate'],'','All effects are differences in exact answer accuracy. Seed repetitions are not independent families. No withheld data are shared with E4 selectors.','']
    for x in report['results']:
        lines += [f"## {x['model']} / {x['language']} / {x['mode']}",'',f"Rows {x['rows']}/{x['expected']} | evaluated-language qualification: {x['qualified']} | bilingual qualification: {x['bilingually_qualified']}",'',
                  '| Qualification category | Correct / n |','|---|---:|']
        for name,v in x['controls'].items():lines.append(f"| {name} | {v['correct']}/{v['n']} |")
        lines += ['', '| Scope/arm | Official | Ledger | Separate fact | Joint |','|---|---:|---:|---:|---:|']
        for key,v in x['cells'].items():lines.append('| '+key+' | '+' | '.join(f"{v[t]['correct']}/{v[t]['n']}" for t in ('official','ledger','separate','joint'))+' |')
        lines += ['', '| Scope | Contrast A minus B | Task | Complete families | Gains | Losses | Effect (pp) | 95% CI | Sign-flip p |','|---:|---|---|---:|---:|---:|---:|---:|---:|']
        for c in x['contrasts']:
            pp=c['family_macro_pp'];ci=c['family_bootstrap_ci95'];p=c['family_exact_signflip_p']
            lines.append(f"| {c['scope']} | {c['condition_a']} - {c['condition_b']} | {c['task']} | {c['n_families_complete']}/{c['n_families_expected']} | {c['paired_gain']} | {c['paired_loss']} | {pp:.3f} | [{ci[0]:.3f},{ci[1]:.3f}] | {p:.6g} |" if pp is not None else f"| {c['scope']} | {c['condition_a']} - {c['condition_b']} | {c['task']} | {c['n_families_complete']}/{c['n_families_expected']} | {c['paired_gain']} | {c['paired_loss']} | â€” | â€” | â€” |")
        lines += ['','Full error-source counts, per-family paired details and individual seed contrasts are in scores.json and family.csv.','']
    lines += ['## Primary seed sensitivity','','| Model | Language | Seed deltas (pp) | Mean | SD | Qualified runs |','|---|---|---|---:|---:|---:|']
    for s in report['seed_summary']:
        seed=', '.join(f"{k}:{v['delta_pp']:.2f}" for k,v in s['seeds'].items());mean=s['mean_pp'];sd=s['sd_pp']
        lines.append(f"| {s['model']} | {s['language']} | {seed} | {mean:.3f} | {sd:.3f} | {s['qualifying_runs']} |" if mean is not None else f"| {s['model']} | {s['language']} | {seed} | â€” | â€” | {s['qualifying_runs']} |")
    (dest/'REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
    assert len(out)==sum(x['rows'] for x in report['results'])
    print('Report saved (no outcome details printed):',dest,'outputs',len(out),flush=True)

def sw_report(reviewed=False):
    from sw_budget import deck_check as swcheck,BASE,REVIEWED_BASE,MODEL,OWNER_STATUS
    en,m,info,enout=en_verify([MODEL],collect=True)
    assert MODEL in enout,'Need verified complete EN Qwen for bilingual gate'
    base=REVIEWED_BASE if reviewed else BASE
    sw,sm=swcheck(base)
    rtpath=base/'runs'/'Qwen3-4B.sw.budget.both.runtime.json';path=base/'runs'/'Qwen3-4B.sw.budget.both.jsonl'
    assert rtpath.is_file() and path.is_file()
    rt=json.loads(rtpath.read_text(encoding='utf8'));p=rt_verify(rt,sm,MODEL)
    assert rt['linguistic_validation']==sm['linguistic_validation'] and rt['approval_status']==sm['status']
    s_info,out=verify_stream(sw,path,MODEL,'sw',collect=True);s_info.update(p)
    s_info.update(linguistic_validation=sm['linguistic_validation'],approval_status=sm['status'])
    # Truncated SW secondary stages are scored as partial, family p/CI only
    # where every one of the 20 family contrasts is complete.
    write_report(en+sw,enout[MODEL]+out,info+[s_info],REP/('qwen_combined_sw_reviewed' if reviewed else 'qwen_combined_sw_DRAFT_UNVALIDATED'),english_only=False,sw_unvalidated=sm['status']==OWNER_STATUS)

def self_test():
    import tempfile
    rows,m=deck_check(True);row=ordered(rows)[0];fake=dict(id=row['id'],model='Qwen3-4B',mode='greedy',rendered_prompt='<|im_start|>user\n'+EX['en']+row['prompt']+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'+PREFIX['en'],prompt_tokens=19)
    fake['render_sha']=hashlib.sha256(fake['rendered_prompt'].encode()).hexdigest()
    # Synthetic metadata fixture has no raw, parsed or correctness fields.
    with tempfile.TemporaryDirectory() as d:
        path=pathlib.Path(d)/'fixture.jsonl'
        path.write_text(''.join(json.dumps(dict(fake,mode=m))+'\n' for m in MODES),encoding='utf8')
        p,out=verify_stream([row],path,'Qwen3-4B');assert p['complete'] and p['rows']==6 and out==[]
        path.write_bytes(path.read_bytes()+b'{"unfinished":')
        p,out=verify_stream([row],path,'Qwen3-4B');assert not p['complete']
        path.write_text(json.dumps(dict(fake,id='wrong'))+'\n',encoding='utf8')
        try:verify_stream([row],path,'Qwen3-4B')
        except AssertionError:pass
        else:raise AssertionError('Wrong prefix accepted')
    print('PASS: synthetic metadata-only fixture, no answer content, no actual stream access or scoring.')

def main():
    a=argparse.ArgumentParser();a.add_argument('--models',nargs='+',choices=MODELS,default=list(MODELS));a.add_argument('--report-complete',action='store_true');a.add_argument('--sw-report',action='store_true');a.add_argument('--sw-reviewed-report',action='store_true');a.add_argument('--self-test',action='store_true')
    q=a.parse_args()
    if q.self_test:self_test();return
    if q.sw_report or q.sw_reviewed_report:sw_report(q.sw_reviewed_report);return
    rows,m,info,out=en_verify(q.models,collect=q.report_complete)
    print(json.dumps(dict(status='OUTCOME-BLIND VERIFICATION' if not q.report_complete else 'PARENT-ONLY REPORT AUTHORISED BY CLI',models=info),indent=2))
    if q.report_complete:
        for model,answers in out.items():write_report(rows,answers,[x for x in info if x['model']==model],REP/model.replace('.','_'),True)
if __name__=='__main__':main()

