"""Rescore complete exact generated answers. Families, not prompt rows/seeds, are units."""
import argparse, collections, csv, hashlib, json, math, pathlib, random, re, statistics, sys
from generate import D, SEEDS, T, CONTROL
def load_rows(path):return [json.loads(x) for x in path.read_text(encoding='utf-8-sig').splitlines()]
def classify(r,y):
    raw=y['raw'].strip(); stop=y['stop']; parsed=bool(re.fullmatch(r'[0-9]{1,2}',raw)) and stop in ('eos','word')
    ok=parsed and raw==r['key']
    assert 'ok' not in y or bool(y['ok'])==ok
    assert 'parsed' not in y or bool(y['parsed'])==parsed
    if ok:return 1,'correct'
    if not parsed:return 0,'format_or_stop_failure'
    if raw=='0':return 0,'abstention'
    v={k:str(val) for k,val in r['values'].items()}
    if raw==v['source0'] or raw==v['source1']:
        source=0 if raw==v['source0'] else 1
        return 0,'licensed_reading' if r.get('licensed_source')==source else 'unlicensed_reading'
    if raw==v['ledger']:return 0,'ledger_value'
    if raw==v['separate']:return 0,'separate_fact_value'
    return 0,'other_response'
def exact_signflip(diffs):
    # d_i is integer net correct-count change within each family's six worlds.
    # Symmetric sign-flipping of family contrasts (conditionally exchangeable under null).
    c=collections.Counter({0:1})
    for v in diffs:
        nxt=collections.Counter()
        for k,n in c.items():
            nxt[k+v]+=n;nxt[k-v]+=n
        c=nxt
    obs=abs(sum(diffs));return sum(n for k,n in c.items() if abs(k)>=obs)/2**len(diffs)
def quantile(x,p):
    x=sorted(x);j=(len(x)-1)*p; k=int(j); f=j-k
    return x[k]*(1-f)+x[min(k+1,len(x)-1)]*f
def boot(diffs,nworld=6):
    rng=random.Random(20261227); n=len(diffs); out=[]
    for _ in range(20000):
        out.append(100*sum(rng.choice(diffs) for _ in range(n))/(n*nworld))
    return [quantile(out,.025),quantile(out,.975)]
def cells(by):
    # by is map id->(frozen row, result, correctness, source error)
    core=[(r,ok,err) for r,y,ok,err in by.values() if r['kind']=='recipient']
    cc={}; keys={}
    for r,ok,e in core:
        k=(r['s'],r['arm'],r['task']);cc.setdefault(k,[]).append((r,ok,e))
        keys[r['family'],r['world'],*k]=ok
    arms=sorted({(s,a) for s,a,t in cc})
    ans={}
    for s,a in arms:
        vals={}
        for t in T:
            rr=cc.get((s,a,t),[])
            vals[t]=dict(n=len(rr),correct=sum(ok for r,ok,e in rr),errors=dict(collections.Counter(e for r,ok,e in rr if not ok)))
        worlds=[(f,w) for f,w,ss,aa,t in keys if (ss,aa,t)==(s,a,'official') and all((f,w,s,a,tt) in keys for tt in T)]
        vals['joint']=dict(n=len(worlds),correct=sum(all(keys[f,w,s,a,t] for t in T) for f,w in worlds))
        ans[f'{s}:{a}']=vals
    return ans,keys
