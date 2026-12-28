"""Prospective E2 compute fallback selection: select an interpretable PAIR, not an arm."""
import argparse,csv,json,pathlib,hashlib
from generate import D,EXTRAS
PAIRS=[('existing_numeric','absent_numeric'),('existing_nonnumeric','absent_nonnumeric'),('existing_numeric','existing_nonnumeric'),('absent_numeric','absent_nonnumeric'),('ledger_mention','generic_label'),('existing_numeric','generic_label')]
MAP={'existing_numeric':'numeric_present','absent_numeric':'numeric_absent','existing_nonnumeric':'nonnumeric_present','absent_nonnumeric':'nonnumeric_absent'}
def choose(path):
    rows=list(csv.DictReader(path.open(encoding='utf-8-sig')))
    vals={}
    for v in rows:
        k=v['arm'],v['reference']
        if v['model']=='Qwen3-4B' and v['language']=='sw' and v['seed']=='greedy' and v['task']=='ledger' and v['exact_token_match'].lower()=='false' and k in PAIRS:
            if k in vals:raise RuntimeError('Duplicate Experiment 1 contrast')
            counts=json.loads(v['family_delta_counts']);ns=json.loads(v['family_paired_n'])
            assert len(counts)==len(ns)==4 and sum(ns.values())==24 and set(ns.values())=={6},'Incomplete E1 contrast'
            vals[k]=dict(family_macro_pp=sum(100*counts[f]/ns[f] for f in counts)/len(counts),family_delta_counts=counts,n=ns,paired_gain=int(v['gain']),paired_loss=int(v['loss']))
    assert set(vals)==set(PAIRS),'Wait for all eligible E1 contrasts to complete'
    a,b=max(PAIRS,key=lambda p:abs(vals[p]['family_macro_pp'])) # stable declared-order tie-break
    extras=['neutral_paraphrase',MAP.get(a,a),MAP.get(b,b)]
    assert set(extras)<=set(EXTRAS)
    return dict(status='FALLBACK ONLY: choose all controls if feasible',analysis_file=path.name,analysis_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),primary='greedy Qwen3-4B Kiswahili ledger all 24 worlds, equal family means; rank absolute a-minus-b effect',eligible_contrasts=[dict(arm_a=k[0],arm_b=k[1],**vals[k]) for k in PAIRS],selected_pair=[a,b],exp2_extras=extras)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--input',default=str(D.parent/'exp1'/'analysis'/'paired_contrasts.csv'));p.add_argument('--output',default=str(D/'fallback_controls.json'));x=p.parse_args()
    report=choose(pathlib.Path(x.input));pathlib.Path(x.output).write_text(json.dumps(report,indent=2)+'\n',encoding='utf8');print(json.dumps(report,indent=2))

