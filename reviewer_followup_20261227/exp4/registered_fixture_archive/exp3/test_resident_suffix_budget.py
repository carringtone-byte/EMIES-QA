"""Tiny random-weight resident suffix score and gradient fixture; no GPU."""
from pathlib import Path
import tempfile,json,torch
from transformers import AutoTokenizer,Qwen3Config,Qwen3ForCausalLM
from native_runner import NativeRunner
from resident_suffix_rank_budget import resident_suffix
from run_exp3_12h_budget import lp_error
base=Path(__file__).parent;tok=Path.home()/'Documents/GitHub/research_workspace/research/qwen_scope_win/models/qwen3_17'
with tempfile.TemporaryDirectory(prefix='budget_suffix_fixture_') as tmp:
 p=Path(tmp);t=AutoTokenizer.from_pretrained(tok,local_files_only=True);t.save_pretrained(p)
 c=Qwen3Config(vocab_size=len(t),hidden_size=24,intermediate_size=48,num_hidden_layers=2,num_attention_heads=2,num_key_value_heads=1,head_dim=12,max_position_embeddings=1024,eos_token_id=t.eos_token_id,pad_token_id=t.eos_token_id,tie_word_embeddings=True)
 torch.manual_seed(9);m=Qwen3ForCausalLM(c);m.generation_config.eos_token_id=t.eos_token_id;m.save_pretrained(p);del m
 r=NativeRunner(p,'cpu','float32',2,2)
 body='Mahali: kituo. Daftari lina 98. Ni nambari gani imeandikwa katika daftari?'
 e=r.prepare(body,'sw',['0','98','12'],'98');st,lp=r.capture_candidates(e,[1]);h=r.capture_prompt(e,cut=1);direct=r.evaluate(e,1,st,h=h,grad=True)
 q,detail=resident_suffix(p,1,device='cpu',dtype='float32',threads=2);f=q.prepare(body,'sw',['0','98','12'],'98');out=q.evaluate(f,1,st,h=h,grad=True)
 err=lp_error(direct['lp'],out['lp']);gg=float((direct['grad']-out['grad']).norm()/direct['grad'].norm().clamp_min(1e-12))
 assert err<.001 and gg<.001 and all(x.device.type=='meta' for x in q.layers[0].parameters())
 res=dict(engineering_only=True,actual_GPU_offload_tested=False,actual_checkpoint_tested=False,lp_error=err,relative_gradient_error=gg,detail=detail)
 (base/'resident_suffix_fixture_result.json').write_text(json.dumps(res,indent=2),encoding='utf8');print(json.dumps(res,indent=2))
