from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\benchmark_native_offload.py')
s=p.read_text(encoding='utf8')
needle='def compare(args):'
patch='''def patch_smoke(args):
    """Offload execution feasibility only, not cross-dtype mechanism parity."""
    out=Path(args.output);comparison=load(out/'offload_comparison.json')
    assert comparison['numerical_score_sentinel_pass'],'Endpoint numerical sentinels must pass before patch feasibility'
    assert args.gpu_window_authorized,'No GPU until parent-cleared window'
    pin=verify_checkpoint(args.model);assert psutil.virtual_memory().available/GIB>=args.min_offload_cpu_gib
    free,total=torch.cuda.mem_get_info(0);assert free/GIB>=args.min_gpu_free_gib and free/GIB>=args.cap_gib+.8
    torch.cuda.reset_peak_memory_stats(0)
    start=time.monotonic()
    r,details=init_offload(args.model,args.cap_gib,args.cpu_cap_gib,'float16',args.threads)
    p=out/'fp16_patch_smoke.jsonl'
    if p.exists():raise SystemExit('Preserve existing patch feasibility log; distinct output required')
    log(p,dict(stage='fp16_patch_smoke',kind='runtime',status='loaded',publisher=pin,details=details,seconds=time.monotonic()-start,resources=mem(True)))
    deck={x['id']:x for x in load(args.deck)}
    assert len(args.ids)==2
    e1,e2=[prep(r,deck[x]) for x in args.ids];assert e1['n']==e2['n'] and e1['regions']==e2['regions']
    cut=args.patch_cut;assert 0<=cut<len(r.layers)
    allmask=list(range(e1['n']))
    base1=r.causal_prefix(e1);base2=r.causal_prefix(e2);h1=r.capture_prompt(e1,cut);h2=r.capture_prompt(e2,cut)
    ref1=r.score_from_prefix(e1,*base1,(None,));ref2=r.score_from_prefix(e2,*base2,(None,))
    controls=[]
    for label,e,own,donor,ownh,donorh,ref in [('a',e1,base1,base2,h1,h2,ref1),('b',e2,base2,base1,h2,h1,ref2)]:
        t0=time.monotonic()
        ident=r.causal_prefix(e,cut,ownh,allmask);empty=r.causal_prefix(e,cut,donorh,[])
        full=r.causal_prefix(e,cut,donorh,allmask)
        si=r.score_from_prefix(e,*ident,(None,));se=r.score_from_prefix(e,*empty,(None,));sf=r.score_from_prefix(e,*full,(None,))
        diff=lambda a,b:max(abs(a['lp'][k]-b['lp'][k]) for k in a['lp'])
        ie=diff(si,ref);ee=diff(se,ref);first=float((full[0]-donor[0]).abs().max())
        generation_ok=si['generated']==se['generated']==ref['generated']
        check=ie<=args.logit_tol and ee<=args.logit_tol and first<=args.logit_tol and generation_ok
        c=dict(stage='fp16_patch_smoke',kind='execution_control',id=label,status='passed' if check else 'failed',cut=cut,mask_n=len(allmask),identity_complete_candidate_LP_error=ie,empty_complete_candidate_LP_error=ee,full_prompt_first_raw_logit_donor_error=first,identity_empty_generation_exact=generation_ok,baseline=ref,full_prompt_swap=sf,seconds=time.monotonic()-t0,resources=mem(True),scope='FP16 dispatched execution only; no BF16 activation/gradient equivalence claim; future candidate tails need not match donor after full prompt-only swap.')
        controls.append(c);log(p,c)
    write(out/'fp16_patch_execution_feasibility.json',dict(passed=all(x['status']=='passed' for x in controls),controls=controls,note='This only checks offloaded-model forward-hook feasibility. Native BF16 model activation and gradient equivalence are NOT established.'))
    del r;gc.collect();torch.cuda.empty_cache()

'''
assert needle in s;s=s.replace(needle,patch+needle)
s=s.replace("choices=['bf16_cpu','fp16_offload','weight_audit','compare']","choices=['bf16_cpu','fp16_offload','weight_audit','compare','fp16_patch_smoke']")
s=s.replace("p.add_argument('--no-candidate-pool',action='store_true')","p.add_argument('--no-candidate-pool',action='store_true');p.add_argument('--patch-cut',type=int,default=18)")
s=s.replace("if args.stage=='compare':compare(args)\n else:","if args.stage=='compare':compare(args)\n elif args.stage=='fp16_patch_smoke':\n  assert args.model and args.deck;patch_smoke(args)\n else:")
p.write_text(s,encoding='utf8')

