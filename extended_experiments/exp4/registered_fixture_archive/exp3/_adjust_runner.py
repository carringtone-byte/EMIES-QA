from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\native_runner.py')
s=p.read_text(encoding='utf-8-sig')
def repl(a,b):
 global s
 assert a in s,a
 s=s.replace(a,b)
repl("def __init__(self,model_dir,device='cpu',dtype='float32',threads=4):","def __init__(self,model_dir,device='cpu',dtype='float32',threads=4,candidate_batch=1,activation_dir=None,checkpoint_grad=False):")
repl("local_files_only=True,trust_remote_code=False,dtype=getattr(torch,dtype),attn_implementation='eager'","local_files_only=True,trust_remote_code=False,dtype=getattr(torch,dtype),attn_implementation='eager',low_cpu_mem_usage=True")
repl("self.model_dir=str(model_dir); self.dtype=dtype","self.model_dir=str(model_dir); self.dtype=dtype; self.candidate_batch=candidate_batch; self.activation_dir=Path(activation_dir) if activation_dir else None; self.checkpoint_grad=checkpoint_grad; self.serial=0")
repl("groups={l:dict(vals=vs,tail=torch.tensor([labels[v] for v in vs],device=self.dev,dtype=torch.long),input=torch.tensor([x+labels[v] for v in vs],device=self.dev,dtype=torch.long)) for l,vs in groups.items()}","groups={(l,i):dict(length=l,vals=vv,tail=torch.tensor([labels[v] for v in vv],device=self.dev,dtype=torch.long),input=torch.tensor([x+labels[v] for v in vv],device=self.dev,dtype=torch.long)) for l,vs in groups.items() for i in range(0,len(vs),self.candidate_batch) for vv in [vs[i:i+self.candidate_batch]]}")
repl("for l,g in e['groups'].items():","for key,g in e['groups'].items():\n            l=g['length']")
repl("states={j:{} for j in chosen};lp={}","states={j:{} for j in chosen};lp={}; runfolder=None\n        if self.activation_dir:\n            self.serial+=1;runfolder=self.activation_dir/f'{self.serial}_{e[\"prompt_sha\"][:12]}'\n            runfolder.mkdir(parents=True,exist_ok=True)")
repl("def mark(_,ar):states[j][l]=ar[0].detach().cpu().clone()","def mark(_,ar):\n                    h=ar[0].detach().cpu()\n                    if runfolder:\n                        dest=runfolder/f'cut{j}_len{l}_batch{key[1]}.pt'; torch.save(h,dest); states[j][key]=dest\n                    else: states[j][key]=h.clone()")
repl("base=states[cut][l].to(self.dev)","base=self.load_state(states[cut][key])")
repl("xx=full_source[cut][l].to(self.dev)","xx=self.load_state(full_source[cut][key])")
repl("    def score_dict(self,e,lp):","    def load_state(self,v):\n        return torch.load(v,weights_only=True,map_location=self.dev,mmap=True) if isinstance(v,Path) else v.to(self.dev)\n    def score_dict(self,e,lp):")
repl("x=layer(x,attention_mask=mask[layer.attention_type],position_embeddings=rotary,position_ids=pids,cache_position=pos,past_key_values=None,use_cache=False)","def go(xx,layer=layer):return layer(xx,attention_mask=mask[layer.attention_type],position_embeddings=rotary,position_ids=pids,cache_position=pos,past_key_values=None,use_cache=False)\n            if torch.is_grad_enabled() and self.checkpoint_grad:\n                from torch.utils.checkpoint import checkpoint\n                x=checkpoint(go,x,use_reentrant=False)\n            else:x=go(x)")
repl("pos=p.index(body,len(p.split(EX[lang])[0])+len(EX[lang]))","pos=p.index(body,p.index(EX[lang])+len(EX[lang]))")
p.write_text(s,encoding='utf-8')
