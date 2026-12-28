from pathlib import Path
p=Path(__file__).with_name('run_exp3_12h_budget.py');s=p.read_text(encoding='utf8')
s=s.replace("lp=lp_error(a['lp'],b['lp']);margin=abs(a['score']-b['score']);gen=same_generation(a['generated'][0],b['generated'][0])","""# Compare like-for-like *direct teacher-forced* complete-answer scores.
        # FP16 memoized AR vs direct TF is separately gated on actual endpoints.
        # CPU BF16 is canonical HF generate + direct TF, never a claimed cached
        # AR score or cross-precision gradient equivalence.
        lp=lp_error(a['teacher_lp'],b['teacher_lp']);margin=abs(a['teacher_margin']-b['teacher_margin']);gen=same_generation(a['generated'][0],b['generated'][0])""")
s=s.replace("scope='Local BF16 CPU/FP16 dispatch endpoint numerical sentinel only; not activation or gradient equivalence.'","scope='Local BF16 CPU/FP16 dispatch endpoint numerical sentinel: canonical CPU HF greedy vs gated FP16 cached greedy, complete direct teacher-forced scores compared like-for-like, separate actual FP16 cached-AR vs direct-TF .06 gate. No CPU BF16 cached-AR claim or activation/gradient equivalence.'")
needle="""        clock.check('endpoint',10);t=time.monotonic();e=prep(r,rows[id]);pr=prefill(r,[e],clock)[0]
        q=joint_trie"""
rep="""        clock.check('endpoint',10);t=time.monotonic();e=prep(r,rows[id])
        if stage=='bf16_cpu':
            # Canonical independent native HF generate; no repeated manual BF16
            # cache continuation, which was pathologically slow on AVX2/CPU.
            # Direct teacher forcing is exact complete-answer probability; use
            # same direct-TF scoring for cross-precision comparison.
            clock.check('singleton',10);st=time.monotonic();g,raw=native_greedy_logits(r,e);clock.add('singleton',time.monotonic()-st)
            audit={tuple(g['ids'][:j]):z for j,z in enumerate(raw)}
            v=visible(r,e,{'valid_greedy_audit':audit})
            log(dest,dict(kind='sentinel_partial',stage=stage,id=id,status='generated_before_teacher_score',render_sha=e['prompt_sha'],tokens=e['n'],gold=e['gold'],generated=[g],valid_logit_path=v,seconds=time.monotonic()-t))
            lp=teacher(r,e,clock);margin=r.score_dict(e,lp)
            z=dict(kind='sentinel',stage=stage,id=id,status='measured' if all(math.isfinite(q) for q in lp.values()) else 'control_failed',render_sha=e['prompt_sha'],tokens=e['n'],gold=e['gold'],generated=[g],valid_logit_path=v,lp=lp,score=margin,teacher_lp=lp,teacher_margin=margin,greedy_path='canonical HF generate output_logits; exact native BF16 checkpoint',candidate_score_path='direct teacher-forced complete LP incl EOS; no cached BF16 AR comparison claimed',seconds=time.monotonic()-t)
            log(dest,z);clock.add('endpoint',z['seconds'])
            if z['status']!='measured':raise RuntimeError('non-finite BF16 endpoint score')
            continue
        pr=prefill(r,[e],clock)[0]
        q=joint_trie"""
assert needle in s;s=s.replace(needle,rep)
s=s.replace("singleton=chk,teacher_lp=lp,teacher_lp_error=err,seconds=", "singleton=chk,teacher_lp=lp,teacher_margin=r.score_dict(e,lp),teacher_lp_error=err,seconds=")
s=s.replace("r=NativeRunner(a.model,'cpu','bfloat16',a.threads,2);details=", "r=NativeRunner(a.model,'cpu','bfloat16',a.threads,5);details=")
# Put small RAM gate within each BF16 teacher pass; no GPU allocation there.
s=s.replace("        clock.check('teacher',1);t=time.monotonic()\n", "        clock.check('teacher',1);t=time.monotonic()\n        if r.dev.type=='cpu' and r.dtype=='bfloat16' and psutil.virtual_memory().available/GIB<1.5:raise RuntimeError('BF16 CPU RAM safety gate below 1.5 GiB during scoring')\n")
p.write_text(s,encoding='utf8')
