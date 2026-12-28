"""Actual official tokenizer/deck structural audit only; no model loading."""
import json, types,argparse
from pathlib import Path
import torch
from transformers import AutoTokenizer
from native_runner import NativeRunner
from run_exp3_12h_budget import rows_deck,select_pairs,exact_pair,SAMPLE_WORLDS,CUT_ORDER
P=Path(__file__).parent;root=r'D:\ACME_Paper_III_Panel_Weights\qwen3_4b_native_verified'
a=types.SimpleNamespace(deck=P/'../exp1/Qwen3-4B.sw.deck.json',cross_deck=P/'../exp1/Qwen3-4B.sw.whitespace.deck.json')
r=NativeRunner.__new__(NativeRunner);r.t=AutoTokenizer.from_pretrained(root,local_files_only=True,trust_remote_code=False);r.m=types.SimpleNamespace(config=types.SimpleNamespace(model_type='qwen3'));r.dev=torch.device('cpu');r.candidate_batch=2;gc=json.loads((Path(root)/'generation_config.json').read_text(encoding='utf8'));e=gc['eos_token_id'];r.ends=sorted(e if isinstance(e,list) else [e])
rows,by=rows_deck(a);out=[]
for contrast,x,y in select_pairs(a,by):
 q,align=exact_pair(r,x,y);out.append(dict(contrast=contrast,a=x['id'],b=y['id'],**align))
summary=dict(inference=False,actual_official_tokenizer=True,original_endpoints=len(rows),fixed_seed_sample=[x['id'] for x in rows if x['world'] in SAMPLE_WORLDS],pair_order=out,cut_order=list(CUT_ORDER))
assert len(summary['fixed_seed_sample'])==8 and len(set(CUT_ORDER))==36
assert all(x['strict'] for x in out[:2]),out[:2]
(P/'budget_alignment_audit.json').write_text(json.dumps(summary,indent=2),encoding='utf8');print(json.dumps({**summary,'pair_order':[dict(contrast=x['contrast'],a=x['a'],b=x['b'],strict=x['strict'],length=x.get('length')) for x in out]},indent=2))
