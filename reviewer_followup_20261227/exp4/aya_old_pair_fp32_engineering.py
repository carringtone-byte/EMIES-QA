"""Actual cached Tiny Aya old-pair FP32 runtime parity, NOT new study inference. Run only after GPU work frees sufficient RAM."""
import os,sys,time,threading,json,re
os.environ['CUDA_VISIBLE_DEVICES']='';os.environ['OMP_NUM_THREADS']='4';os.environ['MKL_NUM_THREADS']='4'
from pathlib import Path
import psutil
ROOT=Path(__file__).resolve().parent
UTIL=ROOT/'aya_old_pair_fp32_engineering'
UTIL.mkdir(exist_ok=True)
log=UTIL/'events.jsonl'
if log.exists():raise FileExistsError('Use a new explicit result folder for a repeat')
def emit(obj):
    obj={**obj,'unix':time.time(),'available_ram_gb':psutil.virtual_memory().available/1e9,'engineering_only':True}
    with log.open('a',encoding='utf8') as f:f.write(json.dumps(obj)+'\n');f.flush()
    print(json.dumps(obj),flush=True)
if psutil.virtual_memory().available<20e9:
    emit({'stage':'resource_gate_failed','threshold_gb':20});sys.exit(77)
def watch():
    low=0
    while True:
        av=psutil.virtual_memory().available
        low=low+1 if av<3e9 else 0
        if low>=2:
            emit({'stage':'stopped_memory_pressure','available_bytes':av});os._exit(88)
        time.sleep(2)
threading.Thread(target=watch,daemon=True).start()
sys.path.insert(0,str(ROOT.parent/'exp3'))
import torch
from native_runner import NativeRunner
from shared_prefix_gradient import *
torch.set_num_threads(4)
torch.set_num_interop_threads(1)
model=Path.home()/'Documents/ACME_Q2_Replication/models/tiny-aya-global'
deck=ROOT.parent.parent/'archive/cloud/native_patch/kisw_fresh_digit_deck.json'
rows={x['id']:x for x in json.loads(deck.read_text(encoding='utf8'))}
a=rows['en:0:01:0:0:ledger'];b=rows['en:0:01:0:1:ledger']
values=sorted(set(re.findall(r'(?<!\d)\d+(?!\d)',a['prompt']))|{'0'},key=int)
assert len(values)==5 and a['key']==b['key']
emit({'stage':'loading_native_Aya_FP32_CPU','model_path':str(model),'threads':4,'old_pair':[a['id'],b['id']],'note':'Exact BF16 stored checkpoint loaded FP32, matches historical native precision; separate engineering test'})
t0=time.monotonic()
r=NativeRunner(model,'cpu','float32',4,1,checkpoint_grad=True)
emit({'stage':'model_loaded','seconds':time.monotonic()-t0,'dtype':str(r.m.dtype),'layers':len(r.layers)})
R=r.prepare(a['prompt'],'en',values,a['key']);D=r.prepare(b['prompt'],'en',values,b['key'])
assert R['n']==D['n'];cut=len(r.layers)//2
emit({'stage':'old_pair_prepared','cut':cut,'tokens':R['n'],'candidates':values})
t0=time.monotonic();hr=r.capture_prompt(R,cut);hd=r.capture_prompt(D,cut)
emit({'stage':'native_prompt_capture','seconds':time.monotonic()-t0})
t0=time.monotonic();states,lp=r.capture_candidates(R,cut)
emit({'stage':'direct_native_candidate_capture','seconds':time.monotonic()-t0,'candidate_lp':lp})
t0=time.monotonic()
try:
    # BF16 shapes can induce native kernel differences; report, don't conceal.
    cstates,clp=capture_candidates_shared(r,R,[cut]);state_max=max(float((r.load_state(states[cut][k]).float()-r.load_state(cstates[cut][k]).float()).abs().max()) for k in states[cut])
    state_rel=max(float((r.load_state(states[cut][k]).float()-r.load_state(cstates[cut][k]).float()).norm()/r.load_state(states[cut][k]).float().norm().clamp_min(1e-12)) for k in states[cut])
    cerr=max(abs(lp[k]-clp[k]) for k in lp)
    emit({'stage':'shared_native_candidate_capture','seconds':time.monotonic()-t0,'candidate_lp':clp,'max_lp_error':cerr,'state_max_error':state_max,'state_rel_L2_error':state_rel,'pass_lp':cerr<=.002})
    del cstates
except Exception as ex:
    emit({'stage':'shared_native_capture_failed','error':str(ex)})
# One actual old-pair point at midpoint between endpoints, not a held-out study case.
h=hr.float()+.5*(hd.float()-hr.float())
t0=time.monotonic();q=r.evaluate(R,cut,states,h=h)
emit({'stage':'direct_interpolated_score','seconds':time.monotonic()-t0,'score':q['score'],'candidate_lp':q['lp']})
t0=time.monotonic();s=shared_prefix_evaluate(r,R,cut,states,h)
err=max(abs(q['lp'][k]-s['lp'][k]) for k in q['lp'])
emit({'stage':'shared_interpolated_score','seconds':time.monotonic()-t0,'score':s['score'],'candidate_lp':s['lp'],'max_lp_error':err,'pass':err<=.002})
if err>.002:
    emit({'stage':'failed_shared_score_parity_no_gradient'});sys.exit(2)
t0=time.monotonic();qg=r.evaluate(R,cut,states,h=h,grad=True)
emit({'stage':'direct_interpolated_gradient','seconds':time.monotonic()-t0,'score':qg['score'],'gradient_norm':float(qg['grad'].norm()),'gradient_peak':float(qg['grad'].abs().max())})
t0=time.monotonic();sg=shared_prefix_evaluate(r,R,cut,states,h,grad=True)
diff=qg['grad']-sg['grad'];res={'stage':'shared_interpolated_gradient','seconds':time.monotonic()-t0,
   'score':sg['score'],'gradient_norm':float(sg['grad'].norm()),'gradient_max_error':float(diff.abs().max()),
   'gradient_rel_L2_error':float(diff.norm()/qg['grad'].norm().clamp_min(1e-12)),
   'max_candidate_score_error':max(abs(qg['lp'][k]-sg['lp'][k]) for k in qg['lp'])}
res['pass']=res['max_candidate_score_error']<=.002 and (res['gradient_max_error']<=1e-5 or res['gradient_rel_L2_error']<=.01)
emit(res);emit({'stage':'finished_engineering_parity','pass':res['pass'],'counts':dict(r.counts)})


