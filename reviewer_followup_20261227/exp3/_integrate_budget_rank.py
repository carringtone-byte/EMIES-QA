from pathlib import Path
p=Path(__file__).with_name('run_exp3_12h_budget.py')
s=p.read_text(encoding='utf-8-sig')
s=s.replace("script=digest(__file__),runner=digest(Path(__file__).with_name('native_runner.py')),versions=bo.versions()", "script=digest(__file__),runner=digest(Path(__file__).with_name('native_runner.py')),resident_rank_script=digest(Path(__file__).with_name('resident_suffix_rank_budget.py')),runtime_settings=dict(threads=a.threads,prefill_batch=a.prefill_batch,increment_batch=a.increment_batch,cap_gib=a.cap_gib),versions=bo.versions()")
s=s.replace("def parity(r,a,rows,by,gpu,clock):","""def gate_summary(records,rows):
    z=quant_gate(list(records.values()),rows)
    # Explicit denominators for the intentionally small fixed seed subset.
    z['seed_sample_worlds']=list(SAMPLE_WORLDS)
    z['seed_sample_counts']={}
    for arm in ARMS:
        q=[records[x['id']] for x in rows if x['arm']==arm and x['world'] in SAMPLE_WORLDS and x['id'] in records]
        z['seed_sample_counts'][arm]={str(seed):dict(n=sum(len(x['native'])>i for x in q),correct=sum(x['native'][i]['correct'] for x in q if len(x['native'])>i)) for i,seed in enumerate(SEEDS,1)}
    z['seed_scope']='Only one fixed world/family/arm (4 prompts/arm), not all 24 worlds per seed.'
    return z

def parity(r,a,rows,by,gpu,clock):""")
s=s.replace("quant_gate(list(latest(dest,'parity').values()),rows))","gate_summary(latest(dest,'parity'),rows))")
s=s.replace("return quant_gate(list(latest(dest,'parity').values()),rows)","return gate_summary(latest(dest,'parity'),rows)")
s=s.replace("        yield 'historical_mixed',by[f'sw:{f}:{w}:original_none:ledger'],by[f'sw:{f}:{w}:original_mention:ledger']\n        yield 'balanced_one_space',cmap[(f,w,'neutral_paraphrase',1)],cmap[(f,w,'original_mention',1)]", "        yield 'balanced_one_space',cmap[(f,w,'neutral_paraphrase',1)],cmap[(f,w,'original_mention',1)]\n        yield 'historical_mixed',by[f'sw:{f}:{w}:original_none:ledger'],by[f'sw:{f}:{w}:original_mention:ledger']")
s=s.replace("def patch_pair(r,a,pair_id,contrast,es,gate,clock):","def patch_pair(r,a,pair_id,contrast,es,gate,clock,cut_order=CUT_ORDER):")
s=s.replace("capture_prefix_states(r,e,CUT_ORDER)","capture_prefix_states(r,e,cut_order)").replace("capture_prefix_states(r,f,CUT_ORDER)","capture_prefix_states(r,f,cut_order)")
s=s.replace("    for cut in CUT_ORDER:\n", "    for cut in cut_order:\n")
# All full scans get greedy + 5 seeds at fixed cut=18; others greedy. Actual controls compare first (greedy).
s=s.replace("main=score_requests(r,[('full',u,direct)]+alt,clock,a)","main=score_requests(r,[('full',u,direct)]+alt,clock,a,(None,)+SEEDS if cut==18 else (None,))")
s=s.replace("    started=time.monotonic();pin=bo.verify_checkpoint(a.model)","""    if a.stage=='rank_fp16':
        from resident_suffix_rank_budget import run_rank
        try:run_rank(a,clock)
        except BudgetEnd as ex:log(d/'rank_fp16.jsonl',dict(kind='budget',stage=a.stage,id='end',status='time_budget_stop',reason=str(ex),remaining_seconds=clock.remaining()))
        return
    started=time.monotonic();pin=bo.verify_checkpoint(a.model)""")
