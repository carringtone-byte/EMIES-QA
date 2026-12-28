from pathlib import Path
p=Path('budget_exp4.py')
s=p.read_text(encoding='utf-8-sig')
s=s.replace('E4-12H-EN-PILOT-v1','E4-12H-PROSPECTIVE-PILOT-v2')
s=s.replace("    deck=read_json(a.dataset)\n    if a.fixture:", "    deck=read_json(a.dataset)\n    lang=a.language\n    if a.fixture:\n        assert lang=='en'")
s=s.replace("        expected_dev=DEV;expected_test=TEST\n        pre=", "        expected_dev=DEV;expected_test=TEST\n        if lang=='sw':\n            assert a.owner_authorized_unvalidated_sw, 'SW owner approval does not mean human validation; explicit flag required'\n            # Fixed outcome-blind ordering: first two structurally eligible independent families in each split.\n            def first_aligned(ids,split):\n                return tuple(f for f in ids if any(z['language']=='sw' and z['family']==f and z['split']==split and z['within_family_order']==0 and z['tokenizer_preflight_eligible'] for z in deck))[:2]\n            expected_dev=first_aligned(DEV_IDS,'development');expected_test=first_aligned(HELDOUT_IDS,'heldout')\n            assert len(expected_dev)==len(expected_test)==2\n        pre=")
s=s.replace("x['language']=='en' and x['split']==split","x['language']==lang and x['split']==split")
s=s.replace("status='fixture_only' if a.fixture else 'prospective_EN_only_pilot_not_bilingual_confirmatory',","status='fixture_only' if a.fixture else ('prospective_SW_owner_authorized_unvalidated_pilot_not_bilingual_confirmatory' if lang=='sw' else 'prospective_EN_only_pilot_not_bilingual_confirmatory'),\n         language=lang,")
s=s.replace("seeds_on_family=SAMPLED_FAMILY,seeds=SEEDS","seeds_on_family=expected_test[0],seeds=SEEDS")
s=s.replace("review_scope='EN independently authored, source+neutral variants unreviewed as new-family bilingual material; no SW inference or human review claim',","review_scope=('SW draft inference explicitly owner-authorized at 23:41 EAT Dec 27; no actual linguistic validation or bilingual review claim' if lang=='sw' else 'EN independently authored, source+neutral variants unreviewed as new-family bilingual material; no SW inference or human review claim'),")
s=s.replace("r,l,R,[cut],'en'", "r,l,R,[cut],p['language']").replace("r,l,D,[cut],'en'", "r,l,D,[cut],p['language']").replace("sr,hr,hd,'en'", "sr,hr,hd,p['language']")
s=s.replace("if p['family']==SAMPLED_FAMILY else", "if p['family']==l['seed_family'] else")
s=s.replace("analysis_scope=L['status'])","analysis_scope=L['status'],seed_family=L['seeds_on_family'])")
s=s.replace("seed robustness only F01", "seed robustness only first registered heldout family")
s=s.replace("hard=dt.datetime.fromisoformat(a.hard_stop_utc.replace('Z','+00:00')).timestamp()", "fixed=dt.datetime.fromisoformat('2026-12-28T07:35:00+00:00').timestamp()\n    hard=min(fixed,dt.datetime.fromisoformat(a.hard_stop_utc.replace('Z','+00:00')).timestamp())")
s=s.replace("default='2026-12-28T08:25:00Z'", "default='2026-12-28T07:35:00Z'")
s=s.replace("q.add_argument('--fixture',action='store_true')", "q.add_argument('--fixture',action='store_true');q.add_argument('--language',choices=['en','sw'],default='en');q.add_argument('--owner-authorized-unvalidated-sw',action='store_true')")
# Extend runtime choice. Resident GPU suffix device map handles same dtype.
s=s.replace("if a.runtime=='offload16':", "if a.runtime in ('offload16','resident16'):")
s=s.replace("r,meta=C.call('load_offload',init_offload,L['model_path'],a.cap_gib,12.0,'float16',a.threads)", """if a.runtime=='resident16':
            r,meta=C.call('load_resident_suffix',init_resident,L['model_path'],a.threads)
            C.call('resident_sentinel_parity',resident_gate,r,Path(a.gate_json).parent,E3_DECK,C)
        else:r,meta=C.call('load_offload',init_offload,L['model_path'],a.cap_gib,12.0,'float16',a.threads)""")
