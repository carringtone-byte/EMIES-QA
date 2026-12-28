from run_exp3_12h_budget import *
from types import SimpleNamespace
import resident_suffix_rank_direct_diagnostic as rank
a=SimpleNamespace(model='D:/ACME_Paper_III_Panel_Weights/qwen3_4b_native_verified',deck='../exp1/Qwen3-4B.sw.deck.json',quant_reference='quant_reference.json',cross_deck='../exp1/Qwen3-4B.sw.whitespace.deck.json',cross_raw='../exp1/Qwen3-4B.sw.whitespace.raw.jsonl',output='native_direct_rank_diagnostic',threads=6,cap_gib=3.5,gpu_window_authorized=True,increment_batch=3)
d=Path(a.output);end=1798431300 # 07:15 EAT
if len(sys.argv)>1:
    c=Clock(end)
    if sys.argv[1]=='prepare':
        bo.verify_checkpoint(a.model);assert psutil.virtual_memory().available/GIB>=9 and torch.cuda.mem_get_info(0)[0]/GIB>=4.5
        r,_=bo.init_offload(a.model,3.5,12.,'float16',6);r.candidate_batch=1
        _,by=rows_deck(a)
        for contrast,x,y in select_pairs(a,by):
            if contrast!='balanced_one_space':continue
            es,alignment=exact_pair(r,x,y)
            if es:
                rank.prepare_rank_payload(r,a,(x,y),es,x['id']+'::'+y['id'],contrast,True,c);break
    else:rank.run_rank(a,c)
else:
    deadline=end-120
    while now()<deadline:
        ctl=Path('native_direct_diagnostic/controller.jsonl')
        records=load_rows(ctl) if ctl.exists() else []
        if records and records[-1].get('status') in ('complete','failed','hard_timeout'):
            used=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.used','--format=csv,noheader,nounits'],text=True).strip())
            if used<500 and psutil.virtual_memory().available/GIB>=9:
                d.mkdir(exist_ok=False);write(d/'protocol.json',dict(diagnostic_only=True,cut=31,scope='Fixed same-space old pair, direct TF resident-suffix controls; old AR/TF and runtime equivalence failed; no masked score cached path claim.',script_sha=digest(__file__),rank_script_sha=digest('resident_suffix_rank_direct_diagnostic.py'),deadline_utc=iso(end),seeds=SEEDS))
                for stage in ('prepare','rank'):
                    if now()>=end-30:break
                    with (d/(stage+'.log')).open('ab') as f:
                        proc=subprocess.Popen([sys.executable,'-u',__file__,stage],stdout=f,stderr=f,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                        log(d/'controller.jsonl',dict(kind='child',stage=stage,status='started',id=proc.pid))
                        try:rc=proc.wait(timeout=max(1,end-now()));status='complete' if rc==0 else 'failed'
                        except subprocess.TimeoutExpired:proc.terminate();proc.wait(timeout=10);status='hard_timeout';rc=proc.returncode
                        log(d/'controller.jsonl',dict(kind='child',stage=stage,status=status,returncode=rc))
                    if rc!=0:break
                log(d/'controller.jsonl',dict(kind='controller',status='finished'));break
        time.sleep(10)

