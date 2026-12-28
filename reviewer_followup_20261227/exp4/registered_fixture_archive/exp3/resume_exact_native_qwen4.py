"""Resumable official pinned native Qwen3-4B fetch, PRIVATE PREPARED ONLY.
Run only after explicit owner authorization for large transfer and D: writes.
No large transfer occurs on import. Verify all publisher LFS SHA-256/Git blobs,
preserve old partial cache, never treat partial bytes as complete.
"""
from pathlib import Path
import argparse,hashlib,json,re,subprocess,shutil,time,os
from urllib.parse import quote

def valid(path,meta):
 if not path.is_file() or path.stat().st_size!=meta['size']:return False
 with path.open('rb') as f:
  if meta.get('lfs'):return hashlib.file_digest(f,'sha256').hexdigest()==meta['lfs']['sha256']
  h=hashlib.sha1(f"blob {meta['size']}\0".encode());h.update(f.read());return h.hexdigest()==meta['blobId']
def match_range(headers,start,end,total):
 if not headers.is_file():return False
 s=headers.read_text(encoding='utf8',errors='ignore')
 return bool(re.search(rf'^content-range:\s*bytes {start}-{end}/{total}\s*$',s,re.I|re.M))
def get_piece(url,part,headers,st,en,total,retries=4):
 for k in range(retries):
  cmd=['curl.exe','--fail','--silent','--show-error','--location','--max-time','180','--range',f'{st}-{en}','--max-filesize',str(en-st+1),'--dump-header',str(headers),'--output',str(part),url+f'&offset={st}']
  r=subprocess.run(cmd,capture_output=True,text=True)
  if r.returncode==0 and part.is_file() and part.stat().st_size==en-st+1 and match_range(headers,st,en,total):return
  print('range retry',k+1,st,en,'exit',r.returncode,flush=True);time.sleep(3*(k+1))
 raise RuntimeError(f'Range failed {st}-{en}; resumable prefix retained')
def main():
 p=argparse.ArgumentParser();p.add_argument('--manifest',required=True);p.add_argument('--dest',required=True);p.add_argument('--partials',required=True);p.add_argument('--small-cache',required=True);p.add_argument('--chunk-mib',type=int,default=4);p.add_argument('--authorized-large-download',action='store_true')
 args=p.parse_args()
 if not args.authorized_large_download:raise SystemExit('Large model transfer requires explicit active user approval')
 pin=json.loads(Path(args.manifest).read_text(encoding='utf8'));assert pin['repo']=='Qwen/Qwen3-4B' and pin['revision']=='1cfa9a7208912126459214e8b04321603b3df60c'
 d=Path(args.dest);partials=Path(args.partials);small=Path(args.small_cache)
 assert d.resolve().drive.upper()=='D:' and partials.resolve().drive.upper()=='D:'
 d.mkdir(parents=True,exist_ok=True);chunks=d/'validated_chunks';chunks.mkdir(exist_ok=True)
 chunk=args.chunk_mib*1024**2;assert 1*1024**2<=chunk<=16*1024**2
 total=sum(x['size'] for x in pin['files']);print('Pinned model bytes',total,'destination',d,flush=True)
 for meta in pin['files']:
  name=meta['rfilename'];dest=d/name;size=meta['size'];base='https'+'://huggingface.co/'+pin['repo']+'/resolve/'+pin['revision']+'/'+quote(name)+'?download=true'
  if valid(dest,meta):print('already verified',name,flush=True);continue
  if dest.exists():raise RuntimeError(f'Complete-named file {name} failed checksum; manual review before overwrite')
  if valid(small/name,meta):shutil.copyfile(small/name,dest);assert valid(dest,meta);print('verified local metadata',name,flush=True);continue
  if size<4*1024**2:
   part=d/(name+'.part')
   subprocess.run(['curl.exe','--fail','--silent','--show-error','--location','--retry','2','--max-time','300','--output',str(part),base],check=True)
   if not valid(part,meta):raise RuntimeError(f'Full checksum failed {name}, preserve bytes')
   os.replace(part,dest);print('verified metadata/tokenizer',name,flush=True);continue
  part=d/(name+'.range.part');old=partials/(name+'.range.part')
  if not part.exists() and old.is_file():
   check_size=old.stat().st_size
   if check_size>size:raise RuntimeError('Existing old partial oversized')
   shutil.copyfile(old,part);print('preserved/copied old partial',name,check_size,flush=True)
  if not part.exists():part.touch()
  offset=part.stat().st_size
  if offset>size:raise RuntimeError('Existing resume partial oversized')
  tic=time.monotonic();startoff=offset
  with part.open('ab',buffering=0) as out:
   while offset<size:
    # Earlier run used 16 MiB chunks. Reuse full independently range-validated
    # contiguous old cache piece if present; incomplete pieces never appended.
    new_piece=None; range_start=offset
    old_piece=partials/(name+'.range.part.piece.'+str(offset));old_hdr=partials/(name+'.range.part.header.'+str(offset))
    og_end=min(offset+16*1024**2,size)-1
    if old_piece.is_file() and old_piece.stat().st_size==og_end-offset+1 and match_range(old_hdr,offset,og_end,size):
     data=old_piece.read_bytes();source='old_verified_range'
    else:
     # Align to next historical piece boundary if inside an old chunk to preserve reuse.
     end=min(offset+chunk-1,size-1)
     boundaries=sorted(int(x.name.split('.')[-1]) for x in partials.glob(name+'.range.part.piece.*') if x.name.split('.')[-1].isdigit() and offset<int(x.name.split('.')[-1])<=end)
     if boundaries:end=boundaries[0]-1
     xp=chunks/(name+'.piece.'+str(offset));xh=chunks/(name+'.header.'+str(offset))
     if not (xp.is_file() and xp.stat().st_size==end-offset+1 and match_range(xh,offset,end,size)):get_piece(base,xp,xh,offset,end,size)
     data=xp.read_bytes();source='new_range';new_piece=xp
    out.write(data);os.fsync(out.fileno());offset+=len(data)
    speed=(offset-startoff)/max(time.monotonic()-tic,.001);remain=(size-offset)/max(speed,.001)
    print(name,offset,size,source,'session_Bps',round(speed),'remaining_shard_s',round(remain),flush=True)
    # A verified new piece is now durably appended; avoid duplicate temporary
    # multi-GB cache while retaining original historical pieces and range headers.
    with (d/'range_ledger.jsonl').open('a',encoding='utf8') as led:
     led.write(json.dumps(dict(file=name,start=range_start,end=offset-1,sha256=hashlib.sha256(data).hexdigest(),source=source))+'\n');led.flush();os.fsync(led.fileno())
    if new_piece is not None:
     assert new_piece.resolve().parent==chunks.resolve() and new_piece.name.startswith(name+'.piece.')
     new_piece.unlink()
  if not valid(part,meta):raise RuntimeError(f'Final LFS SHA mismatch {name}; preserve all partial/cache, no automatic multi-GB re-download')
  os.replace(part,dest);print('VERIFIED FULL SHARD',name,meta['lfs']['sha256'],flush=True)
 for m in pin['files']:assert valid(d/m['rfilename'],m)
 (d/'download_verified.json').write_text(json.dumps(pin,indent=2),encoding='utf8');print('ALL PUBLISHER FILE HASHES VERIFIED',pin['revision'],flush=True)
if __name__=='__main__':main()


