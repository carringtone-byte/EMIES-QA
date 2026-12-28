"""Resumable original-protocol LLama.cpp runner. Freeze gate is mandatory."""
import argparse, hashlib, json, pathlib, re, shutil, subprocess, sys, time, urllib.request, os
from generate import D, EX, PREFIX, SEEDS, sha
MODELS=('Qwen3-4B','Tiny-Aya-Global','AfriqueQwen3.5-4B-Instruct-v2')
def atomic(path,obj):
    tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8');os.replace(tmp,path)
def deck_check(english_only=False):
    if english_only:
        base=D/'english_only';manifest=json.loads((base/'freeze_manifest.json').read_text(encoding='utf8'))
        assert manifest['status']=='ENGLISH_ONLY_PROSPECTIVE_FREEZE'
        assert sha(D/'draft_deck.jsonl')==manifest['main_draft_sha256']
        p=base/'frozen_english_deck.jsonl'; n=manifest['rows']
    else:
        manifest=json.loads((D/'freeze_manifest.json').read_text(encoding='utf8'))
        assert manifest['status']=='HUMAN REVIEW CONFIRMED'
        assert manifest['approval']['confirmed_human_review'] is True
        p=D/'frozen_deck.jsonl'; n=manifest['n']
    assert sha(p)==manifest['sha256']
    rows=[json.loads(x) for x in p.read_text(encoding='utf8').splitlines()]
    assert len(rows)==n==len({r['id'] for r in rows})
    if english_only:assert {r['language'] for r in rows}=={'en'}, 'English-only tranche contains non-English row'
    return rows,manifest
