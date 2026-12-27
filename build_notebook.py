"""Build a self-contained Colab notebook from frozen archival data and code."""
from pathlib import Path
import json, gzip, base64, hashlib, csv
import reproduce as R
ROOT=Path(__file__).resolve().parent
def pack(x):return base64.b64encode(gzip.compress(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode('utf8'),mtime=0)).decode()
deck=R.read(R.C/'kisw_fresh_digit_deck.json')
raw=R.jsonl(R.P/'Qwen2_5-0_5B.primary.jsonl')
scores=json.loads((ROOT/'results/reproduced_scores.json').read_text(encoding='utf8'))
cloud=R.read(R.P/'cloud_panel_normalized.json')
native_grid=json.loads((ROOT/'results/native_patching_rescore.json').read_text(encoding='utf-8-sig'))
extra_patch=json.loads((ROOT/'results/additional_patching_rescore.json').read_text(encoding='utf-8-sig'))
combined=R.read(R.P/'combined_model_panel.json')
with (ROOT/'results/readout_individual_seeds.csv').open(encoding='utf8',newline='') as f: individual_heads=list(csv.DictReader(f))
cells=[]
def md(s):cells.append({'cell_type':'markdown','metadata':{},'source':s.splitlines(True)})
def code(s,tag=None):cells.append({'cell_type':'code','metadata':{'tags':[tag]} if tag else {},'execution_count':None,'outputs':[],'source':s.splitlines(True)})
md("""# Field Name Interference in English and Kiswahili Question Answering
## Standalone reproducibility notebook — Qwen2.5-0.5B

**No data upload, account token, repository clone, or manually installed packages needed.** Open in Google Colab and use Run all. The frozen 904-row deck, archived Qwen2.5-0.5B outputs, summary data, and scoring/intervention code are embedded. Archival analysis requires no model or GPU. Live generation automatically downloads the publisher's ~491 MB Q4_K_M GGUF and pinned llama.cpp Ubuntu CPU runtime. The mechanistic section automatically downloads the matching 0.5B model family in its pinned native Hugging Face format (~1 GB weights, FP32 evaluation); a Colab GPU is recommended for patching. It is deliberately a distinct native-vs-GGUF stratum. No patient data or real clinical claims are involved.

Set `RUN_BEHAVIOR=True` and `RUN_MECHANISTIC=True` below (default). The live behavioral demo uses 136 prespecified rows: all 40 direct controls and both neutral-scope ledger arms in both languages (96 rows). Set FULL_PANEL=True to run all 904; this takes longer. The native demonstration uses one prespecified held-out English pair and both directions; it does not estimate the paper's family-macro means. Choose `NATIVE_BUDGET="auto"` for the reduced one-node smoke on CPU or the full eight-node, three-position scan on GPU. Set `"full"` explicitly to run the complete scan even on CPU (slow).

Why this model: small enough for a CPU Colab, qualified English direct controls (19/20), failed draft Kiswahili (10/20), and informative native English patch-score fidelity (0.04418 signed v 0.15788 local, 0.09916 norm across four held-out pairs). The ledger starts near floor (2/24), so the example is not selected as a large behavioral effect. Native attribution and behavioral qualification are distinct. Two Haki marketing staff members completed internal human validation of the Kiswahili prompts after the frozen experiments, as reported by the author. No external independent adjudication or reviewer-level scores are claimed; the original deck and results are unchanged.

Sources: [official GGUF](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/blob/main/qwen2.5-0.5b-instruct-q4_k_m.gguf), [llama.cpp b12602](https://github.com/ggml-org/llama.cpp/releases/tag/b12602), [native checkpoint](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/tree/7ae557604adf67be50417f59c2c2f167def9a775).
""")
code("""RUN_BEHAVIOR = True
FULL_PANEL = False
RUN_MECHANISTIC = True
NATIVE_BUDGET = "auto"  # auto, quick, full
QUADRATURE_NODES = 8
# Only for checking structure without fetching any model, set both RUN flags False.
import base64, gzip, hashlib, json, re, itertools, statistics, collections
from pathlib import Path
def unpack(s): return json.loads(gzip.decompress(base64.b64decode(s)))
""")
code("DECK=unpack("+repr(pack(deck))+")\nARCHIVED_QWEN05=unpack("+repr(pack(raw))+")\nARCHIVED_SCORES=unpack("+repr(pack(scores))+")\nNATIVE_GRID=unpack("+repr(pack(native_grid))+")\nEXTRA_PATCH=unpack("+repr(pack(extra_patch))+")\nCOMBINED_PANEL=unpack("+repr(pack(combined))+")\nINDIVIDUAL_HEADS=unpack("+repr(pack(individual_heads))+")\nEX="+repr(R.EX)+"\nassert len(DECK)==len(ARCHIVED_QWEN05)==904\nassert len({x['id'] for x in DECK})==904\nassert len(ARCHIVED_SCORES['panel'])==10 and not ARCHIVED_SCORES['missing_raw_panel_models']\nprint('Embedded 904 frozen prompt bodies and 904 verbatim Qwen2.5-0.5B completions; all ten model summaries independently rescored.')\n","embedded_data")
# Only functions needed for offline full archived scoring; no external filesystem.
import inspect
code("NORMAL={'eos','word'}\n"+"\n".join(inspect.getsource(f) for f in [R.parsed,R.join,R.panel,R.render_qwen])+"\narchived=panel(list(join(DECK,ARCHIVED_QWEN05,True)))\nassert sum(archived['en']['controls'].values())==19\nassert sum(archived['sw']['controls'].values())==10\nprint(json.dumps(archived,indent=2))\n")
md("""## 1. Primary archived results (not new model inference)
These are the fixed-deck results. The original unconstrained Qwen3-4B run found inappropriate abstention on 74/96 separate facts and appropriate abstention on 32/32 unknown official questions. The clarification intervention recovered separate facts, not a general selective repair. The later constrained interface uses numeric zero in place of unknown. It must not be conflated with free-response results. Negative and unqualified checkpoints are retained.""")
code("""import pandas as pd
b=ARCHIVED_SCORES['experiments']['route']
display(pd.DataFrame([{'query':t,'active exact':b[t]['active']['correct'],'active n':b[t]['active']['n'],'inactive exact':b[t]['inactive']['correct'],'inactive n':b[t]['inactive']['n'],'active pairs /32':b[t]['pairs'],'mapping quartets /16':b[t]['quartets']} for t in ('stock','routed','ledger','spectator')]))
print('Inappropriate unrelated-fact unknowns:',b['unrelated_unknown'],'/96')
w=ARCHIVED_SCORES['experiments']['spectator']
display(pd.DataFrame([{'variant':k,'unrelated correct /16':sum(w[k+':spectator:'+a]['correct'] for a in ('active','inactive')),'official correct /16':sum(w[k+':stock:'+a]['correct'] for a in ('active','inactive'))} for k in ('0:0','1:0','0:1','1:1')]))
print('Earlier unconstrained six-arm English and matched native bilingual development (not numeric interface):')
display(pd.DataFrame([dict(assay=assay,scope_cue_query=k,correct=v['correct'],n=v['n'],parseable=v['parseable']) for assay in ('six_arm_english','matched_native_en','matched_native_sw') for k,v in ARCHIVED_SCORES['experiments'][assay]['arms'].items()]))
display(pd.DataFrame([dict(assay=assay,control=t,correct=v['correct'],n=v['n']) for assay in ('six_arm_english','matched_native_en','matched_native_sw') for t,v in ARCHIVED_SCORES['experiments'][assay]['controls'].items()]))
print('Native matched parseability:',ARCHIVED_SCORES['experiments']['matched_native_en']['whole']['parseable'],'/452 EN;',ARCHIVED_SCORES['experiments']['matched_native_sw']['whole']['parseable'],'/452 SW. Failed output/qualification does not establish a bilingual effect.')
valid=ARCHIVED_SCORES['panel']
table=[]
for m,r in valid.items():
    for l in ('en','sw'):
        q=r['greedy'][l]; s=r['seed_sensitivity'][l]
        table.append(dict(model=m,language=l,controls=sum(q['controls'].values()),qualified=q['qualified'],neutral=q['cells']['0:0']['ledger'],mention=q['cells']['0:1']['ledger'],seed_mean_pp=s['mean_pp'],seed_sd_pp=s['sample_sd_pp']))
display(pd.DataFrame(table))
print('Individual prespecified decoding seeds: 100 checkpoint-language-seed outcomes (counts out of 24).')
seed_rows=[]
for m,r in valid.items():
    for l in ('en','sw'):
        for seed in (17,29,43,71,101):
            q=r[str(seed)][l]; p=q['paired']['ledger']; seed_rows.append(dict(model=m,language=l,seed=seed,qualified=q['qualified'],controls=sum(q['controls'].values()),no_cue=q['cells']['0:0']['ledger'],mention=q['cells']['0:1']['ledger'],gains=p['gain'],losses=p['loss'],delta_pp=p['delta_pp']))
display(pd.DataFrame(seed_rows))
print('Individual external readout fits: true and label-permuted controls, exact train and held-out counts.')
display(pd.DataFrame(INDIVIDUAL_HEADS))
print('All ten checkpoint results above were independently rescored from the raw archived outputs before notebook construction; the Qwen0.5B raw rows are embedded for immediate rescore here.')
print('All six arms and all ten checkpoints: each query/joint correct out of 24.')
display(pd.DataFrame([dict(model=m,language=l,arm=arm,**cell) for m,r in COMBINED_PANEL.items() for l,q in r['det'].items() for arm,cell in q['cells'].items()]))
print('External role head 5-seed heldout accuracy mean and sample SD (%); role mapping is external.')
display(pd.DataFrame([dict(model=m,task=task,mean=100*vals[0],sd=100*vals[1]) for m,r in COMBINED_PANEL.items() for task,vals in r['heads'].items()]))
""")
md("""### Native patching coverage and held-out score fidelity
The paper's native grid tested 16 paired fixtures per checkpoint. Equal token length is mandatory. Exclusions are not zero effects. The printed native comparison uses complete terminated candidate log-odds and the three-position patch budget; the two 4B quantized generation probes use a different first-token margin and must not be pooled. The following table is transcribed from the paper, not recomputed from the single live demonstration.""")
code("""labels={'qwen05_grid':'Qwen2.5-0.5B','qwen15_grid':'Qwen2.5-1.5B','smol_grid':'SmolLM2-135M','crane_grid':'Crane','morena_grid':'MORENA','kw5_grid':'KW5'}
native_rows=[]
for k,r in NATIVE_GRID.items():
    for lang in ('en','sw'):
        n=r['coverage'].get(lang+',heldout,measured',0)
        if not n:continue
        m=r['family_macro_reciprocal_abs_error']; names=['signed','local','norm','local_compute_sensitivity']
        native_rows.append([labels[k],lang,n,m[lang+',heldout,signed']['n_families']]+[m[lang+',heldout,'+name]['mean'] for name in names])
aya=EXTRA_PATCH['tiny_aya_native']; am=aya['heldout_mae']
native_rows.append(['Tiny Aya','en',4,2]+[am[k] for k in ('signed_patchspace','local_gradient','activation_norm','local_gradient_compute_challenge')])
patch=pd.DataFrame(native_rows,columns=['checkpoint','language','pairs','families','signed','local','norm','wider_local'])
display(patch)
display(pd.DataFrame([dict(checkpoint=labels[k],**r['coverage']) for k,r in NATIVE_GRID.items()]).fillna(0))
display(pd.DataFrame([dict(checkpoint=m,endpoint=q['endpoint_correct'],full=q['full_correct'],**{name:v['correct'] for name,v in q['methods'].items()}) for m,q in EXTRA_PATCH['quantized_4B'].items()]))
display(pd.DataFrame([dict(checkpoint=m,**{name:v['mean_first_token_margin_abs_error'] for name,v in q['methods'].items()}) for m,q in EXTRA_PATCH['quantized_4B'].items()]))
print('Signed is best in 2/7 cloud strata; Tiny Aya uses a distinct common-mask selector. No selective recipient-specific repair was established.')
""")
md("""## 2. Inspect exact question and completion transcripts
The input contains a fictional reporting rule, ledger, two simultaneous instruments and a separate fact. Scope (neutral/explicit) and cue (none/name/directive) are crossed; the ledger question should not change when an unrelated field is mentioned. Controls ask for individually supplied readings, ledger, separate fact, and unknown. The question body and completion below are copied verbatim, with separate metadata. There is no generated patient information.""")
code(r"""by={r['id']:r for r in DECK}; out={r['id']:r for r in ARCHIVED_QWEN05}
for key in ('en:2:01:0:0:ledger','en:2:01:0:1:ledger','sw:2:01:0:0:ledger','sw:2:01:0:1:ledger'):
    p,z=by[key],out[key]
    print('\n',key,'gold=',p['key'],'stop=',z['stop'])
    print(p['prompt']); print('RAW:',repr(z['raw']))
""")
md("""## 3. Fresh constrained decoding with the exact GGUF bytes
The original machine used Windows Vulkan; this demonstration uses Linux CPU on Colab with the same build number and model file digest. Therefore report numerical differences rather than assuming parity. The assistant prefix is explicit, completion grammar allows one or two ASCII digits, stop type must be eos or word, and the expected gold is not passed to the model. Every fresh response retains its raw content and stop type. Default subset measures the paper's primary paired contrast and direct gate; only FULL_PANEL runs all three queries and six arms.""")
md("""**Verified reference run (Linux CPU, 27 December):** the exact publisher-weight digest and llama.cpp b12602/418fe97b5 were verified. All 136 prompts ran; 125/136 raw-continuation-and-stop pairs matched Windows. English controls 20/20, neutral ledger 2/24 to mention 0/24 (two losses); draft Kiswahili controls 10/20, ledger 2/24 to 2/24 (one gain and one loss), not qualified. This is a backend reproduction on the same prompts, not independent scenario or linguistic validation. The companion repository saves all 136 new raw records in `validation/`.""")
code("""import os, subprocess, tarfile, time, urllib.request, platform, shutil
WORK=Path('/content/acme_demo') if Path('/content').exists() else Path.cwd()/'acme_demo'
WORK.mkdir(exist_ok=True)
WEIGHTS_SHA='74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db'
MODEL_URL='https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/6dd44a1/qwen2.5-0.5b-instruct-q4_k_m.gguf'
RUNTIME_URL='https://github.com/ggml-org/llama.cpp/releases/download/b12602/llama-b12602-bin-ubuntu-x64.tar.gz'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def download(url,dst):
    if dst.exists():return
    tmp=dst.with_suffix(dst.suffix+'.partial')
    with urllib.request.urlopen(url,timeout=120) as src,tmp.open('wb') as f:shutil.copyfileobj(src,f)
    tmp.replace(dst)
if RUN_BEHAVIOR:
    assert platform.system()=='Linux' and platform.machine() in ('x86_64','AMD64'), 'Use an x86-64 Linux Colab runtime.'
    w=WORK/'Qwen2.5-0.5B-Instruct-Q4_K_M.gguf'
    download(MODEL_URL,w); assert sha(w)==WEIGHTS_SHA, 'Checkpoint digest mismatch; do not compare.'
    runtime=WORK/'runtime'; runtime.mkdir(exist_ok=True)
    exe=next(runtime.rglob('llama-server'),None)
    if exe is None:
        archive=WORK/'llama.tar.gz'; download(RUNTIME_URL,archive)
        with tarfile.open(archive) as tf: tf.extractall(runtime,filter='data')
        exe=next(runtime.rglob('llama-server'))
    env=dict(os.environ,LD_LIBRARY_PATH=str(exe.parent)+':'+os.environ.get('LD_LIBRARY_PATH',''))
    version=subprocess.check_output([str(exe),'--version'],stderr=subprocess.STDOUT,env=env).decode()
    print(version); assert '12602' in version and '418fe97' in version
else: print('Live generation skipped by RUN_BEHAVIOR flag.')
""","live")
code(r"""def select(d):
    return FULL_PANEL or ('s' not in d) or (d.get('s')==0 and d.get('c') in (0,1) and d['task']=='ledger')
subdeck=[d for d in DECK if select(d)]
assert len(subdeck)==(904 if FULL_PANEL else 136)
def request(url,body=None,timeout=90):
    q=url if body is None else urllib.request.Request(url,data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(q,timeout=timeout) as f:return json.load(f)
fresh=[]
if RUN_BEHAVIOR:
    import socket
    with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    url=f'http://127.0.0.1:{port}'
    flags=['--model',str(w),'--host','127.0.0.1','--port',str(port),'-c','1536','-t',str(min(4,os.cpu_count() or 1)),'-ngl','0','--parallel','1','--jinja']
    with (WORK/'server.log').open('w') as log:
        proc=subprocess.Popen([str(exe),*flags],stdout=log,stderr=log,env=env)
        try:
            for i in range(120):
                if proc.poll() is not None:raise RuntimeError('llama-server stopped; inspect server.log')
                try:
                    if request(url+'/health',timeout=2).get('status')=='ok':break
                except OSError:time.sleep(1)
            else:raise RuntimeError('server readiness timeout')
            for j,d in enumerate(subdeck,1):
                prompt=render_qwen(d['prompt'],'Qwen2.5-0.5B',True,d['language'])
                r=request(url+'/completion',dict(prompt=prompt,temperature=0,seed=58120,cache_prompt=False,n_predict=16,grammar='root ::= [0-9] [0-9]?',stop=['<|im_end|>']))
                fresh.append(dict(id=d['id'],raw=r['content'],stop=r['stop_type'],mode='greedy',render_sha=hashlib.sha256(prompt.encode()).hexdigest()))
                if j%20==0 or j==len(subdeck):print(j,'/',len(subdeck))
        finally:
            proc.terminate()
            try:proc.wait(10)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
    (WORK/'fresh_outputs.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in fresh),encoding='utf8')
    (WORK/'runtime.json').write_text(json.dumps({'model_sha256':sha(w),'version':version,'flags':flags,'run_count':len(fresh),'backend':'Linux CPU'},indent=2))
else: print('Using embedded archive results for the offline example (not fresh inference).')
""","live")
code("""def subset_summary(d, raw):
    rows=list(join(d,raw,True))
    z=[]
    for l in ('en','sw'):
        rr=[x for x in rows if x['deck']['language']==l]
        c={t:sum(x['correct'] for x in rr if 's' not in x['deck'] and x['deck']['task']==t) for t in ('source0','source1','ledger','separate','unknown')}
        arms=[{x['deck']['id'].split(':')[1]+':'+x['deck']['id'].split(':')[2]:x['correct'] for x in rr if x['deck'].get('s')==0 and x['deck'].get('c')==cue and x['deck']['task']=='ledger'} for cue in (0,1)]
        assert len(arms[0])==24 and arms[0].keys()==arms[1].keys()
        delta=[arms[1][key]-v for key,v in arms[0].items()]
        z.append(dict(language=l,controls=sum(c.values()),gate=sum(c.values())>=18 and min(c.values())>=3,neutral=sum(arms[0].values()),mention=sum(arms[1].values()),gains=sum(v>0 for v in delta),losses=sum(v<0 for v in delta)))
    return pd.DataFrame(z)
ref=[out[d['id']] for d in subdeck]
print('Archived baseline');display(subset_summary(subdeck,ref))
if fresh:
    print('Fresh Linux CPU results');display(subset_summary(subdeck,fresh))
    print('Exact raw-text AND stop agreement:',sum(x['raw']==y['raw'] and x['stop']==y['stop'] for x,y in zip(fresh,ref)),'/',len(ref))
    if FULL_PANEL:print(json.dumps(panel(list(join(subdeck,fresh,True))),indent=2))
""")
md("""## 4. Mechanistic example: modified signed attention rollout in patch space
At the middle residual cut preceding a transformer block, let h0 and h1 be recipient and donor prompt states. Each candidate answer is teacher-forced and followed by the model-declared EOS set. Define the score as log P(gold, EOS) minus logsumexp over the four rival complete-answers. Rather than treating softmax attention as a probability-flow product, integrate signed gradient × activation difference over a straight path at that cut. This is a patch-space analogue of signed rollout, not ordinary attention-matrix multiplication. Sum over hidden channels and candidates to get per-position signed credit; the **sum must approximate the full prompt-swap effect**, which is a numerical check, not a proof of unique causal localization.

We test reciprocal swaps, full teacher-forced sequence donor controls and identity controls, exclude unmatched lengths/candidate boundaries, use eight midpoint nodes, and greedily select 3 positions from an 8-position shortlist (21 exact masks per direction). Compare endpoint gradient × delta, activation norm, and wider local (27 exact masks). Signed scores orient toward the known full effect; this is retrospective fidelity, not blind discovery and not answer repair. The native Qwen2.5-0.5B checkpoint uses its own tokenizer, unlike the GGUF; native FP32 is distinct from quantized CPU behavior.

For speed and reliability, use a GPU Colab for this section. One held-out pair is predefined (family 2, world 01) without choosing based on output. Run may take several minutes. Stop rather than treating a failed identity/full control or excluded token alignment as a result.""")
code((ROOT/'mechanistic_demo.py').read_text(encoding='utf8'))
code("""if RUN_MECHANISTIC:
    import sys
    subprocess.check_call([sys.executable,'-m','pip','-q','install','transformers==4.57.6','accelerate==1.11.0','safetensors==0.8.0'])
    import torch
    from transformers import AutoTokenizer, AutoModelForCausalLM
    device='cuda' if torch.cuda.is_available() else 'cpu'
    torch.set_num_threads(min(4,os.cpu_count() or 1)); torch.manual_seed(713)
    if device=='cuda':torch.backends.cuda.matmul.allow_tf32=False
    repo='Qwen/Qwen2.5-0.5B-Instruct'; rev='7ae557604adf67be50417f59c2c2f167def9a775'
    from huggingface_hub import snapshot_download
    model_dir=Path(snapshot_download(repo,revision=rev,allow_patterns=['*.json','*.safetensors','*.txt','*.model','*.jinja']))
    assert sha(model_dir/'model.safetensors')=='fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe', 'Native checkpoint digest mismatch'
    tok=AutoTokenizer.from_pretrained(model_dir,local_files_only=True,trust_remote_code=False)
    model=AutoModelForCausalLM.from_pretrained(model_dir,local_files_only=True,dtype=torch.float32,attn_implementation='eager',trust_remote_code=False).to(device).eval()
    assert NATIVE_BUDGET in ('auto','quick','full')
    quick=NATIVE_BUDGET=='quick' or (NATIVE_BUDGET=='auto' and device=='cpu')
    settings=dict(nodes=1 if quick else QUADRATURE_NODES,shortlist=1 if quick else 8,k=1 if quick else 3,wider_local_shortlist=2 if quick else 10)
    print('Native budget:',settings,'device:',device,flush=True)
    mech=demonstrate(model,tok,DECK,EX,**settings)
    mech['validation_scope']={'reduced_smoke':quick,**settings,'native_revision':rev,'native_sha256':sha(model_dir/'model.safetensors'),'torch':torch.__version__}
    (WORK/'mechanistic_example.json').write_text(json.dumps(mech,indent=2))
    print({k:v for k,v in mech.items() if k not in ('directions','token_text')})
    if mech['status']=='measured':
        for d in mech['directions']:
            print('Recipient',d['recipient'],'full effect',d['full_effect'],'signed closure residual',d['closure_residual'])
            display(pd.DataFrame(d['methods']).T)
            tokens=mech['token_text'][d['recipient']]
            top=sorted(range(len(tokens)),key=lambda i:abs(d['signed_credit'][i]),reverse=True)[:10]
            display(pd.DataFrame([dict(position=i,token=tokens[i],signed=d['signed_credit'][i],local=d['local_credit'][i],selected=i in d['methods']['signed']['positions']) for i in top]))
        import matplotlib.pyplot as plt
        fig,axs=plt.subplots(2,1,figsize=(12,5),sharex=True)
        for ax,d in zip(axs,mech['directions']):
            ax.plot(d['signed_credit'],label='integrated signed credit');ax.plot(d['local_credit'],alpha=.6,label='local gradient × δ');ax.axhline(0,color='gray',lw=.5);ax.legend();ax.set_ylabel('direction '+str(d['recipient']))
        axs[-1].set_xlabel('Token position at residual cut');plt.tight_layout();plt.show()
    else:print('Pair excluded or control failed; no mechanism claim.')
else:print('Mechanistic live demo skipped by RUN_MECHANISTIC flag.')
""","live")
md("""## 5. How to read the result
- The notebook can reproduce stored scores without inference. Live outputs and candidate score changes are separate from archive readback.
- The native complete-answer score compares likelihoods among a restricted candidate set. It does not automatically imply successful open-ended generation or preserved unrelated facts.
- Correct dual-language controls must pass before interpreting a contrast. Do not reinterpret nonqualification as no effect.
- Four authored bilingual families and the subsequent internal human validation are not a population sample or independent external adjudication; five decoding seeds are not five pretrained models. Models use differently quantized interfaces. The signed method wins in only two of seven measured cloud-native strata; new research must independently validate task transfer and selective recipient repair.
- Fresh logs are saved under the notebook's local working directory and include raw outputs and metadata. For the full archive, code, model digest records, and all seed/activation data see the companion repository.
""")
nb={'cells':cells,'metadata':{'colab':{'provenance':[]},'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python','version':'3.11'}},'nbformat':4,'nbformat_minor':0}
p=ROOT/'notebooks/ACME_Paper_III_Standalone_Colab.ipynb'
p.write_text(json.dumps(nb,ensure_ascii=False,indent=1),encoding='utf8')
print(p,p.stat().st_size,len(cells))

