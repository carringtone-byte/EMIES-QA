from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\run_exp3_batch_memo_parity.py')
s=p.read_text(encoding='utf8')
s=s.replace("from batch_memo_generation import batch_memo_generate","from batch_memo_generation import batch_memo_generate,batch_recompute_generate,native_greedy_logits,compare_greedy_logits")
s=s.replace("p.add_argument('--increment-batch',type=int,default=3)","p.add_argument('--increment-batch',type=int,default=3);p.add_argument('--query-pad',type=int,default=16);p.add_argument('--recompute',action='store_true');p.add_argument('--logit-tol',type=float,default=.06)")
s=s.replace("p.add_argument('--sentinels',type=int,default=2","p.add_argument('--sentinels',type=int,default=1")
s=s.replace("args=p.parse_args();d=Path(args.output)","args=p.parse_args();assert args.sentinels==1,'exact first-row raw-logit singleton audit required';d=Path(args.output)")
s=s.replace("implementation='unpadded equal-length native prompt minibatch + deduplicated generated-prefix native batched continuation'","implementation='same-length minibatch + deduplicated native draws; causal future query-pad and exact crop or whole-prefix recomputation, actual raw-logit singleton gate'")
old="""  print('PREFILL START',bi,len(items),es[0]['n'],flush=True)
  pre=r.causal_prefix_batch(es) if len(es)>1 else [r.causal_prefix(es[0])]
  pretime=time.monotonic()-tic
  print('PREFILL DONE',bi,len(items),'seconds',round(pretime,2),flush=True)
  t1=time.monotonic();generated=batch_memo_generate(r,es,pre,modes,batch=args.increment_batch,verbose=True);gentime=time.monotonic()-t1"""
new="""  audit={} if bi==0 else None
  if args.recompute:
   pre=None;pretime=0;t1=time.monotonic()
   generated=batch_recompute_generate(r,es,modes,batch=args.increment_batch,verbose=True,audit=audit)
   gentime=time.monotonic()-t1
  else:
   print('PREFILL START',bi,len(items),es[0]['n'],flush=True)
   pre=r.causal_prefix_batch(es) if len(es)>1 else [r.causal_prefix(es[0])]
   pretime=time.monotonic()-tic
   print('PREFILL DONE',bi,len(items),'seconds',round(pretime,2),flush=True)
   t1=time.monotonic();generated=batch_memo_generate(r,es,pre,modes,batch=args.increment_batch,verbose=True,query_pad=args.query_pad,audit=audit);gentime=time.monotonic()-t1"""
assert old in s;s=s.replace(old,new)
s=s.replace("batch_shared_generation_seconds=gentime,increment_batch=args.increment_batch,increment_counts=", "batch_shared_generation_seconds=gentime,increment_batch=args.increment_batch,query_pad=args.query_pad if not args.recompute else None,recompute=args.recompute,increment_counts=")
old2="""    alt=r.generate(e)
    q['generation_crosscheck']=alt
    q['singleton_control_pass']=alt['raw']==outs[0]['raw'] and alt['terminated']==outs[0]['terminated']
    if not q['singleton_control_pass']:
     q['status']='batch_parity_failed';append(results,q)
     raise SystemExit('Batch greedy numerical parity failed; use same-row singleton path')"""
new2="""    alt,ref_logits=native_greedy_logits(r,e,use_cache=True)
    checked=compare_greedy_logits(r,e,outs[0],alt,audit,ref_logits,args.logit_tol)
    q['generation_crosscheck']=alt;q['singleton_raw_logit_audit']=checked
    q['singleton_control_pass']=checked['passed']
    if not checked['passed']:
     q['status']='batch_parity_failed';append(results,q)
     raise SystemExit('Actual raw-logit/greedy parity failed; preserve failure and use direct singleton')"""
assert old2 in s;s=s.replace(old2,new2)
p.with_name('run_exp3_query_padding_parity.py').write_text(s,encoding='utf8')

