from pathlib import Path
p=Path('.')
s=(p/'resident_suffix_rank_budget.py').read_text(encoding='utf8')
s=s.replace('torch.cuda.mem_get_info(0)[0]/1024**3>=5','torch.cuda.mem_get_info(0)[0]/1024**3>=4.5')
s=s.replace('r,detail=resident_suffix(a.model,cut,threads=a.threads);e,g=', 'r,detail=resident_suffix(a.model,cut,threads=a.threads);r.candidate_batch=1;e,g=')
# Direct TF validation against suffix replay; no cached score equivalence claim.
i=s.index('    r,detail=bo.init_offload(a.model,a.cap_gib')
s=s[:i]+"""    from run_exp3_12h_budget import teacher
    r,detail=bo.init_offload(a.model,a.cap_gib,12.,'float16',a.threads);r.candidate_batch=1;es=[prep(r,z) for z in x['rows']]
    for method,v in measured.items():
        clock.check('rank_decode',30);t=time.monotonic();mask=v['mask']
        tf=[teacher(r,u,clock,cut,hs[1-i],mask) for i,u in enumerate(es)]
        err=[lp_error(tf[i],v['lp'][i]) for i in (0,1)];ok=max(err)<=TOL
        gs=[[r.generate(u,cut,hs[1-i],mask,seed=s) for s in (None,)+SEEDS] for i,u in enumerate(es)]
        log(dest,dict(kind='rank_mask_decode',id=pid,cut=cut,method=method,status='measured' if ok else 'control_failed',mask=mask,lp_error=err,direct_teacher_lp=tf,generated=gs,diagnostic_only=True,seconds=time.monotonic()-t));clock.add('rank_decode',time.monotonic()-t)
"""
(p/'resident_suffix_rank_direct_diagnostic.py').write_text(s,encoding='utf8')

