from pathlib import Path
import hashlib,json,sys,statistics
p=Path('primary_model_panel')
def read(f):return json.loads(f.read_text(encoding='utf-8-sig'))
deck_path=Path('kisw_fresh_digit_deck.json')
deck=read(deck_path)
print(type(deck).__name__,list(deck)[:4] if isinstance(deck,dict) else len(deck))
assert hashlib.sha256(deck_path.read_bytes()).hexdigest()=='a5f13f4febc0c9cb1a0d8c8f2bb426f20ab310c471d7ec463fd8377a930ee925'
if isinstance(deck,dict): deck=next(value for value in deck.values() if isinstance(value,list) and len(value)==904)
ids=[r['id'] for r in deck]
assert len(set(ids))==len(ids)==904
seeds=(17,29,43,71,101)
files=list(p.glob('*.primary.jsonl'))
assert len(files)==8
for f in sorted(files):
    if '--completed-only' in sys.argv and not (p/(f.name.removesuffix('.primary.jsonl')+'.heads')/'fit_scores.json').exists():continue
    base=f.name.removesuffix('.primary.jsonl')
    def load(stem):return [json.loads(line) for line in (p/f'{base}.{stem}.jsonl').read_text(encoding='utf-8-sig').splitlines()]
    primary=load('primary')
    assert all(r['mode']=='greedy' for r in primary)
    assert [r['id'] for r in primary]==ids
    raw=load('samples')
    joined={(r['mode'],r['id']):r for r in raw}
    assert len(raw)==len(joined)==4520
    assert set(joined)=={(seed,row) for seed in seeds for row in ids}
    for x in primary:
        for seed in seeds:
            trial=joined[(seed,x['id'])]
            assert trial['render_sha']==x['render_sha'],(base,seed,x['id'])
    scores=read(p/f'{base}.samples.scores.json')
    for seed in seeds:
        for lang in ('en','sw'):
            rows=[joined[(seed,k)] for k in ids if k.startswith(lang+':') and ':control:' in k]
            assert len(rows)==20
            ctrl=scores[str(seed)][lang]
            assert sum(r['ok'] for r in rows)==sum(ctrl['controls'].values())
            assert ctrl['qualified']==(sum(ctrl['controls'].values())>=18 and min(ctrl['controls'].values())>=3)
    h=p/f'{base}.heads'
    ft=read(h/'fit_scores.json')
    entries={(r['seed'],r['shuffled']):r for r in ft['result']}
    assert len(entries)==len(ft['result'])==10
    assert set(entries)=={(seed,permuted) for seed in seeds for permuted in (False,True)}
    assert len(set(entries[(seed,False)]['init'] for seed in seeds))==5
    for seed in seeds:
        for perm in (False,True):
            expected=h/f'{seed}{"-shuffle" if perm else ""}.npz'
            assert expected.is_file()
            assert len(entries[(seed,perm)]['heldout_predictions'])==72
    print(base,'904 primary + 4520 seeded completions; all request renderings paired; 10 fitted heads')
