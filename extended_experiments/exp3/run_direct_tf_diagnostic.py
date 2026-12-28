"""Separate direct teacher-forced FP16 diagnostic after failed AR/TF parity.
All previous failures retained. No cross-precision or cached-score equivalence claim.
"""
from run_exp3_12h_budget import *
from types import SimpleNamespace
import traceback

def worker():
    a=SimpleNamespace(model='D:/ACME_Paper_III_Panel_Weights/qwen3_4b_native_verified',deck='../exp1/Qwen3-4B.sw.deck.json',quant_reference='quant_reference.json',cross_deck='../exp1/Qwen3-4B.sw.whitespace.deck.json',cross_raw='../exp1/Qwen3-4B.sw.whitespace.raw.jsonl',output='native_direct_diagnostic',threads=6,cap_gib=3.5,gpu_window_authorized=True)
    d=Path(a.output);d.mkdir(exist_ok=True);out=d/'direct.jsonl';clock=Clock(float(sys.argv[2]))
    pin=bo.verify_checkpoint(a.model)
    assert psutil.virtual_memory().available/GIB>=9 and torch.cuda.mem_get_info(0)[0]/GIB>=4.5
    r,detail=bo.init_offload(a.model,3.5,12.,'float16',6);r.candidate_batch=1
    log(out,dict(kind='runtime',status='loaded',details=detail,publisher=pin,diagnostic_only=True,score='direct teacher-forced, batch=1, unconditioned complete candidate + EOS',original_failed_control='native_12h_budget_retry/fp16_offload.jsonl'))
    rows,by=rows_deck(a);refs=json.loads(Path(a.quant_reference).read_text(encoding='utf8'))
    # 48 greedies + fixed seed sample, no cached score. Greedy direct HF.
    for x in rows:
        clock.check('native_generation',10);t=time.monotonic();e=prep(r,x);ref=refs[x['id']];assert e['prompt_sha']==ref['render_sha']
        g,lg=native_greedy_logits(r,e);gs=[g]
        if x['world'] in SAMPLE_WORLDS:
            gs.extend(r.generate(e,seed=s) for s in SEEDS)
        log(out,dict(kind='parity',id=x['id'],status='measured',native=gs,quant_raw=ref['raw'],quant_correct=bool(ref['ok']),quant_stop=ref['stop'],render_sha=e['prompt_sha'],tokens=e['n'],diagnostic_only=True,seconds=time.monotonic()-t))
        clock.add('native_generation',time.monotonic()-t)
    write(d/'fp16_behavior_gate_diagnostic.json',gate_summary(latest(out,'parity'),rows))
    # Fixed structurally aligned two contrasts, each processed before more cuts.
    pairs={}
    for contrast,x,y in select_pairs(a,by):
        if contrast in pairs:continue
        es,al=exact_pair(r,x,y)
        if es:pairs[contrast]=(x,y,es)
        if len(pairs)==2:break
    ctx={}
    for con,(x,y,es) in pairs.items():
        clock.check('teacher',20);t=time.monotonic()
        n=es[0]['n'];whole=list(range(n));pid=x['id']+'::'+y['id']
        # Scores and captured per-candidate full-state tensors use identical shapes.
        states=[];hs=[];base=[];gen=[]
        for e in es:
            s,lp=r.capture_candidates(e,list(CUT_ORDER));states.append(s);base.append(lp)
            hs.append(r.capture_prompt(e,list(CUT_ORDER)))
            gen.append([r.generate(e,seed=seed) for seed in (None,)+SEEDS])
        err=[lp_error(teacher(r,e,clock),lp) for e,lp in zip(es,base)]
        ok=max(err)<=TOL
        log(out,dict(kind='pair_baseline',id=pid,contrast=con,status='measured' if ok else 'control_failed',teacher_repeat_lp_error=err,lp=base,margin=[r.score_dict(e,l) for e,l in zip(es,base)],generated=gen,diagnostic_only=True,seconds=time.monotonic()-t))
        if ok:ctx[con]=(x,y,es,pid,states,hs,base,gen)
    def direct_group(e,cut,source,mask,full=False):
        vals={}
        for key,g in e['groups'].items():
            clock.check('teacher',3);t=time.monotonic()
            def patch(_,args):
                z=args[0];h=source[key].to(z.device,z.dtype)
                if full:return (h,*args[1:])
                q=z.clone()
                if mask:q[:,mask]=h[:,mask]
                return (q,*args[1:])
            with torch.no_grad(),hooks((r.layers[cut],patch)):
                zz=r.m(input_ids=g['input'],attention_mask=torch.ones_like(g['input']),use_cache=False,logits_to_keep=g['length']+1).logits
            vals.update(zip(g['vals'],r.complete_lp(zz,g['tail']).tolist()));clock.add('teacher',time.monotonic()-t)
        return vals
    for cut in CUT_ORDER:
        for con,(x,y,es,pid,states,hs,base,gen) in ctx.items():
            clock.check('cut',90);t=time.monotonic();whole=list(range(es[0]['n']))
            ctl=[];patch=[];newgen=[]
            for i,e in enumerate(es):
                j=1-i
                ident=direct_group(e,cut,states[i][cut],whole);empty=direct_group(e,cut,states[j][cut],[])
                donor=direct_group(e,cut,states[j][cut],whole,True)
                lp=direct_group(e,cut,states[j][cut],whole)
                gi=r.generate(e,cut,hs[i][cut],whole);ge=r.generate(e,cut,hs[j][cut],[])
                g=[r.generate(e,cut,hs[j][cut],whole,seed=s) for s in ((None,)+SEEDS if cut==18 else (None,))]
                err=[lp_error(ident,base[i]),lp_error(empty,base[i]),lp_error(donor,base[j])]
                ctl.append(dict(identity_lp=err[0],empty_lp=err[1],full_sequence_donor_lp=err[2],identity_generation=same_generation(gi,gen[i][0]),empty_generation=same_generation(ge,gen[i][0]),passed=max(err)<=TOL and same_generation(gi,gen[i][0]) and same_generation(ge,gen[i][0])))
                patch.append(lp);newgen.append(g)
            ok=all(c['passed'] for c in ctl)
            log(out,dict(kind='patch',id=pid,contrast=con,cut=cut,region='whole',status='measured' if ok else 'control_failed',controls=ctl,baseline_lp=base,patched_lp=patch,effects=[r.score_dict(e,l)-r.score_dict(e,b) for e,l,b in zip(es,patch,base)],generated=newgen,diagnostic_only=True,seconds=time.monotonic()-t))
            if ok and cut in (18,0,35):
                for region in REGION_ORDER:
                    clock.check('region',20);t=time.monotonic();lps=[];gs=[]
                    for i,e in enumerate(es):
                        mask=e['regions'][region];lps.append(direct_group(e,cut,states[1-i][cut],mask))
                        gs.append([r.generate(e,cut,hs[1-i][cut],mask,seed=s) for s in ((None,)+SEEDS if cut==18 else (None,))])
                    log(out,dict(kind='patch',id=pid,contrast=con,cut=cut,region=region,status='measured',controls=ctl,mask=es[0]['regions'][region],baseline_lp=base,patched_lp=lps,effects=[r.score_dict(e,l)-r.score_dict(e,b) for e,l,b in zip(es,lps,base)],generated=gs,diagnostic_only=True,seconds=time.monotonic()-t))
            clock.add('cut',time.monotonic()-t)
