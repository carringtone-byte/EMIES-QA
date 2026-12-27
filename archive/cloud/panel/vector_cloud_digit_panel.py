import torch,collections,sys,time,json,hashlib,copy
from run_cloud_digit_panel import Engine,deck,choose,MODES,D,dump,summarize

def prefill(e,zz):
 i=torch.tensor(zz,dtype=torch.long)
 if e.name=='KW5':
  orig=e.m.lm_head.forward
  e.m.lm_head.forward=lambda x:orig(x[:,-1:,:])
  try:z,_,p=e.m(i,use_cache=True)
  finally:e.m.lm_head.forward=orig
 else:
  v=e.m(i,use_cache=True,logits_to_keep=1)
  z,p=v.logits,v.past_key_values
 return z[:,-1].float(),p

def slice_cache(e,p,idx):
 idx=torch.tensor(idx,dtype=torch.long)
 if e.name=='KW5':
  return [{k:(v.index_select(0,idx) if isinstance(v,torch.Tensor) else v) for k,v in layer.items()} for layer in p]
 if e.name=='MORENA':
  return tuple(tuple(v.index_select(0,idx) for v in layer) for layer in p)
 q=copy.deepcopy(p);q.batch_select_indices(idx);return q

def output_group(e,group,first,cache):
 specs=[]
 keys={}
 for i,(r,pr,ids) in enumerate(group):
  for mode in MODES:
   g=None if mode=='greedy' else torch.Generator().manual_seed(mode)
   a=choose(first[i],sorted(e.valid),g)
   if len(e.valid[a])==1:keys[i,a]=None
   specs.append((i,r,pr,ids,mode,g,a))
 choices=list(keys)
 if choices:
  for pos in range(0,len(choices),24):
   mini=choices[pos:pos+24]
   cc=slice_cache(e,cache,[i for i,a in mini])
   input_ids=torch.tensor([[a] for i,a in mini],dtype=torch.long)
   if e.name=='KW5':
    z,_,_=e.m(input_ids,past=cc,use_cache=True)
    logits=z[:,-1].float()
   else:
    v=e.m(input_ids,past_key_values=cc,use_cache=True,logits_to_keep=1)
    logits=v.logits[:,-1].float()
   for i,item in enumerate(mini):keys[item]=logits[i]
 rows=collections.defaultdict(list)
 for i,r,pr,ids,mode,g,a in specs:
  s=e.valid[a];tokens=[a]
  if len(s)==1:
   b=choose(keys[i,a],sorted(e.one+list(e.eos)),g)
   tokens.append(b)
   if b not in e.eos:s+=e.valid[b]
  if tokens[-1] not in e.eos:tokens.append(min(e.eos))
  rows[r['id']].append(dict(id=r['id'],mode=mode,raw=s,stop='eos',parsed=True,correct=int(s==r['key']),tokens=tokens,input_tokens=len(ids),render_sha=hashlib.sha256(pr.encode()).hexdigest()))
 return rows

@torch.inference_mode()
def main():
 name=sys.argv[1]; threads=int(sys.argv[2]); stage=sys.argv[3]
 torch.set_num_threads(threads);torch.set_num_interop_threads(1)
 e=Engine(name,persist=False)
 origin=D/f'{name}_raw.jsonl'
 refs={(r['id'],r['mode']):r['raw'] for line in origin.read_text().splitlines() if (r:=json.loads(line))}
 serial_records=[json.loads(l) for l in origin.read_text().splitlines()]
 assert len(serial_records)%len(MODES)==0
 known={(x['id'],x['mode']):x for x in serial_records}
 incremental=D/f'{name}_raw_batched_partial.jsonl'
 alternate=[json.loads(l) for l in incremental.read_text().splitlines()] if stage=='resume' and incremental.exists() else []
 assert len(alternate)%len(MODES)==0
 arrived={(x['id'],x['mode']):x for x in alternate}
 assert not (known.keys() & arrived.keys())
 seen={r['id'] for r in serial_records+alternate}
 assert len(seen)*len(MODES)==len(known)+len(arrived)
 if stage=='resume':
  p=D/f'{name}_batch_test_audit.json'
  cert=json.loads(p.read_text())
  assert cert['n_comparisons']>=480 and not cert['differences']
  vcert=json.loads((D/f'{name}_batch_vector_test_audit.json').read_text())
  assert vcert['n_comparisons']>=480 and not vcert['differences']
  subset=[r for r in deck if r['id'] not in seen]
 else:subset=deck if stage=='full' else [r for r in deck if (r['id'],'greedy') in refs][:80]
 assert stage=='resume' or len(subset)>=40
 grouped=collections.defaultdict(list)
 for r in subset:
  pr,ids=e.prepare(r)
  grouped[len(ids)].append((r,pr,ids))
 out={}
 st=time.monotonic()
 incremental=D/f'{name}_raw_batched_partial.jsonl'
 with incremental.open('a' if stage in ('full','resume') else 'w',buffering=1) if stage in ('full','resume') else open('/dev/null','w') as f:
  for length, group in grouped.items():
   for j in range(0,len(group),4):
    group8=group[j:j+4]
    first,cache=prefill(e,[r[2] for r in group8])
    for rid,rr in output_group(e,group8,first,cache).items():
     out[rid]=rr
     f.write(''.join(json.dumps(y)+'\n' for y in rr))
     if len(out)%40==0: print(name,'batch',len(out),round(time.monotonic()-st,2),flush=True)
 diffs=[dict(id=r['id'],mode=r['mode'],serial=refs[r['id'],r['mode']],batched=r['raw']) for rows in out.values() for r in rows if (r['id'],r['mode']) in refs and refs[r['id'],r['mode']]!=r['raw']]
 audit=dict(model=name,stage=stage,rows=len(out),groups=len(grouped),elapsed=time.monotonic()-st,differences=diffs,n_comparisons=sum((r['id'],r['mode']) in refs for rows in out.values() for r in rows),greedy_diffs=sum(r['mode']=='greedy' for r in diffs))
 dump(D/f'{name}_batch_{stage}_audit.json',audit)
 print(audit)
 if stage=='resume':
  raw={**known,**arrived,**{(r['id'],r['mode']):r for values in out.values() for r in values}}
  assert len(raw)==len(deck)*len(MODES)
  tgt=D/f'{name}_raw_combined.jsonl'
  tgt.write_text(''.join(json.dumps(raw[r['id'],m])+'\n' for r in deck for m in MODES))
  dump(D/f'{name}_batch_provenance.json',dict(serial_rows=len(known)//len(MODES),batch_rows=(len(raw)-len(known))//len(MODES),parity_certificate=[f'{name}_batch_test_audit.json',f'{name}_batch_vector_test_audit.json'],equivalence='Exact raw answers in all six modes on 40 control and 40 core rows, not global floating-point identity; batch only evaluated previously unseen rows after certificate',checkpoint=e.rt['files']['model.safetensors'],unchanged_deck='a5f13f4febc0c9cb1a0d8c8f2bb426f20ab310c471d7ec463fd8377a930ee925'))
  print(summarize(tgt,name),flush=True)
 elif stage=='full':
  assert len(out)==len(deck)
  tgt=D/f'{name}_batched_raw.jsonl'
  tgt.write_text(''.join(json.dumps(y)+'\n' for r in deck for y in out[r['id']]))
  report=summarize(tgt,name+'_batched')
  print(report)
main()

