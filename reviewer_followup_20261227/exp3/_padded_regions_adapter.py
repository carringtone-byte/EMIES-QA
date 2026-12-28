from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\run_exp3_fast_regions.py')
s=p.read_text(encoding='utf8')
s=s.replace("from partial_suffix_prefix import capture_prefix_states,suffix_prefix","from partial_suffix_prefix import capture_prefix_states,suffix_prefix\nfrom native_patch_recompute_control import patched_recompute_generate\nfrom run_exp3_fast_whole_padded import cache_verify")
s=s.replace("p.add_argument('--increment-batch',type=int,default=3)","p.add_argument('--increment-batch',type=int,default=3);p.add_argument('--query-pad',type=int,default=16)")
s=s.replace("deck=json.loads(Path(args.deck).read_text(encoding='utf8'));by={x['id']:x for x in deck}","deck=json.loads(Path(args.deck).read_text(encoding='utf8'));by={x['id']:x for x in deck}\n if args.query_pad>1:assert any(x.get('kind')=='parity' and x.get('status')=='measured' and x.get('query_pad')==args.query_pad and (x.get('singleton_raw_logit_audit') or {}).get('passed') for x in past),'actual query-pad singleton raw-logit gate must pass first'")
s=s.replace("implementation='exact partial prompt-state cached lower KV + native upper suffix recompute; measured zero-delta identity certificates'","implementation='exact upper suffix partial-prompt replay, padded-query native candidates, direct prehook cache and no-cache greedy controls; measured identity certificates'")
s=s.replace("base1=r.score_from_prefix(e1,*pp1,(None,));base2=r.score_from_prefix(e2,*pp2,(None,));base=[base1['score'],base2['score']]","baseq=score_hybrid_requests(r,[('a',e1,*pp1),('b',e2,*pp2)],args.increment_batch,(None,),args.query_pad);base1=baseq['a'];base2=baseq['b'];base=[base1['score'],base2['score']]")
start=s.index('     h1=r.load_state(hs1[cut]).cpu();h2=r.load_state(hs2[cut]).cpu()')
end=s.index('    if failed:continue',start)
new='''     h1=r.load_state(hs1[cut]).cpu();h2=r.load_state(hs2[cut]).cpu()
     mask=e1['regions']['instruction'];t0=time.monotonic();req=[];direct=[];kvs=[]
     for j,(e,pp,hs,hd) in enumerate(((e1,pp1,h1,h2),(e2,pp2,h2,h1))):
      cp,info=suffix_prefix(r,e,pp,hs,hd,cut,mask);req.append((str(j),e,*cp))
      direct_pref=r.causal_prefix(e,cut,hd,mask);kv=cache_verify(cp,direct_pref);kvs.append(kv)
      direct.append((str(j),e,*direct_pref))
     native=score_hybrid_requests(r,req,batch,(None,),args.query_pad)
     control=score_hybrid_requests(r,direct,batch,(None,),args.query_pad)
     ce=max(err(native[str(j)],control[str(j)]) for j in range(2));cg=all(native[str(j)]['generated']==control[str(j)]['generated'] for j in range(2))
     recompute=None
     if cut==sent[len(sent)//2]:
      recompute=[patched_recompute_generate(r,e,cut,hd,mask)[0] for e,hd in ((e1,h2),(e2,h1))]
      cg=cg and all(native[str(j)]['generated'][0]==recompute[j] for j in range(2))
     ok=ce<=args.tol and cg;failed=failed or not ok
     append(results,dict(kind='regional_controls',id=id,cut=cut,region='instruction',status='measured' if ok else 'failed',partial_suffix_lp_error=ce,generated_exact=cg,cache_errors=kvs,direct_no_cache_generated=recompute,increment_batch=batch,query_pad=args.query_pad,seconds=time.monotonic()-t0))
     if not ok:break
'''
s=s[:start]+new+s[end:]
s=s.replace("ss=score_hybrid_requests(r,req,batch,(None,)) if batch>1 else {k:r.score_from_prefix(e,z,c,(None,)) for k,e,z,c in req};qq.update(ss)","ss=score_hybrid_requests(r,req,batch,(None,),args.query_pad);qq.update(ss)")
s=s.replace("increment_batch=batch,seconds=elapsed","increment_batch=batch,query_pad=args.query_pad,seconds=elapsed")
p.with_name('run_exp3_fast_regions_padded.py').write_text(s,encoding='utf8')

