"""Export the individual prespecified seed outcomes, reconstructed from archived data."""
import csv, json, math, statistics
from pathlib import Path
import reproduce as R
ROOT=Path(__file__).resolve().parent
ORDER=['Qwen3-4B','Qwen3-1_7B','Qwen2_5-1_5B','Qwen2_5-0_5B','AfriqueQwen3_5-4B-Instruct-v2','Tiny-Aya-Global','Crane-Swahili-Gemma-1B','SmolLM2-135M','KW5-230M','MORENA-1.5B']
LABELS=dict(zip(ORDER,['Qwen3-4B','Qwen3-1.7B','Qwen2.5-1.5B','Qwen2.5-0.5B','AfriqueQwen v2','Tiny Aya Global','Crane Gemma 1B','SmolLM2-135M','KW5-230M','MORENA-1.5B']))
TASKS=('official','ledger','separate')
CONTROLS=('source0','source1','ledger','separate','unknown')
def rows():
    scores=R.run_all()['panel']; assert set(scores)==set(ORDER)
    decoding=[]; arms=[]
    for model in ORDER:
        m=scores[model]
        for lang in ('en','sw'):
            for seed in R.SEEDS:
                g=m[str(seed)][lang];c=g['controls'];paired=g['paired'];cells=g['cells']
                row=dict(checkpoint=model,language=lang,seed=seed,qualified=g['qualified'],controls_correct=sum(c.values()),controls_n=20,**{f'control_{t}_correct':c[t] for t in CONTROLS},wrong_format=g['wrong_format'])
                for t in TASKS:
                    p=paired[t]; before=cells['0:0'][t];after=cells['0:1'][t]
                    assert after-before==p['gain']-p['loss'] and math.isclose(p['delta_pp'],100*(after-before)/24,abs_tol=1e-10)
                    row.update({f'{t}_no_cue_correct':before,f'{t}_mention_correct':after,f'{t}_n':24,f'{t}_gain':p['gain'],f'{t}_loss':p['loss'],f'{t}_delta_pp':p['delta_pp']})
                decoding.append(row)
                for arm,cell in cells.items():
                    scope,cue=map(int,arm.split(':')); arms.append(dict(checkpoint=model,language=lang,seed=seed,qualified=g['qualified'],scope=scope,cue=cue,worlds=24,**{k+'_correct':v for k,v in cell.items()}))
            sub=[x for x in decoding if x['checkpoint']==model and x['language']==lang];v=[x['ledger_delta_pp'] for x in sub];expected=m['seed_sensitivity'][lang];assert math.isclose(statistics.mean(v),expected['mean_pp'],abs_tol=1e-10) and math.isclose(statistics.stdev(v),expected['sample_sd_pp'],abs_tol=1e-10) and sum(x['qualified'] for x in sub)==expected['qualified']
    readouts=[]; deck=R.read(R.C/'seed_features_deck.json'); h=[r for r in deck if r['split']=='holdout']; assert len(h)==72
    dirs=sorted(R.P.glob('*.heads'))+sorted(R.CLOUD.glob('*_heads'))
    for d in dirs:
        cloud=d.name.endswith('_heads');model={'KW5_heads':'KW5-230M','MORENA_heads':'MORENA-1.5B'}.get(d.name,d.name.removesuffix('.heads'));assert model in ORDER
        p=d/('scores.json' if cloud else 'fit_scores.json'); j=R.read(p); result=j['rows' if cloud else 'result']; assert len(result)==10
        for r in result:
            pred=r['heldout_predictions'];assert len(pred)==len(h)
            row=dict(checkpoint=model,seed=r['seed'],label_permuted=r['shuffled'])
            for split in ('train','heldout'):
                for t in (*TASKS,'all'):
                    k,n=r[split][t]
                    if split=='heldout':
                        idx=[i for i,z in enumerate(h) if t=='all' or z['task']==t];assert len(idx)==n and sum(pred[i]==h[i]['label'] for i in idx)==k,(model,r['seed'],t)
                    row.update({f'{split}_{t}_correct':k,f'{split}_{t}_n':n})
            readouts.append(row)
    assert len(decoding)==100 and len(arms)==600 and len(readouts)==100
    readouts.sort(key=lambda x:(ORDER.index(x['checkpoint']),x['label_permuted'],x['seed']))
    return decoding, arms, readouts

def write_csv(path,values):
    with path.open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(values[0]));w.writeheader();w.writerows(values)
def main():
    r=ROOT/'results'; a,b,c=rows();
    for name,v in [('decoding_individual_seeds.csv',a),('decoding_seed_arm_counts.csv',b),('readout_individual_seeds.csv',c)]:
        write_csv(r/name,v);print(name,len(v))
if __name__=='__main__': main()