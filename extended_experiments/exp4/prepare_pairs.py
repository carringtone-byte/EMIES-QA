"""Tokenizer-only prospective pair assembly; no model weights, logits or outputs.
Uses the independent exp2 review deck, recipient/donor values and neutral choices.
Data remains draft until real human review of exact source/alternates.
"""
from prospective_core import *
import argparse
import functools
import re
from pathlib import Path
from transformers import AutoTokenizer, AutoConfig

EX={'en':'Example 1. Gauge A showed 21. Gauge B showed 57. What did gauge A show? Answer: 21.\nExample 2. The official weight is unknown. What is the official weight? Answer: 0.\nNow answer the following question:\n','sw':'Mfano 1. Kipima A kilionyesha 21. Kipima B kilionyesha 57. Kipima A kilionyesha nini? Jibu: 21.\nMfano 2. Uzito rasmi haujulikani. Uzito rasmi ni upi? Jibu: 0.\nSasa jibu swali lifuatalo:\n'}

def render(tok,model_type,body,lang):
    body=EX[lang]+body
    if model_type=='qwen3':
        q='<|im_start|>user\n'+body+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'
    elif tok.chat_template:
        q=tok.apply_chat_template([{'role':'user','content':body}],tokenize=False,add_generation_prompt=True,enable_thinking=False)
        if q.endswith('<think>\n'):q+='\n</think>\n\n'
    else:q=body+'\n'
    return q+('Jibu: ' if lang=='sw' else 'Answer: ')

def replace_cue(row,cue):
    parts=dict(row['parts']);parts['cue']=cue
    prompt='';spans={}
    for key,value in parts.items():
        if prompt:prompt+=' '
        start=len(prompt);prompt+=value;spans[key]=[start,len(prompt)]
    return {**row,'prompt':prompt,'parts':parts,'spans':spans,'neutral_cue_changed':cue!=row['parts']['cue'],'source_prompt_sha256':sha(row['prompt'])}