def request(port,path,body=None,timeout=120):
    url='http'+f'://127.0.0.1:{port}'+path
    if body is not None: url=urllib.request.Request(url,data=json.dumps(body,ensure_ascii=False).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(url,timeout=timeout) as r:return json.load(r)
def wait(proc,port):
    for _ in range(180):
        if proc.poll() is not None:raise RuntimeError(f'server exited {proc.returncode}')
        try:
            if request(port,'/health',timeout=2).get('status')=='ok':return
        except OSError:pass
        time.sleep(1)
    raise RuntimeError('server readiness timeout')
def render(port,model,body,prefix):
    if model=='Qwen3-4B':p='<|im_start|>user\n'+body+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'
    else:
        p=request(port,'/apply-template',dict(messages=[{'role':'user','content':body}],add_generation_prompt=True,chat_template_kwargs={'enable_thinking':False},enable_thinking=False))['prompt']
        if model.startswith('Afrique') and p.endswith('<think>\n'):p+='\n</think>\n\n'
    assert body in p and p.endswith(('\n',' ','>')),repr(p[-120:])
    return p+prefix
def file_sha(p):
    with open(p,'rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def run(a):
    deck,manifest=deck_check(a.english_only)
    if a.english_only:assert a.language=='en', 'English-only tranche requires --language en'
    selected=[r for r in deck if (a.language=='all' or r['language']==a.language) and (a.split=='all' or r['split']==a.split)]
    # deterministic scope/report ordering; all rows retained including failed qualifications.
    selected.sort(key=lambda r:(r['kind']!='control',r['language'],r['family'],r.get('world',''),r.get('task',''),r.get('s',-1),r.get('c',-1)))
    modes={'greedy':['greedy'],'seeds':SEEDS,'both':['greedy']+SEEDS}[a.phase]
    jobs=[(r,m) for r in selected for m in modes]
    outdir=pathlib.Path(a.output or (D/'english_only'/'runs' if a.english_only else D/'runs')).resolve();outdir.mkdir(parents=True,exist_ok=True)
    tag=a.model.replace('.','_'); stem=f'{tag}.{a.language}.{a.split}.{a.phase}'
    target=outdir/f'{stem}.jsonl'
    w=pathlib.Path(a.weights).resolve(); assert w.is_file(),w
    exe=a.server or shutil.which('llama-server'); assert exe
    flags=['--host','127.0.0.1','--port',str(a.port),'-c',str(a.context),'-t',str(a.threads),'--device',a.device,'-ngl',str(a.ngl),'--parallel','1','--jinja']
    runtime=dict(model=a.model,weights=w.name,weights_sha256=file_sha(w),server=pathlib.Path(exe).name,server_sha256=file_sha(exe),version=subprocess.check_output([exe,'--version'],stderr=subprocess.STDOUT).decode(errors='replace').strip(),flags=flags,deck_sha256=manifest['sha256'],strict='one/two ASCII digits and eos/word stop',modes=modes,seed_sampling=dict(temperature=.35,top_p=1,top_k=0,min_p=0),n_predict=16,grammar='root ::= [0-9] [0-9]?',demos=EX,format_prefix=PREFIX)
    lp=outdir/f'{stem}.runtime.json'
    if lp.exists():assert runtime==json.loads(lp.read_text(encoding='utf8')),'Frozen runtime mismatch'
    else:atomic(lp,runtime)
    prev=[]
    if target.exists():
        with target.open(encoding='utf8') as h:prev=[(r['id'],str(r['mode'])) for r in map(json.loads,h)]
    assert prev==[(r['id'],str(m)) for r,m in jobs[:len(prev)]],'Resume rows mismatch; do not mix configurations'
    if len(prev)==len(jobs):
        print('Complete:',stem,len(jobs));return
    # Refuse to start on an already occupied server; no other agent server is touched.
    try:
        request(a.port,'/health',timeout=1)
    except OSError:pass
    else:raise RuntimeError(f'Port already serving: {a.port}')
    print('START',stem,'resumed',len(prev),'/',len(jobs),flush=True)
    start=time.monotonic()
    with (outdir/f'{stem}.server.log').open('ab') as log,target.open('a',encoding='utf8',buffering=1) as out:
        proc=subprocess.Popen([exe,'--model',str(w),*flags],stdout=log,stderr=log,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        try:
            wait(proc,a.port);last=None
            for i,(row,mode) in enumerate(jobs[len(prev):],len(prev)+1):
                if last!=row['id']:
                    p=render(a.port,a.model,EX[row['language']]+row['prompt'],PREFIX[row['language']])
                    raw_tokens=request(a.port,'/tokenize',dict(content=p,add_special=True,parse_special=True))['tokens']
                    prompt_len=len(raw_tokens);render_hash=hashlib.sha256(p.encode()).hexdigest()
                    last=row['id']
                base=dict(prompt=p,temperature=0 if mode=='greedy' else .35,seed=58120 if mode=='greedy' else mode,cache_prompt=mode!='greedy',n_predict=16,grammar=runtime['grammar'],stop=['<|im_end|>'])
                if mode!='greedy':base.update(top_p=1,top_k=0,min_p=0)
                for step in range(3):
                    try:resp=request(a.port,'/completion',base);break
                    except OSError:
                        if step==2:raise
                        time.sleep(1)
                raw=resp['content']; stop=resp['stop_type']
                okform=bool(re.fullmatch(r'[0-9]{1,2}',raw.strip())) and stop in ('eos','word')
                out.write(json.dumps(dict(id=row['id'],model=a.model,mode=mode,raw=raw,stop=stop,parsed=okform,ok=int(okform and raw.strip()==row['key']),prompt_tokens=prompt_len,prompt_tokens_server=resp.get('tokens_evaluated'),render_sha=render_hash,rendered_prompt=p if a.save_rendered else None),ensure_ascii=False,separators=(',',':'))+'\n')
                if i%100==0 or i==len(jobs):
                    rate=(i-len(prev))/max(time.monotonic()-start,1e-6)
                    print(a.model,i,len(jobs),'rows/s',round(rate,3),'ETA hours',round((len(jobs)-i)/max(rate,1e-6)/3600,2),flush=True)
        finally:
            if proc.poll() is None:proc.terminate();proc.wait(timeout=30)
    print('DONE',stem,len(jobs),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--model',choices=MODELS,required=True);p.add_argument('--weights',required=True)
    p.add_argument('--server');p.add_argument('--output');p.add_argument('--english-only',action='store_true',help='Use separate exact EN-only prospective freeze; no SW inference allowed')
    p.add_argument('--phase',choices=['greedy','seeds','both'],default='both')
    p.add_argument('--language',choices=['all','en','sw'],default='all')
    p.add_argument('--split',choices=['all','development','heldout'],default='all')
    p.add_argument('--port',type=int,default=18823);p.add_argument('--device',default='Vulkan1')
    p.add_argument('--ngl',type=int,default=99);p.add_argument('--threads',type=int,default=4);p.add_argument('--context',type=int,default=1536);p.add_argument('--save-rendered',action='store_true')
    run(p.parse_args())