s=s.replace("backend='direct';capture='shared'; dtype='float16'","backend='shared' if a.runtime=='resident16' else 'direct';capture='shared'; dtype='float16'")
s=s.replace("choices=['cpu32','cpu16','offload16','fixture']", "choices=['cpu32','cpu16','offload16','resident16','fixture']")
s=s.replace("lock=dict(model=L['model_label']", "lock=dict(resident_suffix=a.runtime=='resident16',model=L['model_label']")
# Runtime full-hook gradient parity gate in first development calibration, before using suffix shared.
needle="    # For shared suffix path, validate actual direct score and gradient at\n"
insert="""    if l.get('resident_suffix') and not getattr(r,'resident_verified',False):
        # Direct full native hook: weights at cut and later are resident;
        # compare against mathematically equivalent suffix replay at one
        # interior interpolation. Guard memory/OOM; do not claim validity if failed.
        h=(hr.float()+hd.float())/2
        try:
            r.fast=False
            direct=C.call(key+':resident_fullhook_gradient',r.evaluate,R,cut,sr,h=h,grad=True)
        finally:r.fast=True
        suffix=C.call(key+':resident_suffix_gradient',r.evaluate,R,cut,sr,h=h,grad=True)
        err=max(abs(direct['lp'][k]-suffix['lp'][k]) for k in direct['lp'])
        d=(direct['grad']-suffix['grad'])
        relative=float(d.norm()/direct['grad'].norm().clamp_min(1e-12))
        maxabs=float(d.abs().max())
        passed=err<=orig.tol(l) and (relative<=.01 or maxabs<=1e-5)
        C.event('resident_gradient_audit',pair=key,pass_control=passed,lp_error=err,relative_grad_error=relative,max_grad_abs_error=maxabs)
        if not passed:return dict(meta,status='resident_suffix_fullhook_gradient_parity_failed',lp_error=err,relative_grad_error=relative)
        r.resident_verified=True
"""
assert needle in s
s=s.replace(needle,insert+needle)
# helper loaded before init
needle='def init(root,L,a,C):'
insert="""E3_DECK=HERE.parent/'exp1'/'Qwen3-4B.sw.deck.json'

def init_resident(model_dir,threads):
    \"\"\"Native FP16, exact publisher weights; only prefix offloaded to CPU.
    Explicit late resident suffix avoids backward retaining temporarily
    dispatched linear weights. Must pass actual old endpoint and full-hook
    gradient parity before using manual suffix. No quantization.
    \"\"\"
    import torch
    from transformers import AutoModelForCausalLM,AutoTokenizer,AutoConfig
    from native_runner import NativeRunner,get_layers
    from collections import defaultdict
    torch.set_num_threads(threads)
    cfg=AutoConfig.from_pretrained(model_dir,local_files_only=True,trust_remote_code=False)
    assert cfg.model_type=='qwen3' and cfg.num_hidden_layers==36 and cfg.tie_word_embeddings
    cut=cfg.num_hidden_layers*3//4
    # Embedding and tied head on same device; final norm/rotary resident.
    dm={'model.embed_tokens':0,'model.norm':0,'model.rotary_emb':0,'lm_head':0}
    dm.update({f'model.layers.{j}':('cpu' if j<cut else 0) for j in range(cfg.num_hidden_layers)})
    r=NativeRunner.__new__(NativeRunner)
    r.t=AutoTokenizer.from_pretrained(model_dir,local_files_only=True,trust_remote_code=False)
    r.m=AutoModelForCausalLM.from_pretrained(model_dir,local_files_only=True,trust_remote_code=False,dtype=torch.float16,device_map=dm,
        low_cpu_mem_usage=True,offload_state_dict=False,offload_buffers=False,attn_implementation='eager').eval()
    r.m.requires_grad_(False)
    r.layers=get_layers(r.m);r.dev=torch.device('cuda:0')
    resident=[r.m.model.embed_tokens,r.m.model.norm,r.m.model.rotary_emb,r.m.lm_head,*list(r.layers[cut:])]
    assert all(p.device.type=='cuda' for ob in resident for p in ob.parameters())
    assert not getattr(r.m,'is_quantized',False)
    assert all(not hasattr(p,'quant_state') for p in r.m.parameters())
    ends=r.m.generation_config.eos_token_id;r.ends=sorted(set(ends if isinstance(ends,(list,tuple)) else [ends or r.t.eos_token_id]))
    r.counts=defaultdict(int);r.fast=True;r.model_dir=str(model_dir);r.dtype='float16';r.candidate_batch=1;r.activation_dir=None;r.checkpoint_grad=False;r.weighted_gradient=True;r.serial=0
    return r,{'hf_device_map':{k:str(v) for k,v in r.m.hf_device_map.items()},'resident_cut':cut,'execution':'FP16 resident late suffix; CPU-offloaded prefix','cuda_allocated_GiB':torch.cuda.memory_allocated()/2**30,'cuda_peak_GiB':torch.cuda.max_memory_allocated()/2**30,'quantized':False}

def resident_gate(r,gate_dir,deck_path,C):
    # Different device map from auto-offload. Compare same old CPU BF16
    # sentinel rows, all candidate + EOS probabilities, exact greedy IDs and
    # logits on actually generated grammar path, before any new-family inference.
    from benchmark_native_offload import greedy_from_prefix
    from run_exp3_optimized import prep
    ref={z['id']:z for z in read_jsonl(gate_dir/'bf16_cpu.jsonl') if z.get('kind')=='endpoint' and z.get('status')=='measured'}
    assert len(ref)>=2
    deck={z['id']:z for z in read_json(deck_path)}
    gate=read_json(gate_dir/'offload_comparison.json')
    tol=float(gate['valid_LP_and_candidate_tolerance_nats']);assert tol<=.06
    results=[]
    for id,z in sorted(ref.items()):
        e=prep(r,deck[id]);assert e['prompt_sha']==z['render_sha'] and e['n']==z['tokens']
        pr=C.call('resident_old_sentinel_prefill:'+id,r.causal_prefix,e)
        g,_,logs=C.call('resident_old_sentinel_greedy:'+id,greedy_from_prefix,r,e,pr)
        q=C.call('resident_old_sentinel_complete_score:'+id,r.score_from_prefix,e,*pr,())
        a={tuple(x['prefix']):x for x in z['valid_logit_path']};b={tuple(x['prefix']):x for x in logs}
        same=a.keys()==b.keys() and all(a[k]['valid_tokens']==b[k]['valid_tokens'] for k in a)
        lp=max((abs(u-v) for k in a.keys()&b.keys() for u,v in zip(a[k]['valid_logps'],b[k]['valid_logps'])),default=float('inf')) if same else float('inf')
        assert set(q['lp'])==set(z['candidate_lp'])
        ca=max(abs(q['lp'][k]-z['candidate_lp'][k]) for k in q['lp'])
        ma=abs(q['score']-z['complete_margin'])
        passed=same and lp<=tol and ca<=tol and ma<=2*tol and g['ids']==z['generated']['ids'] and g['terminated']==z['generated']['terminated']
        row=dict(id=id,passed=passed,max_valid_lp_error=lp,candidate_lp_error=ca,margin_error=ma,generated=g,candidate_lp=q['lp'],complete_margin=q['score'])
        C.event('resident_cpu_bf16_sentinel_check',**row);results.append(row)
    assert all(z['passed'] for z in results),'late-resident FP16 exact sentinel parity failed'
    return results

"""
assert needle in s
s=s.replace(needle,insert+needle)
p.write_text(s,encoding='utf-8')
