import pathlib as P,sys,subprocess as S,concurrent.futures as F,time,hashlib,re
D=P.Path(__file__).parent/'panel_weights'
links={
'Aya':('https://huggingface.co/CohereLabs/tiny-aya-global-GGUF/resolve/863e8e2ab8b55b48ed24375a1568deb40a7ff927/tiny-aya-global-q4_k_m.gguf?download=true',2143977056,'d01d995272af305b2b843efcff8a10cf9869cf53e764cb72b0e91b777484570a'),
'Crane':('https://huggingface.co/CraneAILabs/swahili-gemma-1b-GGUF/resolve/5b5c026013dad452e71c1d51ef81065b0ecae6ec/Q4_K_M/swahili-gemma-1b-q4_k_m.gguf?download=true',806057856,None)}
chunk=16*1024**2
for name in sys.argv[1:] or ('Aya','Crane'):
 url,n,expected=links[name]
 dest=D/(name+'.gguf'); temp=D/(name+'.gguf.part')
 if dest.exists():continue
 def get(start):
  end=min(start+chunk,n)-1
  cache=D/(name+'.chunk.'+str(start))
  mh=D/(name+'.headers.'+str(start))
  for retries in range(4):
   p=S.run(['curl.exe','-sS','-L','--fail','--max-time','120','--range',f'{start}-{end}','--dump-header',str(mh),'--output',str(cache),url],capture_output=True)
   headers=mh.read_text(errors='replace') if mh.exists() else ''
   if p.returncode==0 and re.search(rf'^content-range:\s*bytes {start}-{end}/{n}\s*$',headers,re.I|re.M) and cache.stat().st_size==end-start+1:return cache,mh
   print('retry',name,start,retries,p.returncode,p.stderr.decode(errors='replace')[:200],flush=True)
   time.sleep(retries+1)
  raise RuntimeError((name,start))
 off=temp.stat().st_size if temp.exists() else 0
 assert 0<=off<=n
 print('start',name,off,n,flush=True)
 with temp.open('ab',buffering=0) as out,F.ThreadPoolExecutor(max_workers=5) as pool:
  while off<n:
   group=list(range(off,min(off+5*chunk,n),chunk))
   for at,(piece,hdr) in zip(group,pool.map(get,group)):
    assert at==off
    b=piece.read_bytes()
    if at==0:assert b[:4]==b'GGUF'
    out.write(b);off+=len(b)
    piece.unlink();hdr.unlink()
   print(name,off,n,flush=True)
 with temp.open('rb') as f: sha=hashlib.file_digest(f,'sha256').hexdigest()
 assert temp.stat().st_size==n
 if expected:assert sha==expected,(name,sha)
 temp.replace(dest);print('verified',name,sha,flush=True)

