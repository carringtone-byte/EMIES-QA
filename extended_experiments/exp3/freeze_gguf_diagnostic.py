"""Freeze separate CPU GGUF mechanism diagnostic fixtures, no native HF claim."""
import json,hashlib,collections
from pathlib import Path
from tokenizers import Tokenizer
from audit_alignment_portable import prep
root=Path.home()/'Documents/GitHub/ACME-Paper-III/reviewer_followup_20261227'
out=root/'exp3'/'gguf_diag';out.mkdir(exist_ok=True)
tok=Path.home()/'Documents/GitHub/research_workspace/research/qwen_scope_win/models/qwen3_17/tokenizer.json'
t=Tokenizer.from_file(str(tok))
def read(p):return json.loads(p.read_text(encoding='utf8'))
def raw(p):return [json.loads(x) for x in p.read_text(encoding='utf8').splitlines() if x.strip()]
main=read(root/'exp1/Qwen3-4B.sw.deck.json');cross=read(root/'exp1/Qwen3-4B.sw.whitespace.deck.json')
mr=raw(root/'exp1/Qwen3-4B.sw.raw.jsonl');cr=raw(root/'exp1/Qwen3-4B.sw.whitespace.raw.jsonl')
def table(rows):
 by=collections.defaultdict(dict)
 for r in rows:by[r['id']][str(r['mode'])]=r
 return by
mr,cr=table(mr),table(cr)
by_main={x['id']:x for x in main};by_cross={x['id']:x for x in cross}
pairs=[];exclusions=[]
def pair(a,b,rr,kind):
 x,rx=prep(a,t);y,ry=prep(b,t);changed=[i for i,(u,v) in enumerate(zip(x.ids,y.ids)) if u!=v]
 eligible=len(x.ids)==len(y.ids) and rx==ry and set(changed)<=set(rx['cue'])
 id=f"{kind}_f{a['family']}_w{a['world']}"
 if not eligible:
  exclusions.append(dict(id=id,contrast=kind,a=a['id'],b=b['id'],lengths=[len(x.ids),len(y.ids)],regions_equal=rx==ry));return
 vals=a['source_values'];v=[vals['ledger'],vals['separate'],*vals['readings'],'0']
 assert a['key']==b['key'] and len(set(v))==5
 assert a['render_sha']==rr[a['id']]['greedy']['render_sha'] and b['render_sha']==rr[b['id']]['greedy']['render_sha']
 # diagnostic priority selected from E1 development outcomes; not heldout.
 pri=(kind=='mixed' and (a['family'],a['world']) in ((0,'01'),(1,'11'))) or \
  (kind=='balanced_s1' and (a['family'],a['world']) in ((0,'12'),(1,'01'),(2,'02'))) or \
  (kind=='balanced_s2' and (a['family'],a['world']) in ((0,'10'),(1,'11'),(2,'00')))
 pairs.append(dict(id=id,contrast=kind,priority=pri,language='sw',family=a['family'],world=a['world'],a_id=a['id'],b_id=b['id'],gold=a['key'],values=v,source_values=vals,a=a['rendered'],b=b['rendered'],a_sha=a['render_sha'],b_sha=b['render_sha'],token_ids_a=x.ids,token_ids_b=y.ids,regions={k:rx[k] for k in ('instruction','evidence','question','final','cue')},changed=changed,expected_a=rr[a['id']],expected_b=rr[b['id']]))
for a in main:
 if a['task']=='ledger' and a['arm']=='original_none':pair(a,by_main[a['id'].replace('original_none','original_mention')],mr,'mixed')
for a in cross:
 if a['task']=='ledger' and a['arm']=='neutral_paraphrase':pair(a,by_cross[a['id'].replace('neutral_paraphrase','original_mention')],cr,'balanced_s'+str(a['spaces']))
# First mixed f0/w01, clean single f1/w01 and clean double f1/w11 (actual E1 flips), other priority later.
order=['mixed_f0_w01','balanced_s1_f1_w01','balanced_s2_f1_w11']
pairs.sort(key=lambda x:(order.index(x['id']) if x['id'] in order else 9 if x['priority'] else 10,x['contrast'],x['family'],x['world']))
assert collections.Counter(x['contrast'] for x in pairs)=={'mixed':12,'balanced_s1':18,'balanced_s2':18}
d=dict(note="Separate quantized CPU GGUF diagnostic; original mixed and same-space neutral/mention strict alignment; priority enriched from E1 actual behavioral flips, not held-out; no HF native replication or gradient claim.",model_sha256="7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5",runtime_build="llama.cpp 12602 418fe97b5 CPU vs Vulkan E1",pairs=pairs,exclusions=exclusions,seeds=[17,29,43,71,101])
path=out/'frozen_quantized_pairs.json';path.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
print(collections.Counter(x['contrast'] for x in pairs),'priority',sum(x['priority'] for x in pairs),'excluded',len(exclusions),'sha',hashlib.sha256(path.read_bytes()).hexdigest());print('first',[(x['id'],x['gold'],x['expected_a']['greedy']['raw'],x['expected_b']['greedy']['raw']) for x in pairs[:3]])

