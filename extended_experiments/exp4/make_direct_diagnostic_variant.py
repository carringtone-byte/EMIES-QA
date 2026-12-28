from pathlib import Path
import json,hashlib,shutil
p=Path('.')
source=(p/'budget_exp4.py').read_text(encoding='utf8')
# Keep registration, selected prompts, frozen decision rules, thresholds and dev/holdout isolated.
start=source.index('        assert a.gate_json,')
end=source.index('        # Accelerate-dispatched manual suffix',start)
replacement="""        # A separate within-FP16 diagnostic. Original E3 cross-precision
        # and cached/TF score gates failed; neither is declared passed.
        assert a.runtime=='resident16' and not a.gate_json
        assert free>=9.0
        assert torch.cuda.mem_get_info()[0]/2**30>=max(4.5,a.cap_gib+1.0)
        failure=HERE.parent/'exp3'/'native_12h_budget_retry'/'fp16_offload.jsonl'
        assert any(z.get('kind')=='sentinel' and z.get('status')=='control_failed' for z in read_jsonl(failure))
        C.event('prior_failed_runtime_gate',sha256=streaming_sha(failure),scope='DIAGNOSTIC ONLY: no BF16 or cached / TF score equivalence claim')
        r,meta=C.call('load_resident_suffix',init_resident,L['model_path'],a.threads)
        r.candidate_batch=a.candidate_batch
        from run_exp3_optimized import prep
        from native_runner import SEEDS
        from batch_memo_generation import native_greedy_logits
        old={z['id']:z for z in read_json(E3_DECK)}
        for id in ('sw:0:01:original_none:ledger','sw:0:01:original_mention:ledger'):
            e=prep(r,old[id])
            g,_=C.call('old_direct_generation:'+id,native_greedy_logits,r,e)
            memo=C.call('old_cached_generation:'+id,r.generate_many_memo,e,seeds=(None,))[0]
            _,l0=C.call('old_direct_teacher:'+id,r.capture_candidates,e,[])
            _,l1=C.call('old_direct_teacher_repeat:'+id,r.capture_candidates,e,[])
            difer=max(abs(l0[k]-l1[k]) for k in l0)
            ok=g['ids']==memo['ids'] and difer<=.06
            C.event('diagnostic_old_within_runtime_gate',id=id,passed=ok,lp_repeat_error=difer,direct_teacher_lp=l0,repeat_teacher_lp=l1,direct=g,cached=memo)
            assert ok,'same-runtime diagnostic repeat/greedy control failed'
"""
source=source[:start]+replacement+source[end:]
source=source.replace("C.event('offload_config',gate_sha256=streaming_sha(a.gate_json),meta=meta)","C.event('offload_config',gate_sha256=None,meta=meta,diagnostic_only=True)")
source=source.replace("analysis_scope=L['status']","analysis_scope='FP16_WITHIN_RUNTIME_DIAGNOSTIC_ONLY; '+L['status']")
# independent protocol locked prior to opening any E4 outcomes
(p/'budget_exp4_direct_diagnostic.py').write_text(source,encoding='utf8')
for lang in ('EN','SW'):
    old=p/f'Qwen4_{lang}_12h_pilot_v5'
    new=p/f'Qwen4_{lang}_12h_direct_diagnostic'
    new.mkdir(exist_ok=False)
    for name in ('LOCK.json','development.json','heldout.json'):
        shutil.copyfile(old/name,new/name)
    # Additional scope certificate does not alter frozen registration itself.
    cert={'status':'FP16_WITHIN_RUNTIME_DIAGNOSTIC_ONLY','original_registered_lock_sha256':hashlib.sha256((new/'LOCK.json').read_bytes()).hexdigest(),'script_sha256':hashlib.sha256((p/'budget_exp4_direct_diagnostic.py').read_bytes()).hexdigest(),'reason':'E3 numerical AR-v-TF failure .192858 nats > .06 and cross precision not established; no relaxed numerical claims. Independent same-runtime duplicate TF / exact generation sentinel, all original dev/heldout method controls required. No E4 outcomes accessed.'}
    (new/'DIAGNOSTIC_PROTOCOL.json').write_text(json.dumps(cert,indent=2),encoding='utf8')

