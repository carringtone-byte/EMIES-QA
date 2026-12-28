import csv,json,hashlib
from generate import D,sha,read_families
src=D.parent/'exp4'/'SELECTED_NEUTRAL_REVIEW_CANDIDATES.csv'
d=list(csv.DictReader(src.open(encoding='utf-8-sig')))
families=read_families()
ext={r['id']:r for r in (json.loads(l) for l in (D/'neutral_extended_candidates.jsonl').read_text(encoding='utf8').splitlines())}
deck={r['id']:r for r in (json.loads(l) for l in (D/'draft_deck.jsonl').read_text(encoding='utf8').splitlines())}
used={}
for r in d:
    if r['eligible']!='True' or not r['extended_index']:continue
    k=r['family'],r['language'],int(r['extended_index'])
    ref=f"{r['language']}:{r['family']}:00:0:no_cue:official"
    assert ext[ref]['choices'][k[2]-1]==r['selected_cue'], (k,r['selected_cue'],ext[ref]['choices'][k[2]-1],ext[ref]['choices'].index(r['selected_cue']))
    if k in used:assert used[k]['selected_cue']==r['selected_cue'];used[k]['models'].append(r['model'])
    else:used[k]=dict(family=k[0],language=k[1],candidate_index=k[2],selected_cue=r['selected_cue'],reference_neutral=deck[ref]['parts']['cue'],models=[r['model']])
rows=[used[k] for k in sorted(used)]
sel=D/'neutral_selected_review.json';sel.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
out=D/'NEUTRAL_ALIGNMENT_REVIEW_CHECKLIST.md'
md=['# Supplement: neutral phrasing review for mechanistic token alignment','',
    'This **unapproved** checklist is separate from the 20-family main dataset previously supplied. It contains only the exact 28 additional phrases selected by tokenizer-length checks, without any model outcomes. The main dataset and its manifest remain unchanged. These are neutral statements, not directions to use any field or record. Please check that each additional phrase is natural and preserves the meaning of the reference sentence; reject or correct a phrase if it does not. Unapproved phrases will not be used.','',
    'Review status: [ ] all approved   [ ] corrections/rejections indicated below. Reviewer code/role: ______ Date: ______','',
    '| Family (language, candidate index) | Original neutral phrase | Proposed additional neutral phrase | Approve / correction |','|---|---|---|---|']
for r in rows:
    i=int(r['family'][1:]);md.append(f"| {r['family']} {families[i][0]} ({r['language']}, {r['candidate_index']}) | {r['reference_neutral']} | {r['selected_cue']} | [ ] approve; ____ |")
md+=['','## Provenance','',f"Main draft SHA-256: {sha(D/'draft_deck.jsonl')}",f"Supplemental candidates source SHA-256: {sha(D/'neutral_extended_candidates.jsonl')}",f"Exact selected phrase set SHA-256: {sha(sel)}", '',
     'Selection uses the native Tiny Aya tokenizer and a Qwen3-1.7B tokenizer proxy, not model outputs; actual Qwen3-4B alignment remains to be verified. Any additional exact phrase selected later must be independently reviewed, or the corresponding pair excluded. No texts or prompts have been frozen or inferred on the basis of this document.']
out.write_text('\n'.join(md)+'\n',encoding='utf8')
print(len(rows),sha(out),sha(sel))



