import csv,unittest
import export_seed_results as E
class TestSeedExports(unittest.TestCase):
    def test_exact_seed_exports(self):
        dec,arms,heads=E.rows()
        for name,records in [('decoding_individual_seeds.csv',dec),('decoding_seed_arm_counts.csv',arms),('readout_individual_seeds.csv',heads)]:
            with self.subTest(name=name),(E.ROOT/'results'/name).open(encoding='utf8',newline='') as f:
                self.assertEqual(list(csv.DictReader(f)),[{k:str(v) for k,v in r.items()} for r in records])
    def test_named_seed_values(self):
        dec,_,heads=E.rows()
        q=[r for r in dec if r['checkpoint']=='Qwen3-4B' and r['language']=='sw']
        self.assertEqual([r['seed'] for r in q],[17,29,43,71,101])
        self.assertEqual([r['ledger_no_cue_correct'] for r in q],[18,17,17,17,17]); self.assertEqual([r['ledger_mention_correct'] for r in q],[0,0,0,0,1])
        self.assertTrue(all(r['qualified'] for r in q)); self.assertEqual(len(heads),100)
if __name__=='__main__': unittest.main()