old="""        # At limited time, first pair/cut set only; no post-outcome choice.
        for contrast,x,y in select_pairs(a,by):
            clock.check('patch_pair',30)
            pq,align=exact_pair(r,x,y);pair_id=x['id']+'::'+y['id']
            log(d/'patch_fp16.jsonl',dict(kind='pair_alignment',id=pair_id,stage=a.stage,contrast=contrast,status='eligible' if pq else 'excluded',alignment=align,diagnostic_only=not gate))
            if pq:patch_pair(r,a,pair_id,contrast,pq,gate,clock)"""
new="""        # Determine the first structurally aligned pair of each contrast before
        # observing any full-swap or gradient effect. Balanced contrast is a
        # post-hoc wording diagnostic; no principal clean lexical mechanism claim.
        selected={};cross_q={z['id']:z for z in load_rows(a.cross_raw) if z['mode']=='greedy'}
        for contrast,x,y in select_pairs(a,by):
            if contrast in selected:continue
            pq,align=exact_pair(r,x,y);pair_id=x['id']+'::'+y['id']
            diag=(not gate) or contrast!='historical_mixed'
            if contrast=='balanced_one_space':
                refs=[cross_q[z['id']] for z in (x,y)]
                assert all(k['render_sha']==z['render_sha'] for k,z in zip(refs,(x,y)))
                align['quant_greedy']=[dict(raw=k['raw'],ok=k['ok'],stop=k['stop']) for k in refs]
            log(d/'patch_fp16.jsonl',dict(kind='pair_alignment',id=pair_id,stage=a.stage,contrast=contrast,status='eligible' if pq else 'excluded',alignment=align,diagnostic_only=diag))
            if pq:selected[contrast]=(x,y,pq,pair_id,diag)
            if len(selected)==2:break
        # Fixed cut31 resident suffix rank payload before optional breadth.
        if 'balanced_one_space' in selected and clock.remaining()>900:
            from resident_suffix_rank_budget import prepare_rank_payload
            x,y,pq,pid,diag=selected['balanced_one_space']
            # Budget payload construction (full checkpoint forward, not suffix estimate).
            sub=Clock(min(clock.end,now()+min(1200,clock.remaining()*.30)));sub.times=clock.times
            try:prepare_rank_payload(r,a,(x,y),pq,pid,'balanced_one_space',diag,sub)
            except BudgetEnd as ex:log(d/'patch_fp16.jsonl',dict(kind='budget',id=pid,status='rank_payload_time_budget_stop',reason=str(ex)))
        # Balanced & historical coverage receive proportional wall-clock slices;
        # stop a long pair rather than use all time on one contrast.
        for i,contrast in enumerate(('balanced_one_space','historical_mixed')):
            if contrast not in selected:continue
            x,y,pq,pid,diag=selected[contrast]
            if clock.remaining()<=90:break
            end_i=clock.end if i else min(clock.end,now()+clock.remaining()*.50)
            sub=Clock(end_i);sub.times=clock.times
            try:patch_pair(r,a,pid,contrast,pq,not diag,sub)
            except BudgetEnd as ex:log(d/'patch_fp16.jsonl',dict(kind='budget',id=pid,contrast=contrast,status='pair_time_budget_stop',reason=str(ex),remaining_seconds=clock.remaining()))"""
assert old in s
s=s.replace(old,new)
s=s.replace("for stage,stage_end in [('bf16_cpu',min(end,now()+a.cpu_minutes*60)),('fp16_offload',end)]:", "reserve=min(a.rank_minutes*60,max(0,(end-now())*.22))\n    for stage,stage_end in [('bf16_cpu',min(end-reserve,now()+a.cpu_minutes*60)),('fp16_offload',end-reserve),('rank_fp16',end)]:")
s=s.replace("choices=['controller','bf16_cpu','fp16_offload']", "choices=['controller','bf16_cpu','fp16_offload','rank_fp16']")
s=s.replace("p.add_argument('--cpu-minutes',type=float,default=32);p.add_argument('--end-epoch'", "p.add_argument('--cpu-minutes',type=float,default=32);p.add_argument('--rank-minutes',type=float,default=35);p.add_argument('--end-epoch'")
# Fix comment and add explicit stage metadata.
s=s.replace("First mixed historical then same single-space neutral vs mention.", "First same single-space neutral vs mention, then mixed historical.")
p.write_text(s,encoding='utf8')
