"""Independently recompute native cloud-grid coverage, controls, and family-macro score fidelity."""
from pathlib import Path
from collections import Counter,defaultdict
from statistics import mean
import json,math
ROOT=Path(__file__).resolve().parent/'archive/cloud/native_patch'
METHODS=['signed','local','norm','local_compute_sensitivity']
def lse(vals):
    a=max(vals);return a+math.log(sum(math.exp(v-a) for v in vals))
def audit():
    summary={}; all_measured=0; all_excluded=0
    saved=json.loads((ROOT/'SUMMARY.json').read_text(encoding='utf8'))
    for p in sorted(ROOT.glob('*_grid.jsonl')):
        rows=[json.loads(l) for l in p.read_text(encoding='utf8').splitlines()]
        assert len(rows)==16 and len({x['root'] for x in rows})==16
        cov=Counter(); fam=defaultdict(list); closure=[]; controls=[]; parity=[]
        for r in rows:
            cov[','.join((r['lang'],r['split'],r['status']))]+=1
            if r['status']!='measured':
                assert r['status']=='unaligned_lengths' and r['lengths'][0]!=r['lengths'][1]
                all_excluded+=1; continue
            all_measured+=1
            assert r['lengths'][0]==r['lengths'][1] and set(d['direction'] for d in r['replays'])=={0,1}
            for i,logp in enumerate(r['candidate_logp']):
                val=logp[r['gold']]-lse([v for k,v in logp.items() if k!=r['gold']])
                assert abs(val-r['score'][i])<1e-5
            for d in r['replays']:
                controls.append(max(abs(d['identity']-r['score'][d['direction']]),abs(d['full']-d['full_expected'])))
                parity.append(max(d.get('suffix_parity',{}).values(),default=0))
                closure.append(d['absolute_closure'])
                for m in METHODS:
                    z=d['results'][m]
                    assert z['unique_exact_patches']==(27 if m=='local_compute_sensitivity' else 21)
                    assert len(z['selected'])==3 and len(set(z['selected']))==3
                    assert set(z['selected'])<=set(z['shortlist'])
                    loss=abs(z['margin']-d['prompt_only_full'])
                    assert abs(loss-z['error'])<1e-7
                    fam[(r['lang'],r['split'],m,r['family'])].append(loss)
        grouped=defaultdict(list)
        for (l,s,m,f),v in fam.items():grouped[','.join((l,s,m))].append(mean(v))
        res=dict(n_pairs=len(rows),coverage=dict(cov),family_macro_reciprocal_abs_error={k:dict(mean=mean(v),n_families=len(v)) for k,v in grouped.items()},max_absolute_closure=max(closure,default=None),max_control_abs_error=max(controls,default=None),max_suffix_parity=max(parity,default=None))
        assert res['coverage']==saved[p.stem]['coverage']
        for k,v in res['family_macro_reciprocal_abs_error'].items():assert abs(v['mean']-saved[p.stem]['family_macro_reciprocal_abs_error'][k]['mean'])<1e-7
        summary[p.stem]=res
    assert (all_measured,all_excluded)==(58,38)
    assert len(summary)==6
    return summary
if __name__=='__main__':
    s=audit();print(json.dumps(s,indent=2))

