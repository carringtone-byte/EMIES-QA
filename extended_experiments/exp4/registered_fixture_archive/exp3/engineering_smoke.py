from pathlib import Path
import os,sys, json, tempfile, shutil,time
import torch
from transformers import Qwen3Config,Qwen3ForCausalLM,AutoTokenizer
from native_runner import NativeRunner
root=Path(__file__).parent
tokroot=Path.home()/'Documents/GitHub/research_workspace/research/qwen_scope_win/models/qwen3_17'
with tempfile.TemporaryDirectory(prefix='native_smoke_') as folder:
 p=Path(folder)
 t=AutoTokenizer.from_pretrained(tokroot,local_files_only=True)
 t.save_pretrained(p)
 c=Qwen3Config(vocab_size=len(t),hidden_size=24,intermediate_size=48,num_hidden_layers=2,num_attention_heads=2,num_key_value_heads=1,head_dim=12,max_position_embeddings=1024,eos_token_id=t.eos_token_id,pad_token_id=t.eos_token_id)
 torch.manual_seed(4);m=Qwen3ForCausalLM(c);m.generation_config.eos_token_id=t.eos_token_id;m.save_pretrained(p)
 del m
 r=NativeRunner(p,'cpu','float32',2,1,root/'smoke_states',True)
 a=r.prepare('Mahali: kituo. Daftari lina 98. Ni nambari gani imeandikwa katika daftari?', 'sw',['0','98','12'],'98',regions={'evidence':[0,28],'instruction':[28,32],'question':[32,70]})
 b=r.prepare('Mahali: kituo. Daftari lina 97. Ni nambari gani imeandikwa katika daftari?', 'sw',['0','98','12'],'98')
 assert a['n']==b['n']
 ca,la=r.capture_candidates(a);cb,lb=r.capture_candidates(b)
 ha=r.capture_prompt(a,0);hb=r.capture_prompt(b,0)
 e=r.evaluate(a,0,ca,h=ha)
 e0=r.score_dict(a,la)
 diff=abs(e['score']-e0)
 e2=r.evaluate(a,0,ca,full_source=cb)
 d2=abs(e2['score']-r.score_dict(b,lb))
 g=r.evaluate(a,0,ca,h=ha,grad=True)
 ranks=r.rank(a,b,1,ca,cb,r.capture_prompt(a,1),r.capture_prompt(b,1),nodes=1,k=3)
 manual=r.generate_many(a); memo=r.generate_many_memo(a); assert memo==manual; auto=r.generate(a); assert manual[0]['raw']==auto['raw'] and manual[0]['terminated']==auto['terminated']
 causal=r.causal_score(a,0,hb,mask=list(range(a['n'])),decode_seeds=(None,))
 direct=r.evaluate(a,0,ca,h=hb)
 causal_error=max(abs(causal['lp'][v]-direct['lp'][v]) for v in direct['lp']); assert causal_error<.001
 pa=r.causal_prefix(a);pb=r.causal_prefix(b);bat=r.causal_prefix_batch([a,b]); gbat=[r.generate_from_prefix_memo(e,*p) for e,p in zip((a,b),bat)]; indd=[r.generate_from_prefix_memo(e,*p) for e,p in zip((a,b),(pa,pb))]; assert gbat==indd; batch_err=max(float((p[0]-q[0]).abs().max()) for p,q in zip(bat,(pa,pb))); print('batched fixture max first-logit diff',batch_err,flush=True); kv=[]
 for cut in range(len(r.layers)):
  donor=r.capture_prompt(b,cut)
  ca_direct=r.causal_score(a,cut,donor,[*range(a['n'])],(None,))
  zz=r.score_from_prefix(a,*r.splice_full_prompt(pa,pb,cut),(None,))
  ee=max(abs(ca_direct['lp'][v]-zz['lp'][v]) for v in zz['lp']); assert ee<.001 and zz['generated']==ca_direct['generated'];kv.append(ee)
 from batch_hybrid_scores import score_hybrid_requests
 reqs=[(str(c)+str(j),e,*r.splice_full_prompt(p,q,c)) for c in range(len(r.layers)) for j,(e,p,q) in enumerate(((a,pa,pb),(b,pb,pa)))]
 mb=score_hybrid_requests(r,reqs,batch=3,generation_seeds=(None,17,29,43,71,101))
 seq={k:r.score_from_prefix(e,z,c,(None,17,29,43,71,101)) for k,e,z,c in reqs}
 mb_err=max(abs(mb[k]['lp'][v]-seq[k]['lp'][v]) for k in mb for v in mb[k]['lp']); assert mb_err<.001 and all(mb[k]['generated']==seq[k]['generated'] for k in mb); print('hybrid batch fixture LP error',mb_err,flush=True)
 mbpad=score_hybrid_requests(r,reqs,batch=3,generation_seeds=(None,17,29,43,71,101),query_pad=16); mp_err=max(abs(mbpad[k]['lp'][v]-seq[k]['lp'][v]) for k in mbpad for v in mbpad[k]['lp']); assert mp_err<.001 and all(mbpad[k]['generated']==seq[k]['generated'] for k in mbpad); print('hybrid padded batch LP error',mp_err,flush=True)
 from partial_suffix_prefix import capture_prefix_states,suffix_prefix
 pp1,hh1=capture_prefix_states(r,a);pp2,hh2=capture_prefix_states(r,b)
 pe=[]
 for k in range(len(r.layers)):
  changed=(hh1[k]!=hh2[k]).any(dim=-1).nonzero().flatten().tolist()
  mask=changed[:max(1,len(changed)//2)]
  zz,info=suffix_prefix(r,a,pp1,hh1[k],hh2[k],k,mask)
  sv=r.score_from_prefix(a,*zz,(None,))
  dv=r.causal_score(a,k,hh2[k],mask,(None,))
  zerr=max(abs(sv['lp'][v]-dv['lp'][v]) for v in sv['lp']);assert zerr<.001 and sv['generated']==dv['generated'];pe.append(zerr)
  z2,inf2=suffix_prefix(r,a,pp1,hh1[k],hh2[k],k,[])
  assert inf2['identity'] and z2[1] is pp1[1]
 print('partial native suffix prefix max LP err',max(pe),flush=True)
 from native_patch_recompute_control import patched_recompute_generate
 for c in range(len(r.layers)):
  control,_=patched_recompute_generate(r,a,c,hh2[c],list(range(a['n'])))
  assert control==seq[str(c)+'0']['generated'][0]
 print('direct patched no-cache greedies exact',flush=True)
 from shared_prefix_gradient_padded import verify_shared,shared_prefix_evaluate
 grad_audit=[]
 for c in range(len(r.layers)):
  for alpha in (0.,.25,1.):
   h=hh1[c].float()+alpha*(hh2[c].float()-hh1[c].float())
   ga=verify_shared(r,a,c,ca,h,score_tol=.001,grad_rtol=1e-4,query_pad=16)
   assert ga['pass'],ga;grad_audit.append(ga)
 print('shared padded gradient fixture max LP err',max(x['max_candidate_score_error'] for x in grad_audit),'max rel gradient',max(x['relative_gradient_error'] for x in grad_audit),flush=True)
 from batch_memo_generation import batch_memo_generate
 mm=batch_memo_generate(r,[a,b],bat,(None,17,29,43,71,101),batch=3); assert mm==indd; print('memo seed branch batch exact',flush=True)
 from batch_memo_generation import batch_recompute_generate,native_greedy_logits,compare_greedy_logits
 audit={};pad=batch_memo_generate(r,[a,b],bat,(None,17,29,43,71,101),batch=3,query_pad=16,audit=audit); assert pad==indd
 ref,raw_logits=native_greedy_logits(r,a)
 audit_result=compare_greedy_logits(r,a,pad[0][0],ref,audit,raw_logits);assert audit_result['passed']
 rec=batch_recompute_generate(r,[a,b],(None,17,29,43,71,101),batch=3);assert rec==indd
 print('padded query and full recompute exact sampled fixture',audit_result,flush=True)
 r.candidate_batch=3
 e_batch=r.prepare(a['body'],a['lang'],a['values'],a['gold']); st_batch,_=r.capture_candidates(e_batch,0)
 r.weighted_gradient=False; g_ind=r.evaluate(e_batch,0,st_batch,h=ha,grad=True)
 r.weighted_gradient=True; g_w=r.evaluate(e_batch,0,st_batch,h=ha,grad=True)
 werr=float((g_ind['grad']-g_w['grad']).abs().max()); print('WEIGHTED AUDIT',werr,float(g_ind['grad'].abs().max()),float(g_w['grad'].abs().max()),g_ind['score'],g_w['score'],flush=True); assert werr<1e-3
 out={'shared_padded_gradient_fixture':grad_audit,'patched_no_cache_greedy_exact':True,'hybrid_padded_candidate_lp_error':mp_err,'padded_query_native_greedy_audit':audit_result,'memo_seed_branch_batch_exact':True,'partial_suffix_prefix_errors':pe,'hybrid_batch_lp_error':mb_err,'weighted_gradient_error':werr,'kv_splice_errors':kv,'causal_error':causal_error,'causal_gen':causal['generated'],'manual_generation':manual,'auto_greedy':auto,'engineering_smoke_only':True,'identity_error':diff,'full_swap_error':d2,'gradient_shape':list(g['grad'].shape),'rank_masks':ranks['masks'],'generation':r.generate(a,seed=17),'counts':dict(r.counts)}
 print(json.dumps(out)); assert diff<.001 and d2<.001
 (root/'engineering_smoke.json').write_text(json.dumps(out,indent=2))




