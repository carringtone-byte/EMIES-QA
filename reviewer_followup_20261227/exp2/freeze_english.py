"""Pre-outcome English-only amendment. No claim of Kiswahili or bilingual human review."""
import argparse,json,hashlib,pathlib
from generate import D,sha,write_jsonl,write_json,ORIGINAL,EXTRAS
E=D/'english_only'
def freeze(extras):
    base=json.loads((D/'draft_manifest.json').read_text(encoding='utf8'))
    src=D/'draft_deck.jsonl';assert sha(src)==base['sha256']['draft_deck.jsonl']
    assert set(extras)<=set(EXTRAS) and 'neutral_paraphrase' in extras
    evidence=None
    if set(extras)!=set(EXTRAS):
        evidence=json.loads((D/'fallback_controls.json').read_text(encoding='utf8'))
        assert extras==evidence['exp2_extras'], 'Fallback must keep independently selected E1 contrast pair'
    all_rows=[json.loads(l) for l in src.read_text(encoding='utf8').splitlines()]
    en=[r for r in all_rows if r['language']=='en' and (r['kind']=='control' or r['arm'] in ORIGINAL+extras)]
    assert {r['family'] for r in en}=={f'F{i:02d}' for i in range(20)}
    assert len(en)==100+360*(6+len(extras)) # controls + 20 families * 6 worlds * 3 tasks * conditions
    manifest=dict(status='ENGLISH_ONLY_PROSPECTIVE_FREEZE',scope='English-only, exact unchanged subset of original independently authored English draft. Separate prospective amendment; not bilingual freeze or human validation of Kiswahili.',
      main_draft_sha256=base['sha256']['draft_deck.jsonl'],selected_arms=ORIGINAL+extras,rows=len(en),families=base['families'],
      development=base['development'],heldout=base['heldout'],seeds=base['seeds'],primary='English secondary contrast, greedy Qwen3-4B neutral scope ledger mention minus no-cue; family n=20; original primary Kiswahili Qwen3-4B remains pending.',
      qualification='English-only: >=90/100 controls and >=15/20 each category; no bilingual qualification claim.',
      human_validation='Not asserted. Human review of new Kiswahili and supplemental neutral alternatives still pending.',
      e1_control_selection_evidence=evidence,whitespace='All exact EN prompt text unchanged from original draft prior to E1 outcomes, uniformly concatenated with single spaces; no mixed whitespace arms.')
    E.mkdir(exist_ok=True);path=E/'frozen_english_deck.jsonl';mp=E/'freeze_manifest.json'
    if path.exists() or mp.exists():
        assert path.exists() and mp.exists(),'Half-written freeze; inspect before proceeding'
        old=json.loads(mp.read_text(encoding='utf8'));assert sha(path)==old['sha256']
        assert {k:v for k,v in old.items() if k!='sha256'}==manifest,'Immutable English freeze does not match requested tranche'
        print('EXISTING same frozen English tranche',len(en),old['sha256']);return
    # Selection happens before any E2 model outcomes; preserve each row verbatim, including draft provenance.
    write_jsonl(path,en);manifest['sha256']=sha(path);write_json(mp,manifest)
    print('FROZEN ENGLISH ONLY:',len(en),'rows SHA',manifest['sha256'])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--extras',nargs='+',default=EXTRAS)
    freeze(p.parse_args().extras)

