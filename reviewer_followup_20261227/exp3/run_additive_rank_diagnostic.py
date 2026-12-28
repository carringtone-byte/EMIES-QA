"""Separate E3 additive-delta ranking diagnostic on fixed previously captured pair.
Original absolute patch identity failure retained. Same cut, positions budget and seeds.
No prospective or cross-precision claim. Full candidate baseline + prompt-only delta.
"""
from run_exp3_12h_budget import *
from types import SimpleNamespace
import traceback
from resident_suffix_rank_direct_diagnostic import resident_suffix
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'exp4'))
from candidate_additive_delta import install
OUT=Path('native_additive_rank_diagnostic')
PAYLOAD=Path('native_direct_rank_diagnostic/rank_payload.pt')
MODEL='D:/ACME_Paper_III_Panel_Weights/qwen3_4b_native_verified'
END=1798443300 # 10:35 EAT, fixed compute deadline
@torch.no_grad()
def direct_delta(r,e,clock,cut,delta,mask):
    out={}
    for key,g in e['groups'].items():
        clock.check('direct_delta',1);t=time.monotonic()
        def patch(_,args):
            z=args[0];n=e['n'];y=z.clone()
            y[:,mask]=(z[:,mask].float()+delta[mask].to(z.device)).to(z.dtype)
            return (y,*args[1:])
        with hooks((r.layers[cut],patch)):
            zz=r.m(input_ids=g['input'],attention_mask=torch.ones_like(g['input']),use_cache=False,logits_to_keep=g['length']+1).logits
        out.update(zip(g['vals'],r.complete_lp(zz,g['tail']).tolist()))
        clock.add('direct_delta',time.monotonic()-t)
    return out
