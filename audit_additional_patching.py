"""Rescore Windows native common-mask and quantized first-token-margin strata separately."""
import json, statistics
from reproduce import C, jsonl, read
def main():
    q={}
    for tag in ('Qwen3-4B','AfriqueQwen3_5-4B-Instruct-v2'):
        rows=jsonl(C/'signed_panel_results'/f'{tag}.gguf-whole-answer-heldout.jsonl')
        assert len(rows)==8 and len({r['id'] for r in rows})==8
        measured=[r for r in rows if r['status']=='measured']
        assert len(measured)==4 and all(r['lang']=='en' and r['full_identity_pass'] for r in measured)
        assert all(r['lang']=='sw' for r in rows if r['status']!='measured')
        out={'measured':4,'excluded':4,'endpoint_correct':sum(v==r['gold'] for r in measured for v in r['generated_endpoint']),'full_correct':sum(v==r['gold'] for r in measured for v in r['generated_full']),'methods':{}}
        for r in measured:
            assert r['generated_self']==r['generated_endpoint']
            assert max(abs(v-w) for v,w in zip(r['self'],r['endpoint']))<=.002
            assert max(abs(v-w) for v,w in zip(r['full'],r['endpoint'][::-1]))<=.002
        for m in ('cue_all','cue_first3','final3','norm_top3','preceding_span'):
            errors=[abs(v-w) for r in measured for v,w in zip(r['patches'][m]['margin'],r['full'])]
            out['methods'][m]={'correct':sum(v==r['gold'] for r in measured for v in r['patches'][m]['digits']),'changed':sum(v!=w for r in measured for v,w in zip(r['patches'][m]['digits'],r['generated_endpoint'])),'mean_first_token_margin_abs_error':statistics.mean(errors)}
        q[tag]=out
    assert q['Qwen3-4B']['endpoint_correct']==2 and q['Qwen3-4B']['methods']['final3']['correct']==3
    assert q['AfriqueQwen3_5-4B-Instruct-v2']['endpoint_correct']==8
    p=C/'patch_v2'
    aya=jsonl(p/'aya_v2_suffix_restart_battery.jsonl')+jsonl(p/'aya_v2_durable_recovery.jsonl')
    assert len(aya)==len({r['id'] for r in aya})==16
    measured=[r for r in aya if r['status']=='measured']; held=[r for r in measured if r['split']=='heldout' and r['lang']=='en']
    assert len(measured)==6 and len(held)==4
    assert all(r['generation']['identity_controls_pass'] for r in measured)
    ma={m:statistics.mean(r['finalists'][m]['error'] for r in held) for m in held[0]['finalists']}
    orig=read(p/'AYA_FINAL_VERIFICATION.json')
    assert all(abs(v-orig['heldout_mean_mae'][m])<1e-10 for m,v in ma.items())
    correct=[all(a==r['golda'] for a in r['generation']['endpoint']) for r in held]
    assert sum(correct)==2
    for r in held:
        assert all(v['complete_outputs']==r['generation']['endpoint'] for v in r['finalists'].values())
    return {'quantized_4B':q,'tiny_aya_native':{'adjudicated':16,'measured':6,'excluded':10,'heldout_en':4,'heldout_mae':ma,'correct_endpoint_pairs':sum(correct),'repair_pairs':0}}
if __name__=='__main__':print(json.dumps(main(),indent=2))

