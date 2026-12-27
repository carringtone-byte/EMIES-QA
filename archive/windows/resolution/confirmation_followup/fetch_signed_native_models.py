"""Fetch only public native checkpoints, pinned by API revision and LFS digest."""
import hashlib,json,os,pathlib,re,subprocess,sys,concurrent.futures,time
from urllib.parse import quote
ROOT=pathlib.Path(__file__).resolve().parent/'signed_native_models'
MODELS={'qwen4':'Qwen/Qwen3-4B','afrique':'McGill-NLP/AfriqueQwen3.5-4B-Instruct-v2'}
ROOT.mkdir(exist_ok=True)
def curl(*args):
 return subprocess.run(['curl.exe','--fail','--silent','--show-error','--location','--retry','3',*args],check=True,capture_output=True).stdout

def ranged(url,part,n):
 chunk=16*1024**2
 start=part.stat().st_size if part.exists() else 0
 def take(off):
  end=min(off+chunk,n)-1
  piece=part.with_name(part.name+'.piece.'+str(off))
  header=part.with_name(part.name+'.header.'+str(off))
  for attempt in range(4):
   try:
    curl('--max-time','90','--range',f'{off}-{end}','--dump-header',str(header),'--output',str(piece),url+f'&offset={off}')
    h=header.read_text(errors='replace')
    if re.search(rf'^content-range:\s*bytes {off}-{end}/{n}\s*$',h,re.I|re.M) and piece.stat().st_size==end-off+1:
     return piece,header
   except subprocess.CalledProcessError as e:print('retry range',off,e.returncode,(e.stderr or b'')[-400:].decode(errors='replace'),flush=True)
   time.sleep(attempt*2)
  raise RuntimeError((url,off,end))
 with part.open('ab',buffering=0) as out, concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
  off=start
  while off<n:
   jobs=list(range(off,min(off+chunk*5,n),chunk))
   for i,(piece,header) in zip(jobs,pool.map(take,jobs)):
    assert i==off
    b=piece.read_bytes();out.write(b);off+=len(b)
    piece.unlink();header.unlink()
   print(part.name,off,n,flush=True)

for label in sys.argv[1:]:
 repo=MODELS[label]; folder=ROOT/label; folder.mkdir(exist_ok=True)
 manifest=folder/'download_pin.json'
 if manifest.exists():meta=json.loads(manifest.read_text(encoding='utf8'))
 else:
  d=json.loads(curl('--max-time','70','https://huggingface.co/api/models/'+repo+'?blobs=true'))
  assert d['id'].casefold()==repo.casefold() and re.fullmatch('[0-9a-f]{40}',d['sha'])
  allow={'config.json','generation_config.json','model.safetensors.index.json','tokenizer.json','tokenizer_config.json','special_tokens_map.json','vocab.json','merges.txt','chat_template.jinja','added_tokens.json','tokenizer.model'}
  files=[f for f in d['siblings'] if f['rfilename'] in allow or re.fullmatch(r'model(?:-\d+-of-\d+)?\.safetensors',f['rfilename'])]
  assert {'config.json','tokenizer_config.json'}<=set(f['rfilename'] for f in files)
  assert any(f['rfilename'].endswith('.safetensors') for f in files)
  meta=dict(repo=repo,revision=d['sha'],files=files)
  manifest.write_text(json.dumps(meta,indent=2),encoding='utf8')
 for f in meta['files']:
  name=f['rfilename'];dest=folder/name
  if f.get('lfs'): assert f['lfs'].get('sha256')
  def valid(p):
   if not p.is_file() or p.stat().st_size!=f['size']:return False
   with p.open('rb') as fp:
    if f.get('lfs'):
     return hashlib.file_digest(fp,'sha256').hexdigest()==f['lfs']['sha256']
    h=hashlib.sha1(b'blob '+str(f['size']).encode()+b'\0');h.update(fp.read())
    return h.hexdigest()==f['blobId']
  if valid(dest):print(label,name,'already verified',flush=True);continue
  part=folder/(name+('.range.part' if f['size']>67108864 else '.part'))
  if not valid(part):
   url='https://huggingface.co/'+repo+'/resolve/'+meta['revision']+'/'+quote(name)
   pos=part.stat().st_size if part.exists() else 0
   if pos>=f['size']:raise RuntimeError(f'Hash mismatch on full bytes {part}')
   if f['size']>67108864:ranged(url+'?download=true',part,f['size'])
   else:curl('--max-time','120','--continue-at','-','--output',str(part),url)
  if not valid(part):raise RuntimeError(f'Hash/size mismatch {part}')
  os.replace(part,dest);print(label,name,'verified',flush=True)
 (folder/'download_verified.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
 print(label,meta['revision'],'all files verified',flush=True)
