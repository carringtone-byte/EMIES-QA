"""Fresh-process decoding for completed additive rank scores after reload access violation.
No change to rank selection, pair, scores, masks, seeds, or tolerances.
"""
from run_additive_rank_diagnostic import *
if __name__=='__main__':
    if len(sys.argv)>1:
        f=OUT/'rank_decode_retry.jsonl'
        clock=Clock(END);x=torch.load(PAYLOAD,map_location='cpu',weights_only=True);cut=x['cut'];hs=x['hs'];pid=x['pair_id']
        measured=[z for z in load_rows(OUT/'rank.jsonl') if z['kind']=='rank_mask_score' and z['status']=='measured']
        assert len(measured)==8
        pin=bo.verify_checkpoint(MODEL)
        assert psutil.virtual_memory().available/GIB>=9 and torch.cuda.mem_get_info(0)[0]/GIB>=4.5
        r,detail=bo.init_offload(MODEL,3.5,12.,'float16',6);r.candidate_batch=1;es=[prep(r,z) for z in x['rows']]
        delta=[hs[1-i].float()-hs[i].float() for i in (0,1)]
        for v in measured:
            clock.check('decode',30);mask=v['mask']
            tf=[direct_delta(r,u,clock,cut,delta[i],mask) for i,u in enumerate(es)]
            err=[lp_error(tf[i],v['lp'][i]) for i in (0,1)];ok=max(err)<=TOL
            gs=[[r.generate(u,cut,hs[1-i],mask,seed=s) for s in (None,)+SEEDS] for i,u in enumerate(es)]
            log(f,dict(kind='rank_mask_decode',id=pid,cut=cut,method=v['method'],status='measured' if ok else 'control_failed',mask=mask,lp_error=err,direct_teacher_lp=tf,generated=gs,diagnostic_only=True))
        log(f,dict(kind='complete',status='complete',diagnostic_only=True))
    else:
        status=Path('../exp4/Qwen4_SW_screened_extension/status.json')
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
