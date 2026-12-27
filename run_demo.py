from pathlib import Path
import argparse, hashlib, json, os, shutil, socket, subprocess, time, urllib.request
import reproduce as R
ROOT=Path(__file__).resolve().parent
GGUF_SHA='74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db'
NATIVE_SHA='fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe'
REV='7ae557604adf67be50417f59c2c2f167def9a775'
REPO='Qwen/Qwen2.5-0.5B-Instruct'
GGUF_URL='https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/6dd44a1/qwen2.5-0.5b-instruct-q4_k_m.gguf'
MODEL_NAME='Qwen2.5-0.5B-Instruct-Q4_K_M.gguf'
def digest(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check_weights(p,sha):
    if not Path(p).is_file():raise FileNotFoundError(p)
    if digest(p)!=sha:raise ValueError('Weight digest mismatch; do not compare to the paper')
def freshdir(path):
    path=Path(path).resolve(); path.mkdir(parents=True,exist_ok=True)
    if any(path.iterdir()):raise ValueError(f'Fresh run requires an empty output directory: {path}')
    return path
def select(deck,full=False):
    rows=[d for d in deck if full or 's' not in d or (d.get('s')==0 and d.get('c') in (0,1) and d['task']=='ledger')]
    assert len(rows)==(904 if full else 136)
    return rows
def summarize(deck,raw):
    joined=list(R.join(deck,raw,True)); result={}
    for l in ('en','sw'):
        rr=[x for x in joined if x['deck']['language']==l]
        controls={t:sum(x['correct'] for x in rr if 's' not in x['deck'] and x['deck']['task']==t) for t in ('source0','source1','ledger','separate','unknown')}
        arms=[{x['deck']['id'].split(':')[1]+':'+x['deck']['id'].split(':')[2]:x['correct'] for x in rr if x['deck'].get('s')==0 and x['deck'].get('c')==c and x['deck']['task']=='ledger'} for c in (0,1)]
        assert len(arms[0])==24 and set(arms[0])==set(arms[1]); d=[arms[1][key]-v for key,v in arms[0].items()]
        result[l]={'controls':controls,'qualified':sum(controls.values())>=18 and min(controls.values())>=3,'neutral':sum(arms[0].values()),'mention':sum(arms[1].values()),'gains':sum(x>0 for x in d),'losses':sum(x<0 for x in d)}
    return result
def write(path,obj):path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def download(url,p):
    p.parent.mkdir(parents=True,exist_ok=True)
    if p.exists():return
    tmp=p.with_suffix(p.suffix+'.partial')
    with urllib.request.urlopen(url,timeout=120) as src,tmp.open('wb') as dest:shutil.copyfileobj(src,dest)
    tmp.replace(p)
def behavior(args,deck,archive):
    rows=select(deck,args.full_panel); reference=[archive[r['id']] for r in rows]
    weights=Path(args.weights or ROOT/'models'/MODEL_NAME).resolve()
    if args.download:download(GGUF_URL,weights)
    check_weights(weights,GGUF_SHA)
    server=(shutil.which(args.server) or args.server) if args.server else shutil.which('llama-server')
    if not server:raise ValueError('Provide --server or put the pinned llama-server on PATH')
    server=str(Path(server).resolve())
    version=subprocess.check_output([server,'--version'],stderr=subprocess.STDOUT).decode(errors='replace')
    if not ('12602' in version and '418fe97' in version):raise ValueError(f'Expected llama.cpp b12602/418fe97b5, got {version.strip()}')
    out=freshdir(args.output); write(out/'plan.json',{'rows':len(rows),'model_sha256':GGUF_SHA,'version':version,'backend':args.backend,'reference':summarize(rows,reference)})
    if args.dry_run: print((out/'plan.json').read_text(encoding='utf8'));return
    with socket.socket() as s:s.bind(('127.0.0.1',0)); port=s.getsockname()[1]
    url=f'http://127.0.0.1:{port}'
    flags=['--model',str(weights),'--host','127.0.0.1','--port',str(port),'-c','1536','-t',str(args.threads),'-ngl','0' if args.backend=='cpu' else '99','--parallel','1','--jinja']
    if args.backend=='vulkan': flags.extend(['--device',args.vulkan_device])
    def request(path,body=None,timeout=90):
        q=url+path if body is None else urllib.request.Request(url+path,data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
        with urllib.request.urlopen(q,timeout=timeout) as f:return json.load(f)
    fresh=[]; t0=time.monotonic()
    with (out/'server.log').open('w',encoding='utf8') as log,(out/'fresh_outputs.jsonl').open('w',encoding='utf8',buffering=1) as f:
        proc=subprocess.Popen([server,*flags],stdout=log,stderr=log,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        try:
            for _ in range(120):
                if proc.poll() is not None:raise RuntimeError('llama-server stopped; inspect server.log')
                try:
                    if request('/health',timeout=2).get('status')=='ok':break
                except OSError:time.sleep(1)
            else:raise RuntimeError('server readiness timeout')
            for j,d in enumerate(rows,1):
                prompt=R.render_qwen(d['prompt'],'Qwen2.5-0.5B',True,d['language'])
                r=request('/completion',dict(prompt=prompt,temperature=0,seed=58120,cache_prompt=False,n_predict=16,grammar='root ::= [0-9] [0-9]?',stop=['<|im_end|>']))
                z=dict(id=d['id'],raw=r['content'],stop=r['stop_type'],mode='greedy',render_sha=hashlib.sha256(prompt.encode()).hexdigest())
                fresh.append(z);f.write(json.dumps(z,ensure_ascii=False)+'\n')
                if j%20==0 or j==len(rows): print(f'{j}/{len(rows)}',flush=True)
        finally:
            proc.terminate()
            try:proc.wait(10)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
    result={'archived':summarize(rows,reference),'fresh':summarize(rows,fresh),'exact_raw_and_stop_matches':sum(x['raw']==y['raw'] and x['stop']==y['stop'] for x,y in zip(fresh,reference)),'render_hash_matches':sum(x['render_sha']==y['render_sha'] for x,y in zip(fresh,reference)),'n':len(fresh),'elapsed_seconds':time.monotonic()-t0,'model_sha256':GGUF_SHA,'runner_version':version,'backend':args.backend}
    if args.full_panel:result['fresh_full_panel']=R.panel(list(R.join(rows,fresh,True)))
    write(out/'summary.json',result);print(json.dumps(result,indent=2))
def native(args,deck):
    import torch
    from transformers import AutoTokenizer,AutoModelForCausalLM
    from mechanistic_demo import demonstrate
    modeldir=Path(args.native_model).resolve() if args.native_model else None
    if args.download and modeldir is None:
        from huggingface_hub import snapshot_download
        modeldir=Path(snapshot_download(REPO,revision=REV,allow_patterns=['*.json','*.safetensors','*.txt','*.model','*.jinja']))
    if modeldir is None:raise ValueError('Pass --native-model or --download')
    check_weights(modeldir/'model.safetensors',NATIVE_SHA)
    device='cuda' if args.device=='auto' and torch.cuda.is_available() else ('cpu' if args.device=='auto' else args.device)
    if device=='cuda' and not torch.cuda.is_available():raise RuntimeError('CUDA unavailable')
    quick=args.quick or (device=='cpu' and not args.full_native)
    out=freshdir(args.output); settings=dict(nodes=1 if quick else 8,shortlist=1 if quick else 8,k=1 if quick else 3,wider_local_shortlist=2 if quick else 10)
    write(out/'plan.json',{'device':device,'settings':settings,'native_sha256':NATIVE_SHA,'revision':REV,'torch':torch.__version__})
    if args.dry_run: print((out/'plan.json').read_text(encoding='utf8'));return
    torch.set_num_threads(args.threads);torch.manual_seed(713)
    if device=='cuda':torch.backends.cuda.matmul.allow_tf32=False
    tok=AutoTokenizer.from_pretrained(modeldir,local_files_only=True,trust_remote_code=False)
    model=AutoModelForCausalLM.from_pretrained(modeldir,local_files_only=True,dtype=torch.float32,attn_implementation='eager',trust_remote_code=False).to(device).eval()
    t0=time.monotonic();result=demonstrate(model,tok,deck,R.EX,**settings)
    result['validation_scope']={'reduced_smoke':quick,**settings,'native_revision':REV,'native_sha256':NATIVE_SHA,'torch':torch.__version__,'elapsed_s':time.monotonic()-t0}
    write(out/'mechanistic_example.json',result);print({k:v for k,v in result.items() if k not in ('directions','token_text')})
def main():
    ap=argparse.ArgumentParser(description='Reproduce archived results or run the self-contained Qwen0.5B demonstration. No weights fetched unless --download.')
    ap.add_argument('mode',choices=['archived','behavior','native']);ap.add_argument('--output',type=Path,default=ROOT/'runs'/'demo');ap.add_argument('--weights');ap.add_argument('--server');ap.add_argument('--download',action='store_true');ap.add_argument('--native-model');ap.add_argument('--device',choices=['auto','cpu','cuda'],default='auto');ap.add_argument('--backend',choices=['cpu','vulkan'],default='cpu');ap.add_argument('--vulkan-device',default='Vulkan1');ap.add_argument('--threads',type=int,default=4);ap.add_argument('--full-panel',action='store_true');ap.add_argument('--quick',action='store_true');ap.add_argument('--full-native',action='store_true');ap.add_argument('--dry-run',action='store_true');args=ap.parse_args()
    if args.threads<=0:ap.error('--threads must be positive')
    if args.quick and args.full_native:ap.error('Choose either --quick or --full-native')
    deck=R.read(R.C/'kisw_fresh_digit_deck.json'); archive={r['id']:r for r in R.jsonl(R.P/'Qwen2_5-0_5B.primary.jsonl')}
    if args.mode=='archived':
        rows=select(deck,args.full_panel);print(json.dumps(summarize(rows,[archive[r['id']] for r in rows]),indent=2));return
    if args.mode=='behavior':behavior(args,deck,archive)
    else:native(args,deck)
if __name__=='__main__':main()