def contrasts(keys,scope,condition_a,condition_b,task,families):
    # a minus b, family-level estimates only when full paired 6-world data present.
    ds=[];pairs=[];result={}
    for f in sorted(families):
        worlds=[]
        for w in ('00','01','02','10','11','12'):
            if task=='joint':
                a=[keys.get((f,w,scope,condition_a,t)) for t in T]
                b=[keys.get((f,w,scope,condition_b,t)) for t in T]
                if None in a or None in b:continue
                x=int(all(a));z=int(all(b))
            else:
                x=keys.get((f,w,scope,condition_a,task));z=keys.get((f,w,scope,condition_b,task))
                if x is None or z is None:continue
            worlds.append((w,x,z))
        diff=sum(x-z for w,x,z in worlds)
        result[f]={'paired_worlds':len(worlds),'a_correct':sum(x for w,x,z in worlds),'b_correct':sum(z for w,x,z in worlds),'net':diff,'pp':100*diff/len(worlds) if worlds else None,'gains':sum(x>z for w,x,z in worlds),'losses':sum(x<z for w,x,z in worlds)}
        if len(worlds)==6:ds.append(diff)
        pairs.extend((f,w,x,z) for w,x,z in worlds)
    out=dict(condition_a=condition_a,condition_b=condition_b,scope=scope,task=task,n_families_complete=len(ds),n_families_expected=len(families),paired_worlds=len(pairs),paired_gain=sum(x>z for f,w,x,z in pairs),paired_loss=sum(x<z for f,w,x,z in pairs),family=result)
    if len(ds)==len(families) and len(ds)>0:
        out.update(family_macro_pp=100*sum(ds)/(6*len(ds)),family_bootstrap_ci95=boot(ds),family_exact_signflip_p=exact_signflip(ds))
    else:
        out.update(family_macro_pp=None,family_bootstrap_ci95=None,family_exact_signflip_p=None)
    return out
def summarize(deck,output_rows,english_only=False):
    index={r['id']:r for r in deck};assert len(index)==len(deck)
    families=sorted({r['family'] for r in deck})
    expected_by_lang={lang:{r['id'] for r in deck if r['language']==lang} for lang in ('en','sw')}
    groups=collections.defaultdict(dict)
    for y in output_rows:
        r=index[y['id']];ok,e=classify(r,y);k=y['model'],str(y['mode']),r['language']
        if r['id'] in groups[k]:raise ValueError(f"duplicate output at {k} {r['id']}")
        groups[k][r['id']]=(r,y,ok,e)
    summary=[];family_csv=[]
    for (model,mode,lang),by in sorted(groups.items()):
        quals={t:[ok for r,y,ok,e in by.values() if r['kind']=='control' and r['task']==t] for t in CONTROL}
        control_counts={t:dict(n=len(v),correct=sum(v)) for t,v in quals.items()}
        controls_complete=all(len(v)==len(families) for v in quals.values())
        qualified=controls_complete and sum(sum(v) for v in quals.values())>=math.ceil(.9*5*len(families)) and min(sum(v) for v in quals.values())>=math.ceil(.75*len(families))
        result_cells,keys=cells(by)
        # fixed primary and original scoped variants; mechanism-isolation controls are secondary.
        arm_pairs=[('mention','no_cue'),('lookup','no_cue'),('lookup','mention'),('neutral_paraphrase','no_cue'),('numeric_present','numeric_absent'),('nonnumeric_present','nonnumeric_absent'),('numeric_present','nonnumeric_present'),('numeric_absent','nonnumeric_absent'),('ledger_mention','generic_label'),('numeric_present','generic_label'),('generic_label','no_cue')]
        rows=[]
        for s in (0,1):
            for a,b in arm_pairs:
                if f'{s}:{a}' not in result_cells or f'{s}:{b}' not in result_cells:continue
                for t in T+['joint']:
                    c=contrasts(keys,s,a,b,t,families)
                    rows.append(c)
                    for f,v in c['family'].items():family_csv.append(dict(model=model,mode=mode,language=lang,qualified=qualified,scope=s,arm_a=a,arm_b=b,task=t,family=f,**v))
        summary.append(dict(model=model,mode=mode,language=lang,rows=len(by),expected=len(expected_by_lang[lang]),complete=set(by)==expected_by_lang[lang],control_complete=controls_complete,qualified=qualified,controls=control_counts,cells=result_cells,contrasts=rows))
    # Qualification across both EN and SW for each checkpoint and sampling setting.
    lookup={(x['model'],x['mode'],x['language']):x for x in summary}
    for x in summary:
        other=lookup.get((x['model'],x['mode'],'sw' if x['language']=='en' else 'en'))
        x['bilingually_qualified']=None if english_only else bool(x['qualified'] and other and other['qualified'])
        x['qualification_scope']='English-only' if english_only else 'bilingual'
    seeded=[]
    for model in sorted({x['model'] for x in summary}):
        for lang in (('en',) if english_only else ('en','sw')):
            byseed={x['mode']:x for x in summary if x['model']==model and x['language']==lang}
            values={}
            for m in map(str,SEEDS):
                x=byseed.get(m)
                if not x:continue
                c=next((c for c in x['contrasts'] if (c['scope'],c['condition_a'],c['condition_b'],c['task'])==(0,'mention','no_cue','ledger')),None)
                if c and c['family_macro_pp'] is not None:values[m]=dict(delta_pp=c['family_macro_pp'],qualified=x['qualified'] if english_only else x['bilingually_qualified'])
            seeded.append(dict(model=model,language=lang,seeds=values,mean_pp=statistics.mean(v['delta_pp'] for v in values.values()) if len(values)==5 else None,sd_pp=statistics.stdev(v['delta_pp'] for v in values.values()) if len(values)==5 else None,qualifying_runs=sum(v['qualified'] for v in values.values())))
    return dict(families=families,scope='English-only prospective tranche; original Kiswahili primary not evaluated' if english_only else 'bilingual',primary='English secondary Qwen3-4B greedy scope 0 ledger mention minus no cue; family as independent unit; original SW primary pending' if english_only else 'Qwen3-4B Kiswahili greedy scope 0 ledger mention minus no cue; family as independent unit',gate='90% pooled and 75% each of 5 categories in each evaluated language; English-only results never imply bilingual qualification',seed_summary=seeded,results=summary),family_csv