def worker():
    OUT.mkdir(exist_ok=False);f=OUT/'rank.jsonl';clock=Clock(END);x=torch.load(PAYLOAD,map_location='cpu',weights_only=True);cut=x['cut'];assert cut==31
    import benchmark_native_offload as bo, psutil,gc
    pin=bo.verify_checkpoint(MODEL)
    assert psutil.virtual_memory().available/GIB>=9 and torch.cuda.mem_get_info(0)[0]/GIB>=4.5
    st=x['states'];hs=x['hs'];base_lp=x['baseline_lp'];pid=x['pair_id'];diag=True
    # Exact independent direct full-native teacher-forcing anchor (not original absolute full swap).
    r,detail=bo.init_offload(MODEL,3.5,12.,'float16',6);r.candidate_batch=1;es=[prep(r,z) for z in x['rows']]
    delta=[hs[1-i].float()-hs[i].float() for i in (0,1)];mask=list(range(es[0]['n']))
    controls=[];truthlp=[]
    for i,u in enumerate(es):
        b=direct_delta(r,u,clock,cut,delta[i]*0,mask)
        em=direct_delta(r,u,clock,cut,delta[i],[])
        full=direct_delta(r,u,clock,cut,delta[i],mask);truthlp.append(full)
        controls.append(dict(identity=lp_error(b,base_lp[i]),empty=lp_error(em,base_lp[i])))
    log(f,dict(kind='direct_anchor',id=pid,cut=cut,controls=controls,full_lp=truthlp,baseline_lp=base_lp,diagnostic_only=True))
    if max(v for c in controls for v in c.values())>TOL:return
    del r,es;gc.collect();torch.cuda.empty_cache()
    r,detail=resident_suffix(MODEL,cut,threads=6);r.candidate_batch=1;install(r);es=[prep(r,z) for z in x['rows']]
    for i,u in enumerate(es):r._delta_prompt_references[(u['prompt_sha'],cut)]=hs[i]
    ctl=[]
    for i,u in enumerate(es):
        own,other=st[i],st[1-i];h,don=hs[i],hs[1-i]
        replay=r.evaluate(u,cut,own);identity=r.evaluate(u,cut,own,h=h);empty=r.evaluate(u,cut,own,h=don,mask=[]);swap=r.evaluate(u,cut,own,full_source=other);full=r.evaluate(u,cut,own,h=don)
        err=dict(replay=lp_error(replay['lp'],base_lp[i]),identity=lp_error(identity['lp'],base_lp[i]),empty=lp_error(empty['lp'],base_lp[i]),teacher_full_sequence=lp_error(swap['lp'],base_lp[1-i]),prompt_full=lp_error(full['lp'],truthlp[i]))
        ctl.append(dict(direction=i,errors=err,passed=max(err.values())<=TOL))
    good=all(z['passed'] for z in ctl);log(f,dict(kind='rank_controls',id=pid,cut=cut,controls=ctl,status='measured' if good else 'control_failed',diagnostic_only=True))
    if not good:return
    clock.check('rank',60);rank=r.rank(*es,cut,*st,*hs,nodes=2,k=3)
    base=[r.score_dict(u,base_lp[i]) for i,u in enumerate(es)];full=[r.score_dict(u,truthlp[i]) for i,u in enumerate(es)];truth=[v-b for v,b in zip(full,base)]
    log(f,dict(kind='rank_selection',id=pid,cut=cut,status='measured',nodes=2,k=3,rank=rank,endpoints=base,full_effects=truth,closure=[v-t for v,t in zip(rank['integrated_sum'],truth)],diagnostic_only=True,compute='equal token budget, unequal gradient compute; separate E4 uses equal pass proxy'))
    measured={}
    for method,mask in rank['masks'].items():
        clock.check('mask_score',8)
        z=[r.evaluate(u,cut,st[i],h=hs[1-i],mask=mask) for i,u in enumerate(es)];eff=[q['score']-base[i] for i,q in enumerate(z)];err=[abs(q-t) for q,t in zip(eff,truth)]
        v=dict(mask=mask,lp=[q['lp'] for q in z],effects=eff,absolute_error=err,normalized_error=[q/max(abs(t),1e-6) for q,t in zip(err,truth)])
        measured[method]=v;log(f,dict(kind='rank_mask_score',id=pid,cut=cut,method=method,status='measured',diagnostic_only=True,**v))
    del r,es;gc.collect();torch.cuda.empty_cache()
    clock.check('reload',90);r,detail=bo.init_offload(MODEL,3.5,12.,'float16',6);r.candidate_batch=1;es=[prep(r,z) for z in x['rows']]
    for method,v in measured.items():
        clock.check('decode',30);mask=v['mask']
        tf=[direct_delta(r,u,clock,cut,delta[i],mask) for i,u in enumerate(es)]
        err=[lp_error(tf[i],v['lp'][i]) for i in (0,1)];ok=max(err)<=TOL
        gs=[[r.generate(u,cut,hs[1-i],mask,seed=s) for s in (None,)+SEEDS] for i,u in enumerate(es)]
        log(f,dict(kind='rank_mask_decode',id=pid,cut=cut,method=method,status='measured' if ok else 'control_failed',mask=mask,lp_error=err,direct_teacher_lp=tf,generated=gs,diagnostic_only=True))
    log(f,dict(kind='complete',status='complete',diagnostic_only=True))
if __name__=='__main__':
    if len(sys.argv)>1:worker()
    else:
        import psutil
        status=Path('../exp4/Qwen4_SW_12h_additive_diagnostic/status.json')
        while now()<END-180:
            if status.exists():
                s=json.loads(status.read_text(encoding='utf8'))
                used=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.used','--format=csv,noheader,nounits'],text=True).strip())
                if used<500 and s.get('state') and psutil.virtual_memory().available/GIB>=9:
                    proc=subprocess.Popen([sys.executable,'-u',__file__,'worker'],cwd=Path.cwd(),creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                    print('worker started',proc.pid,flush=True)
                    try:rc=proc.wait(timeout=max(1,END-now()))
                    except subprocess.TimeoutExpired:proc.terminate();proc.wait(10);rc=124
                    print('worker exit',rc,flush=True);break
            time.sleep(10)
