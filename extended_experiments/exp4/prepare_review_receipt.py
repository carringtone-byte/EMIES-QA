"""Write provenance for actual human review, never a review substitute.

Use only after real reviewers confirm the exact base bilingual packet and,
when applicable, exact selected supplemental variants. This script verifies
that selected strings belong to the documented review-request lists; it
cannot establish that a human review happened. Supply actual evidence notes.
"""
from prospective_core import *
import argparse
from pathlib import Path
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--dataset',required=True)
    p.add_argument('--source-review-evidence',required=True)
    p.add_argument('--selected-extension-list')
    p.add_argument('--extension-review-evidence')
    p.add_argument('--punctuation-list')
    p.add_argument('--punctuation-review-evidence')
    p.add_argument('--languages',nargs='+',default=['sw','en'])
    p.add_argument('--max-per-family',type=int,default=1)
    p.add_argument('--output',required=True)
    a=p.parse_args()
    if not a.source_review_evidence.strip():raise ValueError('Actual source review evidence required')
    ds=read_json(a.dataset);seen=collections.Counter();selected=[]
    for row in sorted(ds,key=lambda r:(r.get('within_family_order',0),r['language'],r['family'],r['id'])):
        if row['language'] not in a.languages:continue
        k=(row['language'],row['family'])
        if a.max_per_family and seen[k]>=a.max_per_family:continue
        selected.append(row);seen[k]+=1
    ext=[row for row in selected if row.get('neutral_extended_index') is not None]
    punc=[row for row in selected if row.get('neutral_punctuation_variant')]
    if ext:
        if not a.selected_extension_list or not a.extension_review_evidence:raise ValueError('Selected extra neutral variants require actual review evidence')
        approved=read_json(a.selected_extension_list)
        approved={(z['language'],z['family'],z['candidate_index'],z['selected_cue']) for z in approved}
        missing=[row['id'] for row in ext if (row['language'],row['family'],row['neutral_extended_index'],row['neutral_cue']) not in approved]
        if missing:raise ValueError(('Supplement review does not cover exact selected cue',missing))
    if punc:
        if not a.punctuation_list or not a.punctuation_review_evidence:raise ValueError('Punctuation sensitivity requires separate review evidence')
        approved={(z['pair_id'],z['candidate']) for z in read_json(a.punctuation_list) if z.get('candidate')}
        missing=[row['id'] for row in punc if (row['id'],row['neutral_cue']) not in approved]
        if missing:raise ValueError(('Unreviewed punctuation variant',missing))
    receipt={'status':'human_review_complete','dataset_sha256':file_sha(a.dataset),
      'source_review_evidence':a.source_review_evidence,
      'extension_review_evidence':a.extension_review_evidence,
      'extension_list_sha256':file_sha(a.selected_extension_list) if a.selected_extension_list else None,
      'punctuation_review_evidence':a.punctuation_review_evidence,
      'punctuation_list_sha256':file_sha(a.punctuation_list) if a.punctuation_list else None,
      'selected_pair_ids':sorted(row['id'] for row in selected),'languages':a.languages,'max_per_family':a.max_per_family,
      'selected_extension_count':len(ext),'selected_punctuation_count':len(punc),
      'warning':'This receipt records actual reviewer confirmation supplied by the operator, not automated linguistic certification.'}
    if Path(a.output).exists():raise FileExistsError('Refuse overwrite actual review receipt')
    json_dump(a.output,receipt)
    print('Wrote receipt for',len(selected),'selected reviewed pairs.')
if __name__=='__main__':main()

