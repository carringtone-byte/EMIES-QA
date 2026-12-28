"""Rebuild the presentation notebook from its frozen executable cells and narrative."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'notebooks'
nb=json.loads((D/'ACME_Paper_III_Standalone_Colab.ipynb').read_text(encoding='utf8'))
narrative=json.loads((D/'narrative.json').read_text(encoding='utf8'))
for i,s in narrative.items():
    assert nb['cells'][int(i)]['cell_type']=='markdown'
    nb['cells'][int(i)]['source']=s
(D/'evidence_scope_demo.ipynb').write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n',encoding='utf8',newline='\n')
