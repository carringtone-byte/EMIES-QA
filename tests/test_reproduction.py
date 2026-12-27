import unittest
import json
import audit_native_patching
import audit_additional_patching
import reproduce as r
class TestArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.results=r.run_all()
    def test_complete_saved_results(self):
        expected=json.loads((r.ROOT/'results/reproduced_scores.json').read_text(encoding='utf-8-sig'))
        self.assertEqual(self.results,expected)
    def test_mechanistic_saved_results(self):
        for name,result in [('results/native_patching_rescore.json',audit_native_patching.audit()),('results/additional_patching_rescore.json',audit_additional_patching.main())]:
            with self.subTest(name=name):
                expected=json.loads((r.ROOT/name).read_text(encoding='utf-8-sig'))
                self.assertEqual(result,expected)
    def test_baseline(self):
        b=self.results['experiments']['route']
        self.assertEqual(b['unrelated_unknown'],74)
        self.assertEqual(b['stock']['inactive']['correct'],32)
        self.assertEqual(b['stock']['quartets'],3)
    def test_qwen(self):
        q=self.results['panel']['Qwen3-4B']
        self.assertEqual(q['greedy']['sw']['cells']['0:0']['ledger'],17)
        self.assertEqual(q['greedy']['sw']['cells']['0:1']['ledger'],0)
        self.assertAlmostEqual(q['seed_sensitivity']['sw']['mean_pp'],-70.83333333,places=6)
    def test_qualification(self):
        q=self.results['panel']['Qwen2_5-0_5B']['greedy']
        self.assertTrue(q['en']['qualified'])
        self.assertFalse(q['sw']['qualified'])
    def test_complete_all_models(self):
        self.assertEqual(len(self.results['panel']),10)
        self.assertFalse(self.results['missing_raw_panel_models'])
        self.assertEqual(self.results['experiments']['matched_native_en']['whole']['parseable'],422)
        self.assertEqual(self.results['experiments']['matched_native_sw']['whole']['parseable'],3)
    def test_strict_parser(self):
        self.assertIsNone(r.parsed('42','limit',True))
        self.assertIsNone(r.parsed('42 cm','eos',True))
        self.assertIsNone(r.parsed('42.','eos',True))
        self.assertEqual(r.parsed('Unknown.','eos'),'unknown')
        self.assertEqual(r.parsed(' 42 ','word',True),'42')
if __name__=='__main__': unittest.main()

