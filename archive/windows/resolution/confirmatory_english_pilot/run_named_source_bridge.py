
import run_pilot as P
import itertools as I,json,pathlib,subprocess as S,sys,time,urllib.request as U,collections as C,shutil,re
base=P.BASE
full=P.rd(base/'pilot_deck.json')
vals=[]
for h in sorted((x for x in full if x['stage']=='qualification' and x['task'].startswith('source')),key=lambda x:x['id']):
    body,q=h['prompt'].split('. ',1)
    q=q.split(' Answer')[0]
    source=q.removeprefix('What does ').removesuffix(' read?')
    for past,fmt in I.product(range(2),repeat=2):
        b=body+'.'
        if past: b=b.replace(' reads ',' recorded ')
        ask=f'What number did {source} record?' if past else q
        suffix=' Answer with only the number.' if fmt else ' Answer with only the number or the single word unknown.'
        vals.append(dict(id=h['id']+f':{past}:{fmt}',past=past,number_only=fmt,gold=h['gold'],prompt=b+' '+ask+suffix))
P.wr('named_source_bridge_deck.json',vals)
P.wr('named_source_bridge_plan.json',dict(rows=32,status='Post-result diagnostic, locked before its own inference; cannot repair prior gate.',hash=P.sha(base/'named_source_bridge_deck.json'),design='2x2: recorded value wording vs present reading, crossed with number-only vs explicit unknown option; wording arm alters both statement verb and question.'))
port=18792;root=f'http://127.0.0.1:{port}'
exe=shutil.which('llama-server'); mod=P.OLD/'Qwen3-4B-Q4_K_M.gguf'
assert P.sha(mod)==P.rd(base/'pilot_lock.json')['model_sha256']
with (base/'bridge_server.log').open('wb') as log:
 proc=S.Popen([exe,'--model',str(mod),'--host','127.0.0.1','--port',str(port),'-c','1024','-t','3','--device','Vulkan1','-ngl','99','--parallel','1'],stdout=log,stderr=log,creationflags=getattr(S,'CREATE_NO_WINDOW',0))
 try:
    for _ in range(90):
        if proc.poll() is not None:raise RuntimeError('server exited')
        try:
            with U.urlopen(root+'/health',timeout=2) as r:
                if r.status==200:break
        except OSError:time.sleep(1)
    else:raise RuntimeError('server unavailable')
    with (base/'named_source_bridge_responses.jsonl').open('x',encoding='utf-8',buffering=1) as f:
        for r in vals:
            p='<|im_start|>user\n'+r['prompt']+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'
            body=dict(prompt=p,n_predict=96,temperature=0,seed=58120,cache_prompt=False,stop=['<|im_end|>'])
            with U.urlopen(U.Request(root+'/completion',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'}),timeout=90) as fin:
                y=json.load(fin)
            f.write(json.dumps(dict(id=r['id'],raw=y['content'],stop=y.get('stop_type'),tokens=y.get('tokens_predicted')))+'\n')
 finally:
    if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
seen=P.jid(base/'named_source_bridge_responses.jsonl')
assert [x['id'] for x in vals]==[y['id'] for y in seen]
res={}
for past,fmt in I.product(range(2),repeat=2):
 d=[(x,y) for x,y in zip(vals,seen) if (x['past'],x['number_only'])==(past,fmt)]
 parse=[re.fullmatch(r'([0-9]+|unknown)[.]?',y['raw'].strip(),re.I) if y['stop'] in ('eos','word') else None for _,y in d]
 res[f'{past}:{fmt}']=dict(n=len(d),exact=sum(bool(p and p[1].lower()==x['gold']) for (x,y),p in zip(d,parse)),unknown=sum(bool(p and p[1].lower()=='unknown') for p in parse),parseable=sum(bool(p) for p in parse),stop=dict(C.Counter(y['stop'] for _,y in d)))
P.wr('named_source_bridge_scores.json',res)
print(json.dumps(res))

