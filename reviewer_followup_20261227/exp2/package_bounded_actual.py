from pathlib import Path
import hashlib, zipfile,json
p=Path('.')
files=[x for x in p.iterdir() if x.is_file() and (x.suffix in ('.py','.ps1','.md') or x.name in ('draft_deck.jsonl','draft_manifest.json','families.jsonl','donor_deck.jsonl','OWNER_AUTHORIZED_SW_DRAFT_UNVALIDATED.json','fallback_controls.json','NEUTRAL_CANDIDATE_REVIEW.csv','NEUTRAL_EXTENDED_CANDIDATE_REVIEW.csv','neutral_selected_review.json'))]
for name in ('english_only','sw_qwen_budget'):
    base=p/name
    files.extend(x for x in base.rglob('*') if x.is_file() and not x.name.endswith('.server.log') and x.suffix not in ('.pid','.stderr'))
files=list(sorted(set(files)))
def dig(x):
    h=hashlib.sha256()
    with x.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):h.update(b)
    return h.hexdigest()
manifest={str(x.as_posix()):{'bytes':x.stat().st_size,'sha256':dig(x)} for x in files}
dest=Path('Experiment2_bounded_actual_reproducibility.zip')
with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
    for x in files:z.write(x,x.as_posix())
    z.writestr('SHA256_MANIFEST.json',json.dumps(manifest,indent=2))
    z.writestr('PACKAGE_SCOPE.txt','86,040 English and 20,040 owner-authorized unvalidated Kiswahili responses. No linguistic-review or bilingual-qualification claim. E4 outcome access not used for selection. Cached checkpoint identities and runtime flags saved, no weights included. Server raw verbose logs excluded; response streams, prompts, provenance and score tables included.')
with zipfile.ZipFile(dest) as z:assert z.testzip() is None
print('CRC PASS',dest,dest.stat().st_size,len(files),dig(dest),flush=True)

