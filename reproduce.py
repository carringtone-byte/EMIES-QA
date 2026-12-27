"""Offline, independent rescore of archived model outputs. Python 3.11+, stdlib only."""
from pathlib import Path
import argparse, collections, gzip, hashlib, itertools, json, re, statistics
ROOT=Path(__file__).resolve().parent
R=ROOT/'archive/windows/resolution'
C=R/'confirmation_followup'
P=C/'primary_model_panel'
CLOUD=ROOT/'archive/cloud/panel'
SEEDS=[17,29,43,71,101]
NORMAL={'eos','word'}
MODELS=['Qwen3-4B','Qwen2_5-1_5B','AfriqueQwen3_5-4B-Instruct-v2','Tiny-Aya-Global','Crane-Swahili-Gemma-1B','Qwen3-1_7B','Qwen2_5-0_5B','SmolLM2-135M','MORENA-1.5B','KW5-230M']
EX={
'en':'Example 1. Gauge A showed 21. Gauge B showed 57. What did gauge A show? Answer: 21.\nExample 2. The official weight is unknown. What is the official weight? Answer: 0.\nNow answer the following question:\n',
'sw':'Mfano 1. Kipima A kilionyesha 21. Kipima B kilionyesha 57. Kipima A kilionyesha nini? Jibu: 21.\nMfano 2. Uzito rasmi haujulikani. Uzito rasmi ni upi? Jibu: 0.\nSasa jibu swali lifuatalo:\n'}
# Keep exact newlines (written as escapes in the source).
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def jsonl(p): return [json.loads(x) for x in p.read_text(encoding='utf-8').splitlines() if x.strip()]
def digest(p):
    with p.open('rb') as handle:
        return hashlib.file_digest(handle,'sha256').hexdigest()
def verify():
    n=0
    for line in (ROOT/'ARCHIVE_SHA256SUMS.txt').read_text(encoding='utf8').splitlines():
        sha,path=line.split('  ',1)
        assert digest(ROOT/path)==sha, path
        n+=1
    return n
def parsed(raw,stop,digit=False,unknown_word='unknown'):
    if stop not in NORMAL: return None
    m=re.fullmatch('[0-9]{1,2}' if digit else rf'([0-9]+|{re.escape(unknown_word)})[.]?',raw.strip(),re.IGNORECASE)
    return (m.group(0) if digit else m.group(1).lower()) if m else None
def join(deck,raw,digit=False,require_order=True):
    by={r['id']:r for r in deck}
    assert len(by)==len(deck)
    assert len(raw)==len(deck)
    assert len({r['id'] for r in raw})==len(deck)
    if require_order: assert [r['id'] for r in raw]==[r['id'] for r in deck]
    else: assert {r['id'] for r in raw}==set(by)
    for z in raw:
        d=by[z['id']]; gold=d.get('gold',d.get('key'))
        a=parsed(z['raw'],z['stop'],digit,unknown_word='haijulikani' if d.get('language')=='sw' and not digit else 'unknown')
        row=dict(deck=d,record=z,parsed_answer=a,correct=int(a==str(gold)))
        if 'ok' in z: assert row['correct']==z['ok'],z['id']
        if 'correct' in z: assert row['correct']==z['correct'],z['id']
        yield row
def agg(rows):
    rows=list(rows)
    return dict(n=len(rows),correct=sum(x['correct'] for x in rows),parseable=sum(x['parsed_answer'] is not None for x in rows),stops=dict(collections.Counter(x['record']['stop'] for x in rows)))
def baseline(rows):
    idx={x['deck']['id']:x for x in rows}; out={}
    for t in ('stock','routed','ledger','spectator'):
        active=[r for r in rows if r['deck']['task']==t and r['deck']['selector']!=2]
        inactive=[r for r in rows if r['deck']['task']==t and r['deck']['selector']==2]
        pick=lambda f,m,o,z:idx[f'{f}:{m}:{o}:{z}:{t}']['correct']
        out[t]={'active':agg(active),'inactive':agg(inactive),'pairs':sum(all(pick(f,m,o,s) for s in range(2)) for f,m,o in itertools.product(range(8),range(2),range(2))),
          'quartets':sum(all(pick(f,m,o,s) for m,s in itertools.product(range(2),repeat=2)) for f,o in itertools.product(range(8),range(2)))}
    out['complete_families']=sum(all(idx[f'{f}:{m}:{o}:{s}:{t}']['correct'] for m,o,s,t in itertools.product(range(2),range(2),range(3),('stock','ledger','spectator'))) for f in range(8))
    out['unrelated_unknown']=sum(r['parsed_answer']=='unknown' for r in rows if r['deck']['task']=='spectator')
    return out
