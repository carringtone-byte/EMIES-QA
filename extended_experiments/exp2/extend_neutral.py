"""Supplementary *draft* neutral alternatives; original deck and review manifest unchanged."""
import csv, json, hashlib, pathlib, zipfile
from generate import D, DOCS, sha, write_jsonl, write_json
def choices(lang,doc):
    if lang=='en':return [
        f'The {doc} also contains a different fact.',
        f'The {doc} contains another separately recorded fact.',
        f'The {doc} also provides another item of factual information.',
        f'Another item of information is also recorded in the {doc}.',
        f'The information recorded in the {doc} includes a further separate fact.',
        f'Among the information given, the {doc} also contains another fact.',
        f'There is another separate item of factual information in the {doc} as well.',
        f'In the information provided here, another distinct fact is also recorded in the {doc}.',
        f'The {doc} is one of the records supplied here, and it contains another separate fact.',
        f'There is also another item of information, recorded separately in the {doc} included here.',
        f'The records provided here include the {doc}, in which another separate fact is also written down.',
        f'In addition to the information already recorded, the {doc} contains a further, separate factual entry.']
    return [
        f'Kwenye {doc} kuna habari nyingine pia iliyoandikwa.',
        f'Katika {doc}, kuna taarifa nyingine ya ziada.',
        f'Kwenye {doc}, taarifa nyingine pia imeandikwa.',
        f'Katika {doc}, taarifa nyingine tofauti pia imetolewa.',
        f'Kwenye {doc} pia kuna taarifa nyingine tofauti iliyoandikwa.',
        f'Taarifa nyingine, tofauti na hizo, imeandikwa kwenye {doc}.',
        f'Kando na taarifa hizo, taarifa nyingine imeandikwa kwenye {doc}.',
        f'Kwenye {doc} kuna taarifa nyingine tofauti iliyoandikwa humo pia.',
        f'Katika {doc}, kuna taarifa nyingine ya ziada ambayo pia imerekodiwa.',
        f'Kuna taarifa nyingine tofauti, ambayo pia imeandikwa kwenye {doc}.',
        f'Inaelezwa pia kwamba habari nyingine tofauti imeandikwa kwenye {doc}.',
        f'Pia kuna habari nyingine iliyoandikwa kwenye {doc} kati ya taarifa zilizotolewa.',
        f'Kwenye {doc} pia kuna taarifa nyingine ambayo ni tofauti na taarifa hizi.',
        f'Taarifa zilizotolewa hapa zinajumuisha habari nyingine iliyoandikwa kwenye {doc}.',
        f'Kwenye {doc} pia imeandikwa taarifa nyingine tofauti, kama sehemu ya taarifa zilizotolewa.',
        f'Katika taarifa hizi zilizotolewa, habari nyingine tofauti pia imeandikwa kwenye {doc}.',
        f'Kati ya taarifa zilizotolewa hapa, kuna habari nyingine ambayo imeandikwa pia kwenye {doc}.',
        f'Kwenye {doc} kuna taarifa nyingine tofauti ambayo pia ni sehemu ya taarifa zilizotolewa hapa.',
        f'Kuna taarifa nyingine tofauti iliyoandikwa kwenye {doc}, ambayo pia ni sehemu ya taarifa zilizotolewa hapa.',
        f'Taarifa zilizotolewa hapa zina habari nyingine tofauti ambayo pia imerekodiwa kwa maandishi kwenye {doc}.',
        f'Katika taarifa zote zilizotolewa hapa, kuna taarifa nyingine tofauti ambayo pia imeandikwa kwenye {doc}.' ]
base=[json.loads(l) for l in (D/'neutral_candidates.jsonl').read_text(encoding='utf8').splitlines()]
extended=[]
for r in base:
    i=int(r['family'][1:]);doc=DOCS[i][r['language']=='sw']
    extended.append(dict(r,choices=choices(r['language'],doc),review_status='draft_unreviewed'))
path=D/'neutral_extended_candidates.jsonl';write_jsonl(path,extended)
with (D/'NEUTRAL_EXTENDED_CANDIDATE_REVIEW.csv').open('w',encoding='utf-8-sig',newline='') as h:
    w=csv.writer(h);w.writerow(['family','language','candidate_number','verbatim_neutral_candidate','approved','corrections'])
    for r in extended:
        if r['world']!='00' or r['scope']!=0 or r['task']!='official' or r['id'].endswith(':donor'):continue
        for j,s in enumerate(r['choices']):w.writerow([r['family'],r['language'],j,s,'',''])
man=dict(status='DRAFT - HUMAN REVIEW REQUIRED',description='Supplementary neutral-only candidates to enable tokenizer alignment; do not alter original frozen prompts or use unapproved alternatives.',parent_draft_sha256=sha(D/'draft_deck.jsonl'),parent_donor_sha256=sha(D/'donor_deck.jsonl'),supplement_sha256=sha(path),rows=len(extended))
write_json(D/'neutral_extended_manifest.json',man)
with zipfile.ZipFile(D/'Experiment_4_Neutral_Supplement_DRAFT.zip','w',zipfile.ZIP_DEFLATED) as z:
    for p in ['NEUTRAL_EXTENDED_CANDIDATE_REVIEW.csv','neutral_extended_manifest.json']:z.write(D/p,p)
print(json.dumps(man,indent=2))

