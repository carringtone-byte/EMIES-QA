import gzip, json, unittest
from pathlib import Path
import reproduce as R
import run_demo as demo
ROOT=R.ROOT
class TestPortableRelease(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.deck=R.read(R.C/'kisw_fresh_digit_deck.json')
        cls.archive={r['id']:r for r in R.jsonl(R.P/'Qwen2_5-0_5B.primary.jsonl')}
    def test_demo_subset_matches_reference(self):
        rows=demo.select(self.deck); self.assertEqual(len(rows),136)
        self.assertEqual(len(demo.select(self.deck,True)),904)
        actual=demo.summarize(rows,[self.archive[d['id']] for d in rows])
        self.assertTrue(actual['en']['qualified']); self.assertFalse(actual['sw']['qualified'])
        self.assertEqual((actual['en']['neutral'],actual['en']['mention']),(2,0))
        self.assertEqual((actual['sw']['neutral'],actual['sw']['mention']),(3,3))
    def test_fresh_windows_evidence(self):
        v=ROOT/'validation/windows_vulkan_release_check'; fresh=R.jsonl(v/'fresh_outputs.jsonl'); rows=demo.select(self.deck)
        ref=[self.archive[d['id']] for d in rows]; report=R.read(v/'summary.json')
        self.assertEqual(len(fresh),136);self.assertEqual([d['id'] for d in rows],[d['id'] for d in fresh])
        self.assertEqual([(d['raw'],d['stop'],d['render_sha']) for d in fresh],[(d['raw'],d['stop'],d['render_sha']) for d in ref])
        self.assertEqual(report['fresh'],demo.summarize(rows,fresh)); self.assertEqual(report['exact_raw_and_stop_matches'],136)
    def test_export_counts_and_keys(self):
        for name,n in [('transcripts.jsonl.gz',57260),('matched_native_transcripts.jsonl.gz',904)]:
            with self.subTest(name=name),gzip.open(ROOT/'data'/name,'rt',encoding='utf8') as f:
                rows=[json.loads(x) for x in f];self.assertEqual(len(rows),n)
                keys=[(d['assay'],d['checkpoint'],str(d['mode']),d['row_id']) for d in rows]
                self.assertEqual(len(set(keys)),n)
    def test_embedded_notebook_contract(self):
        nb=R.read(ROOT/'notebooks/ACME_Paper_III_Standalone_Colab.ipynb');self.assertEqual(nb['nbformat'],4)
        scope={}; exec(''.join(nb['cells'][1]['source']),scope);exec(''.join(nb['cells'][2]['source']),scope)
        self.assertEqual(scope['DECK'],self.deck);self.assertEqual({r['id']:r for r in scope['ARCHIVED_QWEN05']},self.archive)
        self.assertEqual(scope['ARCHIVED_SCORES'],R.read(ROOT/'results/reproduced_scores.json'))
        self.assertEqual(len(scope['ARCHIVED_SCORES']['panel']),10)
        self.assertIn('Two Haki marketing staff members',''.join(nb['cells'][0]['source']))
    def test_manifest_has_every_evidence_file(self):
        names={l.split('  ',1)[1] for l in (ROOT/'ARCHIVE_SHA256SUMS.txt').read_text(encoding='utf8').splitlines()}
        files={f.relative_to(ROOT).as_posix() for d in ('archive','validation','data') for f in (ROOT/d).rglob('*') if f.is_file() and f.suffix!='.pyc' and '__pycache__' not in f.parts}
        self.assertEqual(names,files)
if __name__=='__main__':unittest.main()