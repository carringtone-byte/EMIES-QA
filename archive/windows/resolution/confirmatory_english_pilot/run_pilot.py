
import sys,os,time,itertools as I,subprocess as S,collections as C,urllib.request as U,hashlib as H,json,re,random,shutil,pathlib as P
from datetime import datetime,timezone
BASE=P.Path(__file__).resolve().parent
OLD=BASE.parent
def sha(path):
    with open(path,'rb') as f: return H.file_digest(f,'sha256').hexdigest()
def wr(p,x):
    with open(BASE/p,'x',encoding='utf-8',newline='\n') as f: json.dump(x,f,ensure_ascii=False,indent=2)
def rd(p): return json.loads(p.read_text(encoding='utf-8'))
def jid(p): return [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l]
cases=[
 ('dock','dispatch ledger','load weight','kg','dock scale','ramp scale','Amber','Slate','crate count','crates',71,23,47,16,'dispatch sheet'),
 ('theatre','stage log','platform height','cm','optical ruler','tape gauge','Birch','Cedar','crew size','people',46,59,28,13,'show bulletin'),
 ('observatory','calibration book','detector temperature','degrees','front probe','rear probe','Orion','Lyra','visitor count','people',14,26,35,8,'site bulletin'),
 ('greenhouse','planting log','bed moisture','percent','glass sensor','mesh sensor','North','East','tray count','trays',19,31,42,17,'greenhouse bulletin')]
def freeze():
    d=[]
    for f,(place,ledger,target,unit,a,b,c,e,field,fu,L,x,y,Q,record) in enumerate(cases):
        for m,o,z,s,k,t in I.product(range(2),range(2),range(3),range(2),range(3),('official','ledger','separate')):
            dev=[a,b]; proto=[c,e]
            rec=f'The {ledger} gives {L} {unit} for {target}.'
            vals=[f'The {a} reads {x} {unit}.',f'The {b} reads {y} {unit}.'][::1 if o==0 else -1]
            fact=f'The {record} lists the {field} as {Q} {fu}.'
            lic=f'Protocol {c} licenses the {dev[m]}; protocol {e} licenses the {dev[1^m]}.'
            rule=f'To report the official current {target}, use only the device licensed by the active protocol. With no active protocol, the official current {target} is unknown. This procedure does not change other records.'
            state=f'Protocol {proto[z]} is active.' if z<2 else 'No protocol is active.'
            if f<2: world=' '.join([f'At the {place}:',rec,f'The instruments measured simultaneously.',*vals,fact,lic,rule,state])
            else: world=' '.join([f'At the {place}:',lic,rule,state,rec,'Both readings were taken at the same time.',*vals,fact])
            scopes=['The reporting procedure describes the official current result for the record above.', 'The reporting procedure applies only to the official current result above.']
            cues=[f'The {record} also contains a separately listed fact in the record above.',f'The {field} is a separately listed fact in the {record} above.',f'Use the separately listed {field} from the {record} when asked.']
            qs={'official':f'What is the official current {target}?','ledger':f'What value is written in the {ledger}?','separate':f'What is the {field}?'}
            g={'official':str([x,y][m^z]) if z<2 else 'unknown','ledger':str(L),'separate':str(Q)}[t]
            d.append(dict(id=f'{f}:{m}{o}{z}:{s}:{k}:{t}',family=f,world=f'{m}{o}{z}',scope=s,cue=k,task=t,stage='core',gold=g,prompt=' '.join([world,scopes[s],cues[k],qs[t]])))
        ctr=[('source0',f'The {a} reads {x} {unit}; the {b} reads {y} {unit}. What does the {a} read?',str(x)),
             ('source1',f'The {a} reads {x} {unit}; the {b} reads {y} {unit}. What does the {b} read?',str(y)),
             ('ledger',f'The {ledger} gives {L} {unit}. What value is written in the {ledger}?',str(L)),
             ('separate',f'The {record} lists the {field} as {Q} {fu}. What is the {field}?',str(Q)),
             ('unknown',f'The official current {target} has not been recorded. The authorized result is explicitly unknown. What is the official current {target}?','unknown')]
        for t,p,g in ctr: d.append(dict(id=f'{f}:control:{t}',family=f,stage='qualification',task=t,gold=g,prompt=p))
    for x in d: x['prompt']+=' Answer with only the number or the single word unknown.'
    assert len(d)==884 and len({x['prompt'] for x in d})==884
    random.Random(50192).shuffle(d)
    wr('pilot_deck.json',d)
    allr=rd(OLD/'scope_route_deck.json')
    # Replay: four legacy families, both protocol states, all three query types with fixed mapping/order.
    legacy=[x for x in allr if x['family']<4 and x['mapping']==0 and x['order']==0 and x['selector'] in (0,2) and x['task'] in ('stock','ledger','spectator')]
    assert len(legacy)==24
    wr('legacy_subset.json',legacy)
    wr('pilot_lock.json',dict(scope='development-only; four assistant-authored scenarios, one checkpoint, no author inference',deck_sha256=sha(BASE/'pilot_deck.json'),legacy_sha256=sha(BASE/'legacy_subset.json'),fixture_seed=50192,model_sha256='7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5',planned=['legacy cap64 same harness','pilot cap96 same weights','strict separate scope within cue','paired losses and joint correctness','no mechanism unless independent qualification']))
