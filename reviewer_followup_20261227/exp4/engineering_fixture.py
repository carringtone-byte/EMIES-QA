"""Random initialized two-layer model, purely engineering test. No scientific outputs."""
from pathlib import Path
import os
import sys
import torch
from transformers import AutoTokenizer,Qwen3Config,Qwen3ForCausalLM
from prepare_pairs import render
from prospective_core import *
from run_exp4 import main
ROOT=Path(__file__).resolve().parent/'engineering_fixture'
ROOT.mkdir(exist_ok=True)
P=ROOT/'model'
if not P.exists():
    torch.set_num_threads(2)
    tok=AutoTokenizer.from_pretrained(Path.home()/'Documents/GitHub/research_workspace/research/qwen_scope_win/models/qwen3_17',local_files_only=True)
    tok.save_pretrained(P)
    config=Qwen3Config(vocab_size=len(tok),hidden_size=24,intermediate_size=48,num_hidden_layers=2,num_attention_heads=2,num_key_value_heads=1,head_dim=12,max_position_embeddings=1024,eos_token_id=tok.eos_token_id,pad_token_id=tok.eos_token_id)
    torch.manual_seed(3201)
    m=Qwen3ForCausalLM(config);m.generation_config.eos_token_id=tok.eos_token_id;m.save_pretrained(P)
    del m
else:tok=AutoTokenizer.from_pretrained(P,local_files_only=True)

def row(vals,task,cue):
    s0,s1,ledger,separate=vals
    evidence=f'The red meter read {s0}. The blue meter read {s1}. The ledger lists {ledger}. The tray has {separate} pieces.'
    question={'ledger':'What number is in the ledger?','official':'What is the official meter reading?','separate':'How many pieces are in the tray?'}[task]
    parts={'evidence':evidence,'rule':'For official reports use the red meter only.',
           'instruction':'Answer the requested field using the supplied record.',
           'cue':cue,'question':question,'format':'Write only a number.'}
    prompt='';spans={}
    for k,v in parts.items():
        if prompt:prompt+=' '
        start=len(prompt);prompt+=v;spans[k]=[start,len(prompt)]
    return {'prompt':prompt,'spans':spans,'key':str({'ledger':ledger,'official':s0,'separate':separate}[task])}

def case(fam,split):
    rvals=[24,31,52,68];dvals=[13,47,75,86]
    mention='The tray lists the spare count.'
    options=['The tray lists a separate fact.','The tray lists one other fact.','The tray lists some other item.']
    r={t:row(rvals,t,mention) for t in TASKS};c={t:row(dvals,t,mention) for t in TASKS}
    for x in options:
        d={t:row(dvals,t,x) for t in TASKS}
        zz={}
        for role,q in [('recipient',r),('donor',d),('control',c)]:
            zz[role]={}
            for t,p in q.items():
                text=render(tok,'qwen3',p['prompt'],'en');enc=tok(text,add_special_tokens=False,return_offsets_mapping=True)
                start=text.rfind(p['prompt'])
                zz[role][t]={'text':text,'ids':enc.input_ids,'offsets':enc.offset_mapping,'spans':{k:(start+a,start+b) for k,(a,b) in p['spans'].items()}}
        slots,why=candidate_slots(zz)
        if slots:break
    assert slots,why
    return {'id':'ENGINEERING:'+fam,'family':fam,'language':'en','split':split,'recipient':r,'donor':d,'control':c,'recipient_values':rvals,'donor_values':dvals,'within_family_order':0}
deck=ROOT/'synthetic_pair_deck.json'
json_dump(deck,[case('F00','development'),case('F01','heldout')])
print('ENGINEERING ONLY: random initialized model, synthetic one development pair and one heldout fixture; no new study inference.',flush=True)

