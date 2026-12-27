import urllib.request as U,concurrent.futures as F,pathlib as P,sys,time,hashlib
D=P.Path(__file__).parent/'panel_weights'
links={
'Aya':('https://huggingface.co/CohereLabs/tiny-aya-global-GGUF/resolve/863e8e2ab8b55b48ed24375a1568deb40a7ff927/tiny-aya-global-q4_k_m.gguf',2143977056,'d01d995272af305b2b843efcff8a10cf9869cf53e764cb72b0e91b777484570a'),
'Crane':('https://huggingface.co/CraneAILabs/swahili-gemma-1b-GGUF/resolve/5b5c026013dad452e71c1d51ef81065b0ecae6ec/Q4_K_M/swahili-gemma-1b-q4_k_m.gguf',806057856,None)}
chunk=8*1024**2
for name in sys.argv[1:] or ('Aya','Crane'):
 url,n,expected=links[name]
 dest=D/(name+'.gguf'); tmp=D/(name+'.gguf.part')
 if dest.exists():continue
 def part(start):
  end=min(start+chunk,n)-1
  for attempt in range(4):
   try:
    q=U.Request(url+'?download=true&part='+str(start),headers={'Range':f'bytes={start}-{end}'})
    with U.urlopen(q,timeout=70) as r:
     assert r.status==206,(start,r.status)
     assert r.headers.get('Content-Range')==f'bytes {start}-{end}/{n}',r.headers.get('Content-Range')
     data=r.read()
     assert len(data)==end-start+1
    return data
   except Exception as e:
    if attempt==3:raise
    time.sleep(2+2*attempt)
 start=tmp.stat().st_size if tmp.exists() else 0
 assert 0<=start<=n
 print('Download',name,start,n,flush=True)
 with tmp.open('ab',buffering=0) as out,F.ThreadPoolExecutor(max_workers=4) as pool:
  while start<n:
   starts=list(range(start,min(start+4*chunk,n),chunk))
   for index,data in zip(starts,pool.map(part,starts)):
    if index==0:assert data[:4]==b'GGUF'
    out.write(data);start+=len(data)
    if start%(64*1024**2)==0 or start==n:print(name,start,n,flush=True)
 assert tmp.stat().st_size==n
 with tmp.open('rb') as f: sha=hashlib.file_digest(f,'sha256').hexdigest()
 if expected:assert sha==expected,(name,sha)
 tmp.replace(dest)
 print(name,'complete',sha,flush=True)


