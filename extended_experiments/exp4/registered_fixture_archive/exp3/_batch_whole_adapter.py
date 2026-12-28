from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\run_exp3_fast_whole.py')
s=p.read_text(encoding='utf8')
s=s.replace("from native_runner import NativeRunner,SEEDS","from native_runner import NativeRunner,SEEDS\nfrom batch_hybrid_scores import score_hybrid_requests")
s=s.replace("p.add_argument('--seeds',action='store_true'", "p.add_argument('--increment-batch',type=int,default=3);p.add_argument('--cut-chunk',type=int,default=3);p.add_argument('--seeds',action='store_true'")
start=s.index('   # Every full prompt swap at all layers')
end=s.index('  except Exception as ex:',start)
q='''   # Actual independent candidate minibatch control on this pair; fall back
   # to exact singleton continuation if BF16 batched kernels change results.
   effective=args.increment_batch
   if effective>1:
    ck=controls[len(controls)//2];tt=time.monotonic()
    control_requests=[('a',e1,*r.splice_full_prompt(p1,p2,ck)),('b',e2,*r.splice_full_prompt(p2,p1,ck))]
    bb=score_hybrid_requests(r,control_requests,effective,(None,))
    ss={k:r.score_from_prefix(e,z,c,(None,)) for k,e,z,c in control_requests}
    b_err=max(err(bb[k],ss[k]) for k in ss);g_ok=all(bb[k]['generated']==ss[k]['generated'] for k in ss)
    b_ok=b_err<=args.tol and g_ok
    append(results,dict(kind='kv_batch_control',id=id,cut=ck,status='measured' if b_ok else 'failed',max_candidate_lp_error=b_err,generated_exact=g_ok,batch=args.increment_batch,fallback_singleton=not b_ok,seconds=time.monotonic()-tt))
    if not b_ok:effective=1
   # Every full prompt swap at all layers, exact native future-token continuation.
   # Group several cuts to amortize actual model weight reads. Cache entries remain row-distinct.
   for j in range(0,len(pending),args.cut_chunk):
    chunk=pending[j:j+args.cut_chunk];t0=time.monotonic();req=[]
    for cut in chunk:
     sp1=r.splice_full_prompt(p1,p2,cut);sp2=r.splice_full_prompt(p2,p1,cut)
     assert all(sp1[1].layers[z] is (p1[1].layers[z] if z<cut else p2[1].layers[z]) for z in range(len(r.layers)))
     assert all(sp2[1].layers[z] is (p2[1].layers[z] if z<cut else p1[1].layers[z]) for z in range(len(r.layers)))
     req.extend([(f'{cut}:a',e1,*sp1),(f'{cut}:b',e2,*sp2)])
    modes=(None,)+SEEDS if args.seeds else (None,)
    ss=score_hybrid_requests(r,req,effective,modes) if effective>1 else {k:r.score_from_prefix(e,z,c,modes) for k,e,z,c in req}
    elapsed=time.monotonic()-t0
    for cut in chunk:
     q1=ss[f'{cut}:a'];q2=ss[f'{cut}:b']
     append(results,dict(kind='scan',id=id,cut=cut,region='whole',status='measured',method='native_KV_stitch_exact_full_prompt_equivalence',direct_controls_cuts=controls,mask=list(range(n)),endpoints=base,patched_scores=[q1['score'],q2['score']],effects=[q1['score']-base[0],q2['score']-base[1]],candidate_lp=[q1['lp'],q2['lp']],generated=[q1['generated'][0],q2['generated'][0]],seeded_generation=[q1['generated'],q2['generated']],increment_batch=effective,shared_chunk_cuts=chunk,shared_chunk_seconds=elapsed,seconds=elapsed/len(chunk),counts=dict(r.counts)))
'''
s=s[:start]+q+s[end:]
s=s.replace("implementation='native full prompt-state K/V stitch exact equivalence'","implementation='native full prompt-state K/V stitch exact equivalence with checked continuation minibatch'")
p.with_name('run_exp3_fast_whole_batched.py').write_text(s,encoding='utf8')
