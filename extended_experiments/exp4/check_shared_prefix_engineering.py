"""Random weights engineering parity fixture for the shared-prefix gradient."""
from pathlib import Path
import sys,json,time
import torch
from transformers import AutoTokenizer,Cohere2Config,Cohere2ForCausalLM
from shared_prefix_gradient import *
ROOT=Path(__file__).parent
sys.path.insert(0,str(ROOT.parent/'exp3'))
from native_runner import NativeRunner
torch.set_num_threads(2)
qwen=ROOT/'engineering_fixture'/'model'
cohere=ROOT/'engineering_fixture'/'cohere_random'
if not cohere.exists():
    tok=AutoTokenizer.from_pretrained(qwen,local_files_only=True)
    tok.save_pretrained(cohere)
    c=Cohere2Config(vocab_size=len(tok),hidden_size=24,intermediate_size=48,num_hidden_layers=3,
       num_attention_heads=2,num_key_value_heads=1,head_dim=12,max_position_embeddings=1024,
       sliding_window=512,layer_types=['sliding_attention','full_attention','sliding_attention'],
       eos_token_id=tok.eos_token_id,pad_token_id=tok.eos_token_id)
    torch.manual_seed(312);m=Cohere2ForCausalLM(c);m.generation_config.eos_token_id=tok.eos_token_id;m.save_pretrained(cohere);del m
results=[]
for name,path in [('qwen3_random',qwen),('cohere2_random',cohere)]:
    r=NativeRunner(path,'cpu','float32',2,1)
    body='A meter reads 24, the ledger has 35, and the spare count is 76. What does the ledger say? Write one number.'
    donor=body.replace('24','12').replace('35','68').replace('76','45')
    values=['0','24','35','76','12','68','45']
    e=r.prepare(body,'en',values,'35');d=r.prepare(donor,'en',values,'35')
    assert e['n']==d['n']
    cuts=list(range(len(r.layers)))
    cs,lp=r.capture_candidates(e,cuts);hs=r.capture_prompt(e,cuts);ds=r.capture_prompt(d,cuts)
    for cut in cuts:
        for alpha in (0.,.25,1.):
            h=hs[cut].float()+alpha*(ds[cut].float()-hs[cut].float())
            z=verify_shared(r,e,cut,cs,h)
            z.update({'model':name,'cut':cut,'alpha':alpha,'engineering_only':True});print(z,flush=True);assert z['pass'];results.append(z)
        base=shared_prefix_evaluate(r,e,cut,cs,ds[cut],mask=[e['n']-2])
        direct=r.evaluate(e,cut,cs,h=ds[cut],mask=[e['n']-2])
        err=max(abs(base['lp'][k]-direct['lp'][k]) for k in direct['lp'])
        assert err<.002,err
        results.append({'model':name,'cut':cut,'partial_mask_lp_error':err,'engineering_only':True})
    del r
(ROOT/'engineering_fixture'/'shared_prefix_parity.json').write_text(json.dumps(results,indent=2))
print('Shared-prefix engineering parity:',len(results),'records, all passed.')