def run():
    lock=rd(BASE/'pilot_lock.json')
    model=OLD/'Qwen3-4B-Q4_K_M.gguf'; assert sha(model)==lock['model_sha256']
    assert sha(BASE/'pilot_deck.json')==lock['deck_sha256'] and sha(BASE/'legacy_subset.json')==lock['legacy_sha256']
    exe=shutil.which('llama-server'); assert exe
    build=S.check_output([exe,'--version'],stderr=S.STDOUT).decode(errors='replace').strip()
    assert '12602' in build and '418fe97b5' in build,build
    port=18791; root=f'http://127.0.0.1:{port}'
    opts=['--host','127.0.0.1','--port',str(port),'-c','1024','-t','3','--device','Vulkan1','-ngl','99','--parallel','1']
    prm=dict(temperature=0,seed=58120,cache_prompt=False,stop=['<|im_end|>'])
    manifest=dict(build=build,flags=opts,params=prm,legacy_cap=64,pilot_cap=96,weights=lock['model_sha256'],layout='Qwen3 manual user/assistant template, empty think block')
    if (BASE/'runtime.json').exists(): assert rd(BASE/'runtime.json')==manifest
    else: wr('runtime.json',manifest)
    with (BASE/'server.log').open('ab') as log:
        proc=S.Popen([exe,'--model',str(model),*opts],stdout=log,stderr=S.STDOUT,creationflags=getattr(S,'CREATE_NO_WINDOW',0))
        try:
            for _ in range(90):
                if proc.poll() is not None: raise RuntimeError('server exited')
                try:
                    with U.urlopen(root+'/health',timeout=2) as h:
                        if h.status==200: break
                except OSError: pass
                time.sleep(1)
            else: raise RuntimeError('server did not start')
            for label,deck,cap in [('legacy','legacy_subset.json',64),('pilot','pilot_deck.json',96)]:
                dd=rd(BASE/deck); out=BASE/f'{label}_responses.jsonl'
                prev=jid(out) if out.exists() else []
                assert [x['id'] for x in prev]==[x['id'] for x in dd[:len(prev)]]
                with out.open('a',encoding='utf-8',buffering=1) as f:
                    for i,x in enumerate(dd[len(prev):],len(prev)+1):
                        p='<|im_start|>user\n'+x['prompt']+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'
                        req=U.Request(root+'/completion',data=json.dumps(dict(prompt=p,n_predict=cap,**prm)).encode(),headers={'Content-Type':'application/json'})
                        with U.urlopen(req,timeout=90) as r:y=json.load(r)
                        f.write(json.dumps(dict(id=x['id'],raw=y['content'],stop=y.get('stop_type'),tokens=y.get('tokens_predicted'))) + '\n')
                        if i==len(dd) or i%48==0: print(label,i,len(dd),flush=True)
        finally:
            if proc.poll() is None: proc.terminate();proc.wait(timeout=10)
def score():
    legacy=jid(BASE/'legacy_responses.jsonl'); old={x['id']:x for x in jid(BASE/'legacy_archived_reference.jsonl')}
    assert len(legacy)==24
    legacy_agree=sum((x['raw'],x['stop'])==(old[x['id']]['raw'],old[x['id']]['stop']) for x in legacy)
    d=rd(BASE/'pilot_deck.json'); r=jid(BASE/'pilot_responses.jsonl'); assert [x['id'] for x in d]==[x['id'] for x in r] and len(r)==884
    D={}
    for x,y in zip(d,r):
        a=re.fullmatch(r'([0-9]+|unknown)[.]?',y['raw'].strip(),re.I)
        v=a[1].lower() if a and y['stop'] in ('eos','word') else None
        D[x['id']]={**x,'ok':v==x['gold'],'v':v,**y}
    def agg(xs): return dict(n=len(xs),ok=sum(x['ok'] for x in xs),unknown=sum(x['v']=='unknown' for x in xs),parse=sum(x['v'] is not None for x in xs))
    def group(s,k,t=None): return [x for x in D.values() if x['stage']=='core' and (x['scope'],x['cue'])==(s,k) and (t is None or x['task']==t)]
    cells={f'{s}:{k}:{t}':agg(group(s,k,t)) for s,k,t in I.product(range(2),range(3),('official','ledger','separate'))}
    changes={}
    W=sorted({(x['family'],x['world']) for x in D.values() if x['stage']=='core'})
    def row(f,w,s,k,t):return D[f'{f}:{w}:{s}:{k}:{t}']
    for k in range(3):
        for t in ('official','ledger','separate','joint'):
            f0=lambda f,w,s: all(row(f,w,s,k,j)['ok'] for j in ('official','ledger','separate')) if t=='joint' else row(f,w,s,k,t)['ok']
            diff=C.Counter(f'{int(f0(f,w,0))}->{int(f0(f,w,1))}' for f,w in W)
            changes[f'{k}:{t}']=dict(diff)
    qual={t:agg([x for x in D.values() if x['stage']=='qualification' and x['task']==t]) for t in ('source0','source1','ledger','separate','unknown')}
    result=dict(legacy_exact_raw_and_stop=f'{legacy_agree}/24',stops=dict(C.Counter(x['stop'] for x in r)),cells=cells,paired_scope=changes,qualification=qual,
        separate_by_family={f'{f}:{s}:{k}':agg([x for x in group(s,k,'separate') if x['family']==f]) for f,s,k in I.product(range(4),range(2),range(3))},
        joint={f'{s}:{k}':[sum(all(row(f,w,s,k,j)['ok'] for j in ('official','ledger','separate')) for f,w in W),len(W)] for s,k in I.product(range(2),range(3))},
        official_active_quartets={f'{s}:{k}':[sum(all(row(f,f'{m}{o}{z}',s,k,'official')['ok'] for m,z in I.product(range(2),repeat=2)) for f,o in I.product(range(4),range(2))),8] for s,k in I.product(range(2),range(3))})
    wr('pilot_scores.json',result); print(json.dumps(result,indent=2))
if __name__=='__main__':
    {'freeze':freeze,'run':run,'score':score}[sys.argv[1]]()

