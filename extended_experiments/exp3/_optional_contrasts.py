from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\run_exp3.py')
s=p.read_text(encoding='utf-8-sig')
q=s.replace("def main():\n p=argparse.ArgumentParser()","def main():\n global ARMS\n p=argparse.ArgumentParser()")
q=q.replace("p.add_argument('--stage',choices=", "p.add_argument('--contrast',default='original_none:original_mention',choices=['original_none:original_mention','original_none:neutral_paraphrase','generic_label:existing_numeric']);p.add_argument('--stage',choices=")
q=q.replace("args=p.parse_args()\n d=Path", "args=p.parse_args();ARMS=tuple(args.contrast.split(':'))\n d=Path")
q=q.replace("if (d/'lock.json').exists():assert json.loads((d/'lock.json').read_text())==lock", """if ARMS!=('original_none','original_mention'):
  lock['scope']='Exploratory secondary contrast '+args.contrast+'; length-aligned ledger worlds; no substitution for principal native gate.'
  lock['stage_protocol']=lock['stage_protocol'].replace('Native parity threshold negative effects both, <=.25 absolute delta discrepancy, >=.75 exact greedy response agreement.', 'Same exploratory contrast parity threshold; optional and cannot rescue principal gate.')
 if (d/'lock.json').exists():assert json.loads((d/'lock.json').read_text())==lock""")
q=q.replace("past=load_rows(results)","""versions=d/'implementation_versions.jsonl'
 with versions.open('a',encoding='utf8') as fv:
  fv.write(json.dumps(dict(stage=args.stage,implementation='causal-cache scan with teacher-forced candidate parity',run_sha=sha(__file__),runner_sha=sha(Path(__file__).with_name('native_runner.py')),args=vars(args)))+'\\n')
 past=load_rows(results)""")
q=q.replace("scope='Kiswahili original none vs original mention; ledger parity all 24 worlds. All same-length pairs eligible; prespecified priority four pairs f0,f1 with worlds 01,11 independent of outputs; 12 pairs total.',","scope='Kiswahili original none vs original mention; ledger parity all 24 worlds. All same-length pairs eligible; prespecified priority four pairs f0,f1 with worlds 01,11 independent of outputs; 12 pairs total.',")
# Keep the original primary lock field exactly unchanged; stage code versions saved in separate append-only file.
p.with_name('run_exp3_optimized.py').write_text(q,encoding='utf8')