def wording(rows):
    out={}
    for x in rows:
        d=x['deck']; edit=':'.join(d['id'].split(':')[-2:]); k=f"{edit}:{d['task']}:{'inactive' if d['selector']==2 else 'active'}"
        out.setdefault(k,[]).append(x)
    return {k:agg(v) for k,v in sorted(out.items())}
def six_arm(rows):
    out={'whole':agg(rows),'arms':{},'controls':{}}
    for s,c in itertools.product(range(2),range(3)):
        for t in ('official','ledger','separate'):
            z=[r for r in rows if r['deck']['stage']=='core' and (r['deck']['scope'],r['deck']['cue'],r['deck']['task'])==(s,c,t)]
            out['arms'][f'{s}:{c}:{t}']=agg(z)
    for t in ('source0','source1','ledger','separate','unknown'):
        out['controls'][t]=agg(r for r in rows if r['deck']['stage']=='qualification' and r['deck']['task']==t)
    return out
def panel(rows):
    result={}
    for lang in ('en','sw'):
        rr=[r for r in rows if r['deck']['language']==lang]
        controls={t:sum(r['correct'] for r in rr if 's' not in r['deck'] and r['deck']['task']==t) for t in ('source0','source1','ledger','separate','unknown')}
        for t in controls: assert len([r for r in rr if 's' not in r['deck'] and r['deck']['task']==t])==4
        cells={}; arm={}
        for s,c in itertools.product(range(2),range(3)):
            q=[r for r in rr if r['deck'].get('s')==s and r['deck'].get('c')==c]
            vals={(r['deck']['id'].split(':')[1],r['deck']['id'].split(':')[2],r['deck']['task']):r['correct'] for r in q}
            assert len(vals)==72
            cells[f'{s}:{c}']={t:sum(v for k,v in vals.items() if k[-1]==t) for t in ('official','ledger','separate')}
            cells[f'{s}:{c}']['joint']=sum(v and vals[f,w,'ledger'] and vals[f,w,'separate'] for (f,w,t),v in vals.items() if t=='official')
            arm[s,c]=vals
        paired={}
        for task in ('official','ledger','separate'):
            ds=[arm[0,1][k]-v for k,v in arm[0,0].items() if k[-1]==task]
            assert len(ds)==24
            paired[task]={'gain':sum(d>0 for d in ds),'loss':sum(d<0 for d in ds),'delta_pp':100*sum(ds)/24}
        result[lang]={'controls':controls,'qualified':sum(controls.values())>=18 and min(controls.values())>=3,'cells':cells,'paired':paired,'wrong_format':sum(r['parsed_answer'] is None for r in rr)}
    return result
def render_qwen(body,model,digit,lang):
    if digit: body=EX[lang]+body
    p='<|im_start|>user\n'+body+'<|im_end|>\n<|im_start|>assistant\n'
    if model.startswith('Qwen3'): p+='<think>\n\n</think>\n\n'
    if digit: p+='Jibu: ' if lang=='sw' else 'Answer: '
    return p
def all_runs():
    for name,deck,raw,yes,model in [
        ('route',R/'scope_route_deck.json',R/'scope_route_raw.jsonl',False,'Qwen3-4B'),
        ('spectator',R/'scope_spectator_deck.json',R/'scope_spectator_raw.jsonl',False,'Qwen3-4B'),
        ('six_arm_english',R/'confirmatory_english_pilot/pilot_deck.json',R/'confirmatory_english_pilot/pilot_responses.jsonl',False,'Qwen3-4B'),
        ('six_english_development',R/'six_english_deck.json',R/'six_english_raw.jsonl',False,'Qwen3-4B'),
        ('digit_followup',C/'kisw_fresh_digit_deck.json',C/'kisw_fresh_digit_raw.jsonl',True,'Qwen3-4B')]:
        yield name,model,'archived',list(join(read(deck),jsonl(raw),yes)),yes
    deck=read(C/'kisw_fresh_digit_deck.json')
    for lang,df,rf in [('en','aya_deck.json','matched_qwen3_english_reference.jsonl'),('sw','kiswahili_dev_deck.json','kiswahili_native.jsonl')]:
        dd=[dict(x,language=lang) for x in read(C/df)]
        yield 'matched_native_'+lang,'Qwen3-4B','archived',list(join(dd,jsonl(C/rf),False)),False
    for name in MODELS:
        if name in ('MORENA-1.5B','KW5-230M'):
            p=CLOUD/('MORENA_raw.jsonl' if name.startswith('MORENA') else 'KW5_raw_combined.jsonl')
            if p.exists():
                assert digest(CLOUD/'data/kisw_fresh_digit_deck.json')==digest(C/'kisw_fresh_digit_deck.json')
                rs=jsonl(p)
                for mode in ['greedy']+SEEDS:
                    yield 'model_panel',name,str(mode),list(join(deck,[r for r in rs if str(r['mode'])==str(mode)],True)),True
            continue
        for phase in ('primary','samples'):
            p=P/f'{name}.{phase}.jsonl'
            if not p.exists():continue
            rs=jsonl(p)
            for mode in (['greedy'] if phase=='primary' else SEEDS):
                z=[r for r in rs if str(r['mode'])==str(mode)]
                yield 'model_panel',name,str(mode),list(join(deck,z,True)),True
