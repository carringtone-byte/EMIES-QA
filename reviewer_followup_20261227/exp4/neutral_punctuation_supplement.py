"""Output-blind tokenization-only punctuation supplement; DRAFT, no inference."""
from pathlib import Path
import sys,json,re,csv
from tokenizers import Tokenizer
from jinja2 import Environment
from prospective_core import *
ROOT=Path(__file__).parent
sys.path.insert(0,str(ROOT.parent/'exp2'))
from generate import DOCS,EX,PREFIX
MODELS=[
 ('Qwen3 tokenizer proxy',ROOT/'Qwen3_17_extended_PROXY',Path.home()/'Documents/GitHub/research_workspace/research/qwen_scope_win/models/qwen3_17','qwen3'),
 ('Tiny Aya tokenizer',ROOT/'Aya_extended_preflight',Path.home()/'Documents/ACME_Q2_Replication/models/tiny-aya-global','cohere2')]

def replace(row,cue):
    parts=dict(row['parts']);parts['cue']=cue
    lo,hi=row['spans']['cue'];size=len(cue)-(hi-lo)
    s=row['prompt'][:lo]+cue+row['prompt'][hi:]
    spans={}
    for k,(a,b) in row['spans'].items():
        spans[k]=[lo,lo+len(cue)] if k=='cue' else ([a+size,b+size] if a>=hi else [a,b])
    return {**row,'parts':parts,'prompt':s,'spans':spans}

def variants(cue,doc):
    options=[]
    # Only punctuation of introductory locative, and simple neutral synonyms/adverbs.
    for prep in ('Kwenye','Katika'):
        if cue.startswith(f'{prep} {doc}, '):
            options.append(cue.replace(f'{prep} {doc}, ',f'{prep} {doc} ',1))
        if cue.startswith(f'{prep} {doc} '):
            options.append(cue.replace(f'{prep} {doc} ',f'{prep} {doc}, ',1))
    # Interchange locative preposition, preserving neutral assertion.
    if cue.startswith('Kwenye '):options.append('Katika '+cue[len('Kwenye '):])
    if cue.startswith('Katika '):options.append('Kwenye '+cue[len('Katika '):])
    if ' pia' in cue:options.append(cue.replace(' pia','',1))
    elif cue.endswith('.'):options.append(cue[:-1]+' pia.')
    if ' humo' in cue:options.append(cue.replace(' humo','',1))
    elif cue.endswith('.'):options.append(cue[:-1]+' humo.')
    if ' hapa' in cue:options.append(cue.replace(' hapa','',1))
    if ' tofauti' in cue:options.append(cue.replace(' tofauti','',1))
    if cue.startswith('Taarifa nyingine, tofauti na hizo, '):options.append(cue.replace(', tofauti na hizo,',' tofauti na hizo',1))
    # One further punctuation pass on single neutral synonyms, no arbitrary pads.
    for x in list(options):
        for prep in ('Kwenye','Katika'):
            if x.startswith(f'{prep} {doc}, '):options.append(x.replace(f'{prep} {doc}, ',f'{prep} {doc} ',1))
            if x.startswith(f'{prep} {doc} '):options.append(x.replace(f'{prep} {doc} ',f'{prep} {doc}, ',1))
    return tuple(dict.fromkeys(options))

out=[]
for label,folder,model,typ in MODELS:
    tok=Tokenizer.from_file(str(model/'tokenizer.json'))
    if typ=='cohere2':
        cfg=json.load(open(model/'tokenizer_config.json',encoding='utf8'))
        template=Environment(extensions=['jinja2.ext.loopcontrols'],trim_blocks=True,lstrip_blocks=True).from_string(cfg['chat_template'][0]['template'])
        bos=cfg.get('bos_token')
        if isinstance(bos,dict):bos=bos['content']
    def render(row):
        lang=row['language'];body=EX[lang]+row['prompt']
        if typ=='qwen3':
            s='<|im_start|>user\n'+body+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'
        else:s=template.render(bos_token=bos,messages=[{'role':'user','content':body}],add_generation_prompt=True)
        s+=PREFIX[lang]
        enc=tok.encode(s,add_special_tokens=False);start=s.rfind(row['prompt'])
        assert start>=0
        return {'text':s,'ids':enc.ids,'offsets':enc.offsets,'spans':{k:(start+a,start+b) for k,(a,b) in row['spans'].items()}}
    pairs=json.load(open(folder/'pair_deck.json',encoding='utf8')); A={x['id']:x for x in json.load(open(folder/'alignment_attempts.json',encoding='utf8'))}
    for p in pairs:
        if p['language']!='sw' or p['within_family_order']!=0 or p['tokenizer_preflight_eligible']:continue
        arr=A[p['id']]['attempts'];n=arr[0]['lengths']['recipient']['ledger']
        R={t:render(p['recipient'][t]) for t in TASKS};C={t:render(p['control'][t]) for t in TASKS}
        assert len(R['ledger']['ids'])==n,(label,p['id'],len(R['ledger']['ids']),n)
        doc=DOCS[int(p['family'][1:])][1];matched=None
        for x in sorted(arr,key=lambda q:abs(q['lengths']['donor']['ledger']-n)):
            if abs(x['lengths']['donor']['ledger']-n)>3:continue
            for y in variants(x['cue'],doc):
                if y in {a['cue'] for a in arr}:continue
                D={t:render(replace(p['donor'][t],y)) for t in TASKS}
                slots,why=candidate_slots({'recipient':R,'control':C,'donor':D})
                if slots:
                    matched={'model':label,'family':p['family'],'language':'sw','pair_id':p['id'],'candidate':y,'source_neutral_candidate':x['cue'],'matching':'strict','slots':len(set(slots.values()))}
                    break
            if matched:break
        out.append(matched or {'model':label,'family':p['family'],'language':'sw','pair_id':p['id'],'candidate':None,'matching':'unresolved'})
        print(out[-1],flush=True)
json_dump(ROOT/'punctuation_supplement_DRAFT.json',out)

