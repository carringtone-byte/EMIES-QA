"""Tiny random-weight engineering fixture; NOT study inference or actual GPU offload."""
from pathlib import Path
import tempfile,time,json,torch
from transformers import AutoTokenizer,Qwen3Config,Qwen3ForCausalLM
from native_runner import NativeRunner,SEEDS
from run_exp3_12h_budget import joint_trie,Clock,teacher,lp_error,cross_gate,cache_equal
from batch_memo_generation import native_greedy_logits,compare_greedy_logits
from partial_suffix_prefix import capture_prefix_states
p0=Path(__file__).parent
tok=Path.home()/'Documents/GitHub/research_workspace/research/qwen_scope_win/models/qwen3_17'
with tempfile.TemporaryDirectory(prefix='E3_budget_fixture_') as tmp:
    p=Path(tmp);t=AutoTokenizer.from_pretrained(tok,local_files_only=True);t.save_pretrained(p)
    c=Qwen3Config(vocab_size=len(t),hidden_size=24,intermediate_size=48,num_hidden_layers=2,num_attention_heads=2,num_key_value_heads=1,head_dim=12,max_position_embeddings=1024,eos_token_id=t.eos_token_id,pad_token_id=t.eos_token_id)
    torch.manual_seed(11);m=Qwen3ForCausalLM(c);m.generation_config.eos_token_id=t.eos_token_id;m.save_pretrained(p);del m
    r=NativeRunner(p,'cpu','float32',2,2)
    base='Mahali: kituo. Daftari lina 98. Kipima 91. Ni nambari gani imeandikwa katika daftari?'
    other='Mahali: kituo. Daftari lina 98. Kipima 90. Ni nambari gani imeandikwa katika daftari?'
    e,f=[r.prepare(b,'sw',['0','98','91','99'],'98') for b in (base,other)];assert e['n']==f['n']
    pr=r.causal_prefix_batch([e,f]);clk=Clock(time.time()+180)
    zz=joint_trie(r,[('A',e,pr[0],(None,)+SEEDS,True),('B',f,pr[1],(None,)+SEEDS,True)],3,clk)
    errs=[];checks=[];gen=[]
    for k,q,u in zip(('A','B'),pr,(e,f)):
        got=zz[k];ref=r.score_from_prefix(u,*q,());tf=teacher(r,u,clk);old=r.generate_from_prefix_memo(u,*q,seeds=(None,)+SEEDS)
        err=dict(old=lp_error(got['lp'],ref['lp']),teacher=lp_error(got['lp'],tf));assert max(err.values())<.001
        same=got['generated']==old;assert same;gen.append(same)
        g,lg=native_greedy_logits(r,u);ck=compare_greedy_logits(r,u,got['generated'][0],g,got['valid_greedy_audit'],lg);assert ck['passed'];checks.append(ck);errs.append(err)
    pa,ha=capture_prefix_states(r,e,[0,1]);pb,hb=capture_prefix_states(r,f,[0,1])
    cuts=[]
    for cut in [0,1]:
        own=r.causal_prefix(e,cut,ha[cut],list(range(e['n'])));empty=r.causal_prefix(e,cut,hb[cut],[]);don=r.causal_prefix(e,cut,hb[cut],list(range(e['n'])));sp=r.splice_full_prompt(pa,pb,cut)
        qi=joint_trie(r,[('own',e,own,(None,),True),('empty',e,empty,(None,),True),('don',e,don,(None,),True),('sp',e,sp,(None,),True)],2,clk)
        lp=teacher(r,e,clk,cut,hb[cut],list(range(e['n'])));err=lp_error(qi['don']['lp'],lp)
        assert lp_error(qi['own']['lp'],zz['A']['lp'])<.001 and lp_error(qi['empty']['lp'],zz['A']['lp'])<.001 and lp_error(qi['don']['lp'],qi['sp']['lp'])<.001 and err<.001
        cuts.append(dict(cut=cut,prompt_patch_lp_error=err,identity=cache_equal(pa,own),empty=cache_equal(pa,empty),stitch=cache_equal(sp,don)))
    out=dict(engineering_only=True,actual_checkpoint_tested=False,actual_GPU_offload_tested=False,errors=errs,seed_exact=gen,raw_logit_controls=checks,reciprocal_plumbing_cuts=cuts)
    (p0/'budget_fixture_result.json').write_text(json.dumps(out,indent=2),encoding='utf8');print(json.dumps(out,indent=2))
