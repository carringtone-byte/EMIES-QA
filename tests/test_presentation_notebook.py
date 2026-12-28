import json
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

class TestPresentationNotebook(unittest.TestCase):
    def test_frozen_code_and_data(self):
        paths=[ROOT/'notebooks'/name for name in ('ACME_Paper_III_Standalone_Colab.ipynb','evidence_scope_demo.ipynb')]
        base,new=[json.loads(p.read_text(encoding='utf8')) for p in paths]
        self.assertEqual([c['source'] for c in base['cells'] if c['cell_type']=='code'],
                         [c['source'] for c in new['cells'] if c['cell_type']=='code'])
        scope={}
        for i in (1,2):
            exec(''.join(new['cells'][i]['source']),scope)
        self.assertEqual(len(scope['DECK']),904)
        self.assertEqual(len(scope['ARCHIVED_QWEN05']),904)
        self.assertEqual(len(scope['ARCHIVED_SCORES']['panel']),10)

if __name__=='__main__':
    unittest.main()