def self_test():
    rows=[r for r in load_rows(D/'draft_deck.jsonl') if r['family'] in ('F00','F01') and (r['kind']=='control' or r['arm'] in ('no_cue','mention'))]
    fake=[]
    for r in rows:
        raw=r['key']
        if r['kind']=='recipient' and r['s']==0 and r['arm']=='mention' and r['task']=='ledger':raw='0'
        fake.append(dict(id=r['id'],model='SYNTHETIC_ORACLE_UNIT_TEST',mode='greedy',raw=raw,stop='eos',parsed=True,ok=int(raw==r['key'])))
    report,fam=summarize(rows,fake)
    assert all(r['qualified'] for r in report['results'])
    for x in report['results']:
        c=next(c for c in x['contrasts'] if (c['scope'],c['condition_a'],c['condition_b'],c['task'])==(0,'mention','no_cue','ledger'))
        assert c['family_macro_pp']==-100 and c['paired_loss']==12 and c['family_exact_signflip_p']==.5
        assert c['family_bootstrap_ci95']==[-100,-100]
        assert x['cells']['0:mention']['ledger']['errors']=={'abstention':12}
    assert exact_signflip([0,0])==1 and exact_signflip([6,-6])==1
    print('PASS: synthetic scorer unit test only (no model inference)')
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--self-test',action='store_true')
    ap.add_argument('--input',nargs='+',help='List actual result JSONL files; do not pass duplicate rows')
    ap.add_argument('--output');ap.add_argument('--english-only',action='store_true')
    a=ap.parse_args()
    if a.self_test:self_test();return
    from run import deck_check
    deck,manifest=deck_check(a.english_only); assert a.input
    allrows=[]
    for src in a.input:allrows.extend(load_rows(pathlib.Path(src)))
    report,fam=summarize(deck,allrows,a.english_only)
    out=pathlib.Path(a.output or (D/'english_only'/'scores.json' if a.english_only else D/'scores.json'))
    report['frozen_deck_sha256']=manifest['sha256'];report['result_files']={str(pathlib.Path(x).name):hashlib.sha256(pathlib.Path(x).read_bytes()).hexdigest() for x in a.input}
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    if fam:
        with out.with_suffix('.family.csv').open('w',encoding='utf-8-sig',newline='') as h:
            w=csv.DictWriter(h,fieldnames=list(fam[0]));w.writeheader();w.writerows(fam)
    print('Scored actual output rows:',len(allrows),'model/language/mode cells:',len(report['results']))
if __name__=='__main__':main()


