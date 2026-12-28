"""Only reuse already measured EN rows after actual bilingual review if frozen EN prompts are exactly unchanged."""
import argparse,hashlib,json,pathlib
from run import D, deck_check
from generate import EX,PREFIX,SEEDS
from score import load_rows,classify
def verify():
    en,old=deck_check(True); bi,new=deck_check(False)
    new_en={r['id']:r for r in bi if r['language']=='en'}
    old_en={r['id']:r for r in en}
    assert set(new_en)==set(old_en),'English prompt ID sets differ; no automatic transfer'
    # Review status/approval metadata may change; the *entire row* must otherwise be identical.
    for k in new_en:
        assert {a:b for a,b in new_en[k].items() if a!='review_status'}=={a:b for a,b in old_en[k].items() if a!='review_status'}, f'English row changed: {k}'
    result=[]
    for p in sorted((D/'english_only'/'runs').glob('*.jsonl')):
        rt=p.with_suffix('.runtime.json')
        manifest=json.loads(rt.read_text(encoding='utf8'));assert manifest['deck_sha256']==old['sha256']
        outputs=load_rows(p); seen=set()
        for y in outputs:
            key=y['id'],str(y['mode']);assert key not in seen;seen.add(key)
            x=new_en[y['id']];ptext=y['rendered_prompt'];assert ptext and EX['en']+x['prompt'] in ptext and ptext.endswith(PREFIX['en'])
            assert hashlib.sha256(ptext.encode()).hexdigest()==y['render_sha']
            classify(x,y)
        result.append(dict(file=str(p.relative_to(D)),n=len(outputs),expected=len(en)*len(manifest['modes']),weights_sha256=manifest['weights_sha256'],server_sha256=manifest['server_sha256'],bytes_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),complete=len(outputs)==len(en)*len(manifest['modes'])))
    print(json.dumps(dict(status='EN prompts identical across freezes; listed result streams are eligible with unchanged runtime, no recomputation; keep provenance separately',english_freeze_sha256=old['sha256'],reviewed_freeze_sha256=new['sha256'],files=result),indent=2))
if __name__=='__main__':verify()

