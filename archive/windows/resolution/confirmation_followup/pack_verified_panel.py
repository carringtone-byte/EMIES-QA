from pathlib import Path
import hashlib,json,zipfile
p=Path('primary_model_panel')
def sha(b):return hashlib.sha256(b).hexdigest()
panel=json.loads((p/'combined_model_panel.json').read_text(encoding='utf-8-sig'))
assert len(panel)==10 and all(len(x['samples'])==5 and x['heads'] for x in panel.values())
mods=sorted(x.name.removesuffix('.primary.jsonl') for x in p.glob('*.primary.jsonl'))
assert len(mods)==8
src=['kisw_fresh_digit_deck.json','seed_features_deck.json','run_primary_model_panel.py','fit_model_panel_heads.py','continue_model_panel.py','render_model_panel_tables.py','audit_model_panel_pairs.py','audit_model_panel_sources.py','summarize_model_panel.py','kisw_fresh_digit.py','kisw_fresh_digit_score.py','assemble_main_panel_paper.py','pack_verified_panel.py','verify_windows_model_panel.py']
fs=[Path(f) for f in src]
for m in mods:
    primary=p/f'{m}.primary.jsonl'
    samples=p/f'{m}.samples.jsonl'
    for f,expected in [(primary,904),(samples,4520)]:
        rows=[json.loads(line) for line in f.read_text(encoding='utf-8-sig').splitlines()]
        assert len(rows)==expected,(f,len(rows))
    fs += [primary,samples,*[p/f'{m}.{f}' for f in ('primary.scores.json','samples.scores.json','runtime.json')]]
    hd=p/f'{m}.heads'
    fit=hd/'fit_scores.json'
    assert fit.is_file() and len(list(hd.glob('*.npz')))==11,m
    fs += [fit,*sorted(hd.glob('*.npz')),*hd.glob('engine.json')]
fs += [p/f for f in ('cloud_panel_normalized.json','combined_model_panel.json','model-panel-lock.json','seed-training-protocol.json','qwen3-4b_prior_replay.json','windows_ledger_answer_sources.json','windows_primary_paired_family_audit.json','paper_panel_methods_working.tex','primary_panel_table.tex','primary_panel_seedtable.tex','primary_panel_allarms.tex','paired_source_paragraph.tex','README_PANEL.md')]
name='Paper_III_Windows_Panel_Reproducibility.zip'
with zipfile.ZipFile(name,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    lines=[]
    for f in fs:
        b=f.read_bytes()
        z.writestr(f.as_posix(),b)
        lines.append(f'{sha(b)}  {f.as_posix()}')
    z.writestr('SHA256SUMS.txt','\n'.join(lines)+'\n')
with zipfile.ZipFile(name) as z:
    assert not z.testzip()
    assert len(z.namelist())==len(fs)+1
    assert all(sha(z.read(line[66:]))==line[:64] for line in z.read('SHA256SUMS.txt').decode().splitlines())
print(name,len(fs),Path(name).stat().st_size,sha(Path(name).read_bytes()))