if __name__=='__main__':
    end=1798430400 # 07:00 EAT, reserve time for E4; not original 07:30 cutoff
    if len(sys.argv)>1 and sys.argv[1]=='worker':
        try:worker()
        except BudgetEnd as e:log(Path('native_direct_diagnostic')/'direct.jsonl',dict(kind='budget',status='time_stop',reason=str(e)))
        except Exception as e:log(Path('native_direct_diagnostic')/'direct.jsonl',dict(kind='exception',status='failed',error=repr(e),traceback=traceback.format_exc()));raise
    else:
        d=Path('native_direct_diagnostic');d.mkdir(exist_ok=True)
        assert now()<end and not (d/'controller.jsonl').exists()
        write(d/'protocol.json',dict(scope='FP16 direct-TF diagnostic following failed cached-AR/TF control; no native BF16 or quantized equivalence. Fixed sample/cut order unchanged. Direct scores and generation separate; no score-path equivalence claimed.',prior_failure='../native_12h_budget_retry/fp16_offload.jsonl',prior_failure_sha=digest('native_12h_budget_retry/fp16_offload.jsonl'),model_revision='1cfa9a7208912126459214e8b04321603b3df60c',script_sha=digest(__file__),cut_order=CUT_ORDER,seeds=SEEDS,hard_end_utc=iso(end),lp_tolerance=TOL))
        with (d/'worker.log').open('ab') as f:
            proc=subprocess.Popen([sys.executable,'-u',__file__,'worker',str(end)],stdout=f,stderr=f,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            log(d/'controller.jsonl',dict(kind='controller',status='started',pid=proc.pid))
            try:rc=proc.wait(timeout=max(1,end-now()));state='complete' if rc==0 else 'failed'
            except subprocess.TimeoutExpired:proc.terminate();proc.wait(timeout=15);state='hard_timeout';rc=proc.returncode
            log(d/'controller.jsonl',dict(kind='controller',status=state,returncode=rc))

