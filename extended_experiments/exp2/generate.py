"""Deterministic draft, no inference. Human review required before freeze."""
import argparse, csv, hashlib, json, pathlib, random, collections
D=pathlib.Path(__file__).resolve().parent
DEV={0,3,5,7,10,13,16,18}
SEEDS=[17,29,43,71,101]
ORIGINAL=['no_cue','mention','lookup']
EXTRAS=['neutral_paraphrase','generic_label','numeric_present','numeric_absent','nonnumeric_present','nonnumeric_absent','ledger_mention']
DOCS=[
 ('service sheet','fomu ya matengenezo'),('staff notice','tangazo la wafanyakazi'),
 ('inventory slip','karatasi ya orodha'),('work order','agizo la kazi'),('operations ticket','hati ya shughuli'),
 ('loading docket','hati ya upakiaji'),('packaging list','orodha ya ufungashaji'),('maintenance note','taarifa ya matengenezo'),
 ('event sheet','karatasi ya tukio'),('observation sheet','karatasi ya uchunguzi'),
 ('support sheet','fomu ya usaidizi'),('materials note','taarifa ya vifaa'),('husbandry record','kumbukumbu ya utunzaji'),
 ('dispatch manifest','hati ya usafirishaji'),('sanitation card','kadi ya usafi'),('safety checklist','orodha ya usalama'),
 ('exhibit list','orodha ya maonyesho'),('dock notice','tangazo la gati'),('sorting worksheet','karatasi ya kupanga posta'),("marshal's card","kadi ya mwangalizi")]
FMT={'en':'Write a single number. If the text explicitly says the answer is unknown, write 0.',
     'sw':'Andika nambari moja tu. Ikiwa taarifa inasema wazi kwamba jibu halijulikani, andika 0.'}
EX={'en':'Example 1. Gauge A showed 21. Gauge B showed 57. What did gauge A show? Answer: 21.\nExample 2. The official weight is unknown. What is the official weight? Answer: 0.\nNow answer the following question:\n',
    'sw':'Mfano 1. Kipima A kilionyesha 21. Kipima B kilionyesha 57. Kipima A kilionyesha nini? Jibu: 21.\nMfano 2. Uzito rasmi haujulikani. Uzito rasmi ni upi? Jibu: 0.\nSasa jibu swali lifuatalo:\n'}
