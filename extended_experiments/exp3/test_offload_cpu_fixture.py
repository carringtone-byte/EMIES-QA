from pathlib import Path
import tempfile,json
import torch
from safetensors.torch import save_file
from transformers import AutoTokenizer,Qwen3Config,Qwen3ForCausalLM
from native_runner import NativeRunner
from batch_memo_generation import native_greedy_logits,compare_greedy_logits
from benchmark_native_offload import greedy_from_prefix,weight_cast_audit
root=Path(__file__).parent
tokenizer=Path.home()/'Documents/GitHub/research_workspace/research/qwen_scope_win/models/qwen3_17'
with tempfile.TemporaryDirectory(prefix='offload_plumbing_fixture_') as f:
 p=Path(f);t=AutoTokenizer.from_pretrained(tokenizer,local_files_only=True);t.save_pretrained(p)
 c=Qwen3Config(vocab_size=len(t),hidden_size=24,intermediate_size=48,num_hidden_layers=2,num_attention_heads=2,num_key_value_heads=1,head_dim=12,max_position_embeddings=1024,eos_token_id=t.eos_token_id,pad_token_id=t.eos_token_id)
 torch.manual_seed(4);m=Qwen3ForCausalLM(c);m.generation_config.eos_token_id=t.eos_token_id;m.save_pretrained(p);del m
 r=NativeRunner(p,'cpu','float32',2)
 e=r.prepare('Mahali: kituo. Daftari lina 98. Ni nambari gani imeandikwa katika daftari?','sw',['0','98','12'],'98')
 pr=r.causal_prefix(e);g,au,vis=greedy_from_prefix(r,e,pr);ref,lg=native_greedy_logits(r,e);z=compare_greedy_logits(r,e,g,ref,au,lg);assert z['passed']
 sc=r.score_from_prefix(e,*pr,());st,lp=r.capture_candidates(e);maxerr=max(abs(sc['lp'][v]-lp[v]) for v in lp);assert maxerr<.001
 # separate tiny cast audit known BF16→FP16 representability cases
 aa=p/'cast';aa.mkdir();save_file({'test':torch.tensor([1.,1e-10,100000.,-2.],dtype=torch.bfloat16)},aa/'model-test.safetensors')
 w=weight_cast_audit(aa);q=w['by_dtype']['torch.bfloat16'];assert q['new_fp16_zero']==1 and q['fp16_nonfinite']==1 and q['roundtrip_changed']==2
 out=dict(engineering_only=True,actual_GPU_offload_tested=False,greedy=g,raw_logit_control=z,complete_candidate_lp_max_abs=maxerr,known_cast_fixture=w)
 (root/'offload_cpu_fixture.json').write_text(json.dumps(out,indent=2),encoding='utf8');print(json.dumps(out))