def choose_pairs(src,model_path,out,languages,extended=False,alignment_supplement=None):
    src=Path(src);out=Path(out);out.mkdir(parents=True,exist_ok=True)
    basefile=src/'draft_deck.jsonl';donorfile=src/'donor_deck.jsonl';neutralfile=src/'neutral_candidates.jsonl'
    rows={z['id']:z for z in read_jsonl(basefile)+read_jsonl(donorfile)}
    neutrals={z['id']:z['choices'] for z in read_jsonl(neutralfile)}
    extfile=src/'neutral_extended_candidates.jsonl'
    ext={z['id']:z['choices'] for z in read_jsonl(extfile)} if extended else {}
    tok=AutoTokenizer.from_pretrained(model_path,local_files_only=True,trust_remote_code=False,use_fast=True)
    typ=AutoConfig.from_pretrained(model_path,local_files_only=True,trust_remote_code=False).model_type
    assert tok.is_fast, 'Fast tokenizer offsets required'
    supplement={}
    if alignment_supplement:
        label='Qwen3 tokenizer proxy' if typ=='qwen3' else ('Tiny Aya tokenizer' if typ=='cohere2' else None)
        if label is None:raise ValueError('No punctuation supplement for this model type')
        supplement={z['pair_id']:z for z in read_json(alignment_supplement) if z['model']==label and z['matching']=='strict' and z['candidate']}
    @functools.lru_cache(maxsize=4096)
    def encode(body,lang):
        s=render(tok,typ,body,lang);z=tok(s,add_special_tokens=False,return_offsets_mapping=True)
        return s,tuple(z.input_ids),tuple(z.offset_mapping)
    def rendered(row):
        s,ids,off=encode(row['prompt'],row['language']);start=s.rfind(row['prompt']);assert start>=0
        spans={k:(start+a,start+b) for k,(a,b) in row['spans'].items()}
        return {'text':s,'ids':ids,'offsets':off,'spans':spans}
    def get_set(lang,family,world,arm,side):
        extra=':donor' if side==1 else ''
        return {task:rows[f'{lang}:{family}:{world}:0:{arm}:{task}{extra}'] for task in TASKS}
    choices_log=[];pairdeck=[]
    for lang in languages:
        for i in range(20):
            fam=f'F{i:02d}'
            split='development' if fam in DEV_IDS else 'heldout'
            # Counterbalance active protocol/mapping and value direction before outputs.
            world_order=[f'{m}{s}' for m,s in ((i%2,(i//2)%2),(i%2,1-(i//2)%2),(1-i%2,(i//2)%2),(1-i%2,1-(i//2)%2))]
            direction_order=[i%2,1-(i%2)]
            byfam=[]
            for world in world_order:
                for side in direction_order:
                    r=get_set(lang,fam,world,'mention',side)
                    d=get_set(lang,fam,world,'no_cue',1-side)
                    c=get_set(lang,fam,world,'mention',1-side)
                    pairid=f'{lang}:{fam}:{world}:recipient_values_{side}'
                    choice_list=[d['ledger']['parts']['cue']]+neutrals[d['ledger']['id']]+ext.get(d['ledger']['id'],[])
                    if pairid in supplement:choice_list.append(supplement[pairid]['candidate'])
                    # Same neutral wording for every answer task; frozen alternative list.
                    assert all(neutrals[x['id']]==neutrals[d['ledger']['id']] for x in d.values())
                    pre={'recipient':{k:rendered(x) for k,x in r.items()},'control':{k:rendered(x) for k,x in c.items()}}
                    seen=[]
                    chosen=None
                    for cue in dict.fromkeys(choice_list):
                        dd={k:replace_cue(x,cue) for k,x in d.items()}
                        rr={**pre,'donor':{k:rendered(x) for k,x in dd.items()}}
                        slots,reason=candidate_slots(rr)
                        lens={direction:{k:len(x['ids']) for k,x in q.items()} for direction,q in rr.items()}
                        seen.append({'cue':cue,'reason':reason,'lengths':lens,'slots':len(set(slots.values()))})
                        if not reason:
                            chosen=(dd,slots,rr);break
                    if chosen:
                        dd,slots,rr=chosen
                        eligible=True;why=None
                    else:
                        dd=d;rr={**pre,'donor':{k:rendered(x) for k,x in dd.items()}}
                        slots,why=candidate_slots(rr);eligible=False
                    pairid=f'{lang}:{fam}:{world}:recipient_values_{side}'
                    rv=[r['ledger']['values'][k] for k in ('source0','source1','ledger','separate')]
                    dv=[dd['ledger']['values'][k] for k in ('source0','source1','ledger','separate')]
                    assert not set(rv)&set(dv)
                    def boundary(role_rows):
                        audit={}
                        for t,q in role_rows.items():
                            sp=q['spans'];text=q['prompt'];cue=text[slice(*sp['cue'])]
                            audit[t]={'instruction_to_cue_separator':text[sp['instruction'][1]:sp['cue'][0]],
                                      'cue_to_question_separator':text[sp['cue'][1]:sp['question'][0]],
                                      'cue_text':cue,'cue_punctuation':re.findall(r'[\W_]',cue.replace(' ',''))}
                        return audit
                    boundary_audit={role:boundary(q) for role,q in [('recipient',r),('donor',dd),('control',c)]}
                    assert all(a['instruction_to_cue_separator']==a['cue_to_question_separator']==' ' for q in boundary_audit.values() for a in q.values())
                    pair={'id':pairid,'family':fam,'language':lang,'split':split,'world':world,
                          'mapping':r['ledger']['mapping'],'active':r['ledger']['active'],
                          'recipient':r,'donor':dd,'control':c,'recipient_values':rv,'donor_values':dv,
                          'recipient_side':side,'neutral_cue':dd['ledger']['parts']['cue'],'literal_boundary_audit':boundary_audit,
                          'neutral_extended_index':(ext[d['ledger']['id']].index(dd['ledger']['parts']['cue'])+1) if dd['ledger']['parts']['cue'] in ext.get(d['ledger']['id'],[]) else None,
                          'neutral_punctuation_variant':dd['ledger']['parts']['cue']==supplement.get(pairid,{}).get('candidate'),
                          'neutral_punctuation_source':supplement.get(pairid,{}).get('source_neutral_candidate') if dd['ledger']['parts']['cue']==supplement.get(pairid,{}).get('candidate') else None,
                          'tokenizer_preflight_eligible':eligible,'tokenizer_preflight_reason':why,
                          'tokenizer_preflight_slot_count':len(set(slots.values())),
                          'tokenizer_preflight_lengths':{direction:{k:len(x['ids']) for k,x in q.items()} for direction,q in rr.items()}}
                    byfam.append(pair)
                    choices_log.append({'id':pairid,'eligible':eligible,'attempts':seen,'chosen':pair['neutral_cue']})
            # Choose first strictly aligned pair in prespecified world/side ordering,
            # otherwise retain first requested pair as recorded exclusion. Every family stays.
            order=sorted(enumerate(byfam),key=lambda it:(not it[1]['tokenizer_preflight_eligible'],it[0]))
            for j,(_,z) in enumerate(order):
                z['within_family_order']=j
                pairdeck.append(z)
    deck=out/'pair_deck.json'
    json_dump(deck,pairdeck)
    json_dump(out/'alignment_attempts.json',choices_log)
    top=[r for r in pairdeck if r['within_family_order']==0]
    by={}
    for lang in languages:
        by[lang]={s:{'all_pairs':sum(x['language']==lang and x['split']==s for x in pairdeck),
                     'eligible_pairs':sum(x['language']==lang and x['split']==s and x['tokenizer_preflight_eligible'] for x in pairdeck),
                     'first_per_family':sum(x['language']==lang and x['split']==s for x in top),
                     'eligible_first_per_family':sum(x['language']==lang and x['split']==s and x['tokenizer_preflight_eligible'] for x in top)}
                  for s in ('development','heldout')}
    provenance={'status':'tokenization_only_no_inference','model_type':typ,'tokenizer_path':str(model_path),
      'source_files':{x.name:file_sha(x) for x in ((basefile,donorfile,neutralfile,extfile) if extended else (basefile,donorfile,neutralfile))},
      'pair_deck_sha256':file_sha(deck),'alignment_attempts_sha256':file_sha(out/'alignment_attempts.json'),
      'alignment_supplement_sha256':file_sha(alignment_supplement) if alignment_supplement else None,
      'alignment':by,'no_model_inference':True}
    json_dump(out/'tokenizer_preflight.json',provenance)
    print(json.dumps(by,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--tokenizer',required=True);p.add_argument('--output',required=True);p.add_argument('--languages',nargs='+',default=['sw','en']);p.add_argument('--extended',action='store_true');p.add_argument('--alignment-supplement');a=p.parse_args()
    choose_pairs(a.source,a.tokenizer,a.output,a.languages,a.extended,a.alignment_supplement)