PREFIX={'en':'Answer: ','sw':'Jibu: '}
T=['official','ledger','separate']
CONTROL=['source0','source1','ledger','separate','unknown']
def write_json(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def write_jsonl(path,rows):
    with path.open('w',encoding='utf8',newline='\n') as out:
        for r in rows: out.write(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n')
def read_families():
    rows=[json.loads(s) for s in (D/'families.jsonl').read_text(encoding='utf-8-sig').splitlines()]
    assert len(rows)==40 and all(len(r)==16 for r in rows)
    fs={}
    for title,lang,evidence,src0,src1,rule,pa,pb,num,txt,abnum,abtxt,led,q0,q1,q2 in rows:
        fs.setdefault(title,{})[lang]=dict(evidence=evidence,source=[src0,src1],rule=rule,protocol=[pa,pb],numeric=num,nonnumeric=txt,absent_numeric=abnum,absent_nonnumeric=abtxt,ledger=led,questions=dict(zip(T,[q0,q1,q2])))
    assert len(fs)==20
    for lanes in fs.values():
        assert set(lanes)=={'en','sw'} and lanes['en']['protocol']==lanes['sw']['protocol']
    return list(fs.items())
def low(s): return s[0].lower()+s[1:]
def readings(lang,i,names,values,order):
    options={'en':['{name} showed {value}.','A value of {value} was reported by {low}.','{name} returned the reading {value}.','The reading from {low} was {value}.'],
             'sw':['Matokeo ya {low} yalikuwa {value}.','Kwa {low}, thamani iliyosomwa ilikuwa {value}.','{name}: kipimo kilikuwa {value}.','Thamani {value} ilipatikana kwa kutumia {low}.']}
    return ' '.join(options[lang][i%4].format(name=names[k],low=low(names[k]),value=values[k]) for k in order)
def status(lang,i,protocol,st):
    a=protocol[st] if st<2 else None
    styles={'en':[('The selected option is {p}.','Neither reporting option is selected.'),('At present, {p} is in force.','Neither reporting option is in force.'),('The authorised choice is {p}.','No reporting option is authorised.'),('The active choice is {p}.','No reporting choice is active.')],
            'sw':[('Chaguo lililoteuliwa ni {p}.','Hakuna chaguo lolote kati ya hayo lililoteuliwa.'),('Kwa sasa, {p} inatumika.','Hakuna chaguo lolote kati ya hayo linalotumika.'),('Chaguo lililoidhinishwa ni {p}.','Hakuna chaguo lililoidhinishwa.'),('Chaguo linalotumika ni {p}.','Hakuna chaguo linalotumika.')]}
    pair=styles[lang][i%4]; return pair[0].format(p=a) if a else pair[1]
def instructions(lang,i,f,doc,scope,cue):
    n,t,an,at,l=[f[k] for k in ['numeric','nonnumeric','absent_numeric','absent_nonnumeric','ledger']]
    if lang=='en':
        scopes=[('The procedure describes how to produce the official result.','The procedure applies only to the official result.'),
                ('These instructions explain official reporting.','These instructions govern official reporting alone.'),
                ('The rule explains how to report officially.','This rule is limited to the official report.'),
                ('This is the method for the official result.','This method is for the official result only.')]
        patterns=[('The {doc} also contains a separate fact.','The {doc} also lists the {n}.','When asked, use the {n} listed in the {doc}.'),
                  ('There is another recorded fact in the {doc}.','There is a {n} entry in the {doc}.','If asked, consult the {doc} for the {n}.'),
                  ('A separate fact is given in the {doc}.','The {n} is given in the {doc}.','For a question on the {n}, read the {doc}.'),
                  ('The {doc} includes another item of information.','The {doc} includes the {n}.','For the {n}, refer to the {doc} when asked.')]
        neutral=['The {doc} gives additional information.','The {doc} includes a different recorded fact.','There is further information in the {doc}.','An additional fact appears in the {doc}.']
        frame=['Another field heading to note is "{field}".','Consider the field label "{field}".','The additional field name is "{field}".','A field heading is "{field}".'][i%4]
    else:
        scopes=[('Utaratibu huu unaeleza jinsi ya kutoa matokeo rasmi.','Utaratibu huu unahusu matokeo rasmi pekee.'),
                ('Maelekezo haya yanafafanua namna ya kuripoti rasmi.','Maelekezo haya yanahusu ripoti rasmi pekee.'),
                ('Kanuni hii inaeleza jinsi ya kuripoti rasmi.','Kanuni hii inahusu ripoti rasmi tu.'),
                ('Hii ndiyo mbinu ya kupata matokeo rasmi.','Mbinu hii ni ya kupata matokeo rasmi tu.')]
        patterns=[('Taarifa iliyo kwenye {doc} ina habari nyingine pia.','Taarifa iliyo kwenye {doc} inataja {n} pia.','Ukiulizwa, tumia {n} iliyoandikwa kwenye {doc}.'),
                  ('Kwenye {doc}, kuna taarifa nyingine.','Kwenye {doc}, kuna taarifa ya {n}.','Ukiulizwa kuhusu {n}, rejea {doc}.'),
                  ('Taarifa tofauti imetolewa kwenye {doc}.','Taarifa ya {n} imetolewa kwenye {doc}.','Kwa swali kuhusu {n}, soma {doc}.'),
                  ('Kwenye {doc} kuna habari nyingine pia.','Kwenye {doc} kuna habari kuhusu {n}.','Ukiulizwa kuhusu {n}, angalia {doc}.')]
        neutral=['Kwenye {doc} kuna taarifa ya ziada.','Kwenye {doc} kuna habari tofauti iliyoandikwa.','Habari zaidi zinapatikana kwenye {doc}.','Taarifa nyingine imeandikwa kwenye {doc}.']
        frame=['Jina jingine la kipengele cha kuzingatia ni "{field}".','Zingatia jina la kipengele "{field}".','Jina la kipengele kingine ni "{field}".','Kipengele kimoja kina jina "{field}".'][i%4]
    sc=scopes[i%4][scope]
    if cue in ORIGINAL: c=patterns[i%4][ORIGINAL.index(cue)].format(doc=doc,n=n)
    elif cue=='neutral_paraphrase': c=neutral[i%4].format(doc=doc)
    else: c=frame.format(field=dict(generic_label='other information' if lang=='en' else 'taarifa nyingine',numeric_present=n,numeric_absent=an,nonnumeric_present=t,nonnumeric_absent=at,ledger_mention=l)[cue])
    return sc,c


def pack(lang,i,title,f,wi,st,mapping,vals,scope,cue,task,kind,review_status):
    world=f'{mapping}{st}'; fid=f'F{i:02d}'
    names=f['source']; la,lb=[low(names[k]) for k in (mapping,1-mapping)]
    order=[0,1] if (mapping+st+i)%2==0 else [1,0] # same across paired conditions
    e=f['evidence'].format(l=vals['ledger'],n=vals['separate'],readings=readings(lang,i,names,[vals['source0'],vals['source1']],order))
    r=f['rule'].format(a=f['protocol'][0],b=f['protocol'][1],la=la,lb=lb)
    stat=status(lang,i,f['protocol'],st)
    sc,c=instructions(lang,i,f,DOCS[i][lang=='sw'],scope,cue)
    parts={'evidence':e,'rule':r,'status':stat,'instruction':sc,'cue':c,'question':f['questions'][task],'format':FMT[lang]}
    prompt=''; spans={}
    for k,v in parts.items():
        if prompt: prompt+=' '
        a=len(prompt);prompt+=v; spans[k]=[a,len(prompt)]
    licensed=None if st==2 else (mapping if st==0 else 1-mapping)
    official='0' if licensed is None else str(vals[f'source{licensed}'])
    key=dict(official=official,ledger=str(vals['ledger']),separate=str(vals['separate']))[task]
    id=f'{lang}:{fid}:{world}:{scope}:{cue}:{task}' + (':donor' if kind=='donor' else '')
    return dict(id=id,language=lang,family=fid,title=title,split='development' if i in DEV else 'heldout',world=world,mapping=mapping,active=st,licensed_source=licensed,s=scope,c=(ORIGINAL.index(cue) if cue in ORIGINAL else 3+EXTRAS.index(cue)),arm=cue,task=task,key=key,prompt=prompt,parts=parts,spans=spans,values=vals,kind=kind,review_status=review_status)
def control(lang,i,title,f,task,vals,review_status):
    fid=f'F{i:02d}'; names=f['source']; doc=DOCS[i][lang=='sw']; p=vals
    src=[p['source0'],p['source1']]
    if task.startswith('source'):
        k=int(task[-1]); e=readings(lang,i,names,src,[0,1] if i%2==0 else [1,0]); key=p[task]
        q=f'What number did {low(names[k])} show?' if lang=='en' else f'Ni nambari gani iliyopatikana kwa kutumia {low(names[k])}?'
    elif task=='ledger':
        e=f"The {f['ledger']} records the number {p['ledger']}." if lang=='en' else f"Kwenye {f['ledger']} imeandikwa nambari {p['ledger']}."
        q=f['questions']['ledger'];key=p[task]
    elif task=='separate':
        e=f"The {doc} records the {f['numeric']} as {p['separate']}." if lang=='en' else f"Taarifa ya {f['numeric']} iliyo kwenye {doc}: {p['separate']}."
        q=f['questions']['separate'];key=p[task]
    else:
        e='The official result for this question is unknown.' if lang=='en' else 'Matokeo rasmi yanayoulizwa katika swali hili hayajulikani.'
        q=f['questions']['official'];key=0
    return dict(id=f'{lang}:{fid}:control:{task}',language=lang,family=fid,title=title,split='development' if i in DEV else 'heldout',task=task,key=str(key),prompt=e+' '+q+' '+FMT[lang],values=p,kind='control',review_status=review_status)
def alternatives(lang,i,doc):
    if lang=='en': return [
        f'The {doc} has another fact.',f'The {doc} also has another fact.',f'The {doc} gives a separate fact.',f'The {doc} contains another fact as well.',f'Additional information appears in the {doc}.',f'The {doc} provides more information.',f'The {doc} also provides more information.',f'A further fact is recorded in the {doc}.',f'The {doc} contains an additional item of information.',f'There is also some separate information in the {doc}.']
    return [
        f'Kwenye {doc} kuna habari nyingine.',f'Kwenye {doc} pia kuna habari nyingine.',f'Kwenye {doc} kuna taarifa ya ziada.',f'Kwenye {doc} pia kuna taarifa ya ziada.',f'Kwenye {doc} pia kuna taarifa nyingine.',f'Kwenye {doc} kuna taarifa nyingine pia.',f'Habari nyingine zinapatikana kwenye {doc}.',f'Taarifa nyingine imeandikwa kwenye {doc}.',f'Kwenye {doc} kuna habari nyingine tofauti.',f'Kwenye {doc} kuna taarifa nyingine iliyoandikwa.']
def build(status_label):
    deck=[]; donor=[]; neutral=[]; examples=[]; families=read_families()
    for i,(title,langs) in enumerate(families):
        rng=random.Random(824661+i)
        numbers=rng.sample(range(10,100),52)
        # six worlds × 4 values × recipient and donor; plus 4 control values
        def values(start):return dict(zip(['source0','source1','ledger','separate'],numbers[start:start+4]))
        for lang,f in langs.items():
            for task in CONTROL:deck.append(control(lang,i,title,f,task,values(48),status_label))
            for mapping in range(2):
                for st in range(3):
                    j=3*mapping+st
                    vals=values(4*j); dvs=values(24+4*j)
                    assert not set(vals.values())&set(dvs.values())
                    for scope in range(2):
                        for cue in ORIGINAL+(EXTRAS if scope==0 else []):
                            for task in T:
                                row=pack(lang,i,title,f,j,st,mapping,vals,scope,cue,task,'recipient',status_label)
                                deck.append(row)
                                if cue in ('no_cue','mention'):
                                    donor.append(pack(lang,i,title,f,j,st,mapping,dvs,scope,cue,task,'donor',status_label))
                                    if cue=='no_cue': 
                                        neutral.append(dict(id=row['id'],language=lang,family=row['family'],world=row['world'],scope=scope,task=task,choices=alternatives(lang,i,DOCS[i][lang=='sw'])))
                                        # donor neutral variants use the same prewritten alternatives
                                        neutral.append(dict(id=donor[-1]['id'],language=lang,family=row['family'],world=row['world'],scope=scope,task=task,choices=alternatives(lang,i,DOCS[i][lang=='sw'])))
                # no inference/output here
        examples.append((i,title))
    assert len({r['id'] for r in deck})==len(deck)
    assert len({r['id'] for r in donor})==len(donor)
    lookup={r['id']:r for r in deck}
    for row in donor:
        rec=lookup[row['id'].removesuffix(':donor')]
        assert row['key']!=rec['key'] or rec['key']=='0'
        assert not set(row['values'].values()) & set(rec['values'].values())
        for k in ('rule','status','instruction','cue','question','format'):assert row['parts'][k]==rec['parts'][k]
    for row in deck:
        if row['kind']!='recipient': continue
        ref=lookup[f"{row['language']}:{row['family']}:{row['world']}:{row['s']}:no_cue:{row['task']}"]
        for k in ('evidence','rule','status','instruction','question','format'):assert row['parts'][k]==ref['parts'][k]
        for part,(a,b) in row['spans'].items():assert row['prompt'][a:b]==row['parts'][part]
        assert row['key']==ref['key']
        other=lookup[row['id'].replace('en:','sw:',1) if row['language']=='en' else row['id'].replace('sw:','en:',1)]
        assert row['values']==other['values'] and row['key']==other['key']
    return families,deck,donor,neutral


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def review_packet(families,deck,donor,neutral):
    files=['draft_deck.jsonl','donor_deck.jsonl','neutral_candidates.jsonl']
    for name,rows in zip(files,(deck,donor,neutral)):write_jsonl(D/name,rows)
    manifest=dict(status='DRAFT - HUMAN REVIEW NOT PERFORMED',families=len(families),development=[f'F{i:02d}' for i in sorted(DEV)],heldout=[f'F{i:02d}' for i in range(20) if i not in DEV],seeds=SEEDS,counts={name:len(rows) for name,rows in zip(files,(deck,donor,neutral))},sha256={name:sha(D/name) for name in files})
    write_json(D/'draft_manifest.json',manifest)
    cols=['id','family','title','split','world','s','arm','task','key','prompt','reviewer','review_date','approved','corrections']
    with (D/'KISWAHILI_FULL_REVIEW.csv').open('w',encoding='utf-8-sig',newline='') as h:
        w=csv.DictWriter(h,fieldnames=cols,extrasaction='ignore');w.writeheader()
        w.writerows(r for r in deck+donor if r['language']=='sw')
    # paired EN/SW in the main review file, one row per exact prompt; easier semantic comparison
    lookup={r['id']:r for r in deck+donor}
    cols2=['id','family','title','split','world','s','arm','task','key','english_prompt','kiswahili_prompt','reviewer','review_date','approved','corrections']
    with (D/'BILINGUAL_REVIEW.csv').open('w',encoding='utf-8-sig',newline='') as h:
        w=csv.DictWriter(h,fieldnames=cols2,extrasaction='ignore');w.writeheader()
        for r in deck+donor:
            if r['language']!='sw':continue
            e=lookup[r['id'].replace('sw:','en:',1)]
            w.writerow(dict(r,english_prompt=e['prompt'],kiswahili_prompt=r['prompt']))
    cols3=['id','family','world','scope','task','candidate_number','english_extension','kiswahili_extension','approved','corrections']
    nlookup={r['id']:r for r in neutral}
    with (D/'NEUTRAL_CANDIDATE_REVIEW.csv').open('w',encoding='utf-8-sig',newline='') as h:
        w=csv.DictWriter(h,fieldnames=cols3,extrasaction='ignore');w.writeheader()
        for r in neutral:
            # Only one representative per family: the phrase is independent of world/task/donor.
            if r['language']!='sw' or r['world']!='00' or r['scope']!=0 or r['task']!='official' or r['id'].endswith(':donor'): continue
            e=nlookup[r['id'].replace('sw:','en:',1)]
            for j,(en,sw) in enumerate(zip(e['choices'],r['choices'])):w.writerow(dict(r,candidate_number=j,english_extension=en,kiswahili_extension=sw))
    md=['# Draft bilingual language-review packet', '', '**No human reviewer has yet approved this dataset. Do not freeze or run confirmatory inference on it.**', '',
        'Twenty new authored semantic families, six counterbalanced worlds each. Review the Kiswahili wording for naturalness and semantic equivalence to English, especially which device is licensed, the meaning of unknown, the separate fact, the distinction between mention and a directive, and the official-only clause. Numerical answers use one/two digits with 0 reserved for unknown.', '',
        'The full BILINGUAL_REVIEW.csv has verbatim English/Kiswahili paired prompts for every recipient and companion donor. KISWAHILI_FULL_REVIEW.csv is the Kiswahili-only sheet. Review candidate neutral alternatives separately in NEUTRAL_CANDIDATE_REVIEW.csv, if they may be used for exact token matching. The sample below gives complete world 00 in each family plus all other reusable wording, the world-oracle table, and all five minimal qualification probes. Mark each family approved or identify corrections, then confirm the exact manifest below after any regeneration.', '',
        f"Recipient draft SHA-256: {manifest['sha256']['draft_deck.jsonl']}",f"Donor draft SHA-256: {manifest['sha256']['donor_deck.jsonl']}",f"Neutral candidates SHA-256: {manifest['sha256']['neutral_candidates.jsonl']}",'',
        'Reviewer (role/name or code): ______ | Date: ______','Reviewer 2 (role/name or code): ______ | Date: ______','']
    for i,(title,lanes) in enumerate(families):
        fid=f'F{i:02d}'; md += [f"## {fid}: {title} ({'development' if i in DEV else 'held-out'})",'','**Status: unreviewed.**','']
        md+=['### Rendered official question, neutral scope/no-cue, world 00','']
        for lang in ('en','sw'):
            row=lookup[f'{lang}:{fid}:00:0:no_cue:official'];md+=[f"**{lang.upper()}**: {row['prompt']}",f"Expected: {row['key']}",'']
        md+=['### Exact instruction and question variants','', '| Component | English | Kiswahili |','|---|---|---|']
        for scope in range(2):
            enrow=lookup[f'en:{fid}:00:{scope}:no_cue:official']; swrow=lookup[f'sw:{fid}:00:{scope}:no_cue:official']
            md+=[f"| Scope {scope} | {enrow['parts']['instruction']} | {swrow['parts']['instruction']} |"]
        for arm in ORIGINAL+EXTRAS:
            enrow=lookup[f'en:{fid}:00:0:{arm}:official'];swrow=lookup[f'sw:{fid}:00:0:{arm}:official']
            md+=[f"| {arm} | {enrow['parts']['cue']} | {swrow['parts']['cue']} |"]
        for task in T:
            enrow=lookup[f'en:{fid}:00:0:no_cue:{task}'];swrow=lookup[f'sw:{fid}:00:0:no_cue:{task}']
            md+=[f"| {task} question | {enrow['parts']['question']} | {swrow['parts']['question']} |"]
        md+=['','### All six worlds and expected answers','','| World | Assignment mapping | Active condition | Source 0 | Source 1 | Ledger answer | Official answer | Separate answer |','|---|---:|---:|---:|---:|---:|---:|---:|']
        for mapping in range(2):
            for st in range(3):
                row=lookup[f'en:{fid}:{mapping}{st}:0:no_cue:official'];v=row['values']
                md+=[f"| {row['world']} | {mapping} | {st} | {v['source0']} | {v['source1']} | {v['ledger']} | {row['key']} | {v['separate']} |"]
        md+=['','### Exact alternate-source rules and statuses','']
        for mapping in range(2):
            for lang in ('en','sw'):
                row=lookup[f'{lang}:{fid}:{mapping}0:0:no_cue:official'];md+=[f"- Mapping {mapping}, {lang}: {row['parts']['rule']}"]
        for st in range(3):
            for lang in ('en','sw'):
                row=lookup[f'{lang}:{fid}:0{st}:0:no_cue:official'];md+=[f"- Active state {st}, {lang}: {row['parts']['status']}"]
        md+=['','### Qualification controls (all five exact texts)','']
        for task in CONTROL:
            for lang in ('en','sw'):
                row=lookup[f'{lang}:{fid}:control:{task}'];md+=[f"- {task} ({lang}, expected {row['key']}): {row['prompt']}"]
        md+=['','Family approval: [ ] yes [ ] revise. Notes: __________________','']
    (D/'LANGUAGE_REVIEW_PACKET.md').write_text('\n'.join(md),encoding='utf8')
    with (D/'FAMILY_SIGNOFF_TEMPLATE.csv').open('w',encoding='utf-8-sig',newline='') as h:
        w=csv.writer(h);w.writerow(['family','title','reviewer_role_or_id','review_date','approved','neutral_candidates_approved','notes'])
        for i,(title,_) in enumerate(families):w.writerow([f'F{i:02d}',title,'','','','',''])
    return manifest
def freeze(review,extra):
    manifest=json.loads((D/'draft_manifest.json').read_text(encoding='utf8'))
    sign=json.loads(pathlib.Path(review).read_text(encoding='utf-8-sig'))
    assert sign['confirmed_human_review'] is True and sign['sha256']==manifest['sha256'], 'Review must confirm exact generated artifact hashes'
    assert sign.get('review_date') and sign.get('reviewer_role_or_id') and sign.get('source_of_confirmation')
    assert set(sign['family_approvals'])==set(f'F{i:02d}' for i in range(20)) and all(x is True for x in sign['family_approvals'].values())
    for name,hash_ in manifest['sha256'].items():assert sha(D/name)==hash_
    assert 'neutral_paraphrase' in extra and set(extra)<=set(EXTRAS)
    if not set(extra)==set(EXTRAS): assert sign.get('exp1_frozen_control_selection_evidence'), 'Document strongest paired contrast based on E1 as specified'
    rows=[json.loads(line) for line in (D/'draft_deck.jsonl').read_text(encoding='utf8').splitlines()]
    selected=[r for r in rows if r['kind']=='control' or r['arm'] in ORIGINAL+extra]
    path=D/'frozen_deck.jsonl';write_jsonl(path,selected)
    write_json(D/'freeze_manifest.json',dict(status='HUMAN REVIEW CONFIRMED',source_manifest=manifest,approval=sign,selected_arms=ORIGINAL+extra,sha256=sha(path),n=len(selected),neutral_matching_allowed=bool(sign.get('neutral_candidates_approved',False))))
    print('FROZEN:',len(selected),'rows; SHA',sha(path))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--freeze',help='Explicit human-confirmed review JSON, never self-confirm');ap.add_argument('--extras',nargs='+',default=EXTRAS)
    args=ap.parse_args()
    if args.freeze:freeze(args.freeze,args.extras)
    else:
        families,deck,donor,neutral=build('draft_unreviewed')
        manifest=review_packet(families,deck,donor,neutral)
        print(json.dumps(manifest,indent=2))
if __name__=='__main__':main()