def run_all():
    results={'validated_archive_files':verify(),'experiments':{},'panel':{},'missing_raw_panel_models':[]}
    for assay,model,mode,rows,digit in all_runs():
        if assay=='route': results['experiments'][assay]=baseline(rows)
        elif assay=='spectator': results['experiments'][assay]=wording(rows)
        elif assay=='digit_followup': results['experiments'][assay]=panel(rows)
        elif assay in ('six_arm_english','matched_native_en','matched_native_sw'): results['experiments'][assay]=six_arm(rows)
        elif assay=='model_panel':
            if model.startswith(('Qwen3','Qwen2')):
                for r in rows:
                    d=r['deck']; prompt=render_qwen(d['prompt'],model,True,d['language'])
                    assert hashlib.sha256(prompt.encode()).hexdigest()==r['record']['render_sha'],d['id']
            results['panel'].setdefault(model,{})[mode]=panel(rows)
        else: results['experiments'][assay]=agg(rows)
    for m in MODELS:
        if m not in results['panel']: results['missing_raw_panel_models'].append(m)
        else:
            seed=results['panel'][m]; seed['seed_sensitivity']={}
            for lang in ('en','sw'):
                vals=[seed[str(s)][lang]['paired']['ledger']['delta_pp'] for s in SEEDS]
                seed['seed_sensitivity'][lang]={'mean_pp':statistics.mean(vals),'sample_sd_pp':statistics.stdev(vals),'qualified':sum(seed[str(s)][lang]['qualified'] for s in SEEDS)}
    b=results['experiments']['route']
    assert b['stock']['inactive']['correct']==32 and b['unrelated_unknown']==74 and b['stock']['pairs']==16 and b['stock']['quartets']==3
    assert b['routed']['active']['correct']==58 and b['complete_families']==0
    q=results['panel']['Qwen3-4B']['greedy']
    assert [q['en']['cells'][k]['ledger'] for k in ('0:0','0:1')]==[6,1]
    assert [q['sw']['cells'][k]['ledger'] for k in ('0:0','0:1')]==[17,0]
    return results
def transcript(path,matched=False):
    n=0
    path.parent.mkdir(parents=True,exist_ok=True)
    with gzip.open(path,'wt',encoding='utf8',newline='\n') as f:
        for assay,model,mode,rows,digit in all_runs():
            if assay.startswith('matched_native_') != matched:continue
            for x in rows:
                d=x['deck']; z=x['record']; row={'assay':assay,'checkpoint':model,'mode':mode,'row_id':d['id'],'language':d.get('language','en'),'prompt_body':d['prompt'],'gold':d.get('gold',d.get('key')),'raw_completion':z['raw'],'stop':z['stop'],'parsed_answer':x['parsed_answer'],'correct':x['correct'],'deck_metadata':{k:v for k,v in d.items() if k!='prompt'},'run_metadata':{k:v for k,v in z.items() if k!='raw'}}
                if digit:row['user_message_with_examples']=EX[d['language']]+d['prompt']; row['assistant_prefill']='Jibu: ' if d['language']=='sw' else 'Answer: '
                if model.startswith(('Qwen3','Qwen2')) and assay in ('route','spectator','model_panel','digit_followup'):
                    row['rendered_prompt']=render_qwen(d['prompt'],model,digit,d.get('language','en'))
                f.write(json.dumps(row,ensure_ascii=False)+'\n'); n+=1
    return n
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output',type=Path,default=ROOT/'results/reproduced_scores.json')
    ap.add_argument('--transcripts',type=Path,help='Optional complete joined JSONL.gz (includes repeated sampling rows).')
    ap.add_argument('--matched-transcripts',type=Path,help='Separate 904-row native matched bilingual development replay archive.')
    args=ap.parse_args(); scores=run_all(); args.output.parent.mkdir(parents=True,exist_ok=True); args.output.write_text(json.dumps(scores,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print('Verified',scores['validated_archive_files'],'archive files; rescored',len(scores['panel']),'raw-output checkpoints.')
    print('Missing raw-output panel checkpoints:',scores['missing_raw_panel_models'])
    if args.transcripts: print('Exported',transcript(args.transcripts),'generation records.')
    if args.matched_transcripts: print('Exported',transcript(args.matched_transcripts,matched=True),'matched native development records.')

