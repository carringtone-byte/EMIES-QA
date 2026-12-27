import hashlib,json,time
from pathlib import Path
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
nb=json.loads(Path('notebooks/ACME_Paper_III_Standalone_Colab.ipynb').read_text())
ns={}
for i in (1,2): exec(''.join(nb['cells'][i]['source']),ns)
src=''.join(next(c['source'] for c in nb['cells'] if c['cell_type']=='code' and 'def demonstrate(model, tok' in ''.join(c['source'])))
assert src.count('width=10 if name==')==1
# Reduced smoke budget only: one midpoint and one greedy addition, wider local two instead of ten.
src=src.replace('width=10 if name==','width=2 if name==')
exec(src,ns)
p=Path('models/qwen05'); rev=(p/'revision.txt').read_text().strip(); assert '7ae557604adf67be50417f59c2c2f167def9a775' in rev
with (p/'model.safetensors').open('rb') as f: sha=hashlib.file_digest(f,'sha256').hexdigest()
assert sha==(p/'weight.sha256').read_text().split()[0]
torch.set_num_threads(4); torch.manual_seed(713)
tok=AutoTokenizer.from_pretrained(p,local_files_only=True,trust_remote_code=False)
m=AutoModelForCausalLM.from_pretrained(p,local_files_only=True,dtype=torch.float32,attn_implementation='eager',trust_remote_code=False).to('cpu').eval()
print('START REDUCED SMOKE',time.strftime('%H:%M:%S'),torch.__version__,flush=True)
t0=time.monotonic(); r=ns['demonstrate'](m,tok,ns['DECK'],ns['EX'],nodes=1,shortlist=1,k=1)
r['validation_scope']={'reduced_smoke':True,'nodes':1,'shortlist':1,'wider_local_shortlist':2,'k':1,'native_revision':rev,'native_sha256':sha,'torch':torch.__version__,'elapsed_s':time.monotonic()-t0,'note':'Full notebook eight-node three-position run interrupted by cloud shutdown; not a full selector comparison.'}
Path('native_quick_validation.json').write_text(json.dumps(r,indent=2));print({k:v for k,v in r.items() if k not in ('directions','token_text')},flush=True)
for d in r.get('directions',[]):print('direction',d['recipient'],'closure',d['closure_residual'],'methods',d['methods'],flush=True)
