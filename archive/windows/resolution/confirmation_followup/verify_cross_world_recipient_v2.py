"""Holdout cross-world transfer validation at frozen context-only masks."""
import hashlib,itertools,json,sys,time
from pathlib import Path
import torch
from transformers import AutoModelForCausalLM,AutoTokenizer
from native_complete_patch_v2 import EX,get_layers,hooks
assert len(sys.argv) in (5,6)
checkpoint,deck,scores,out=map(Path,sys.argv[1:5]); dev=sys.argv[5] if len(sys.argv)==6 else "cuda"
f=deck.read_bytes(); by={r["id"]:r for r in json.loads(f)}
z={r["id"]:r for r in map(json.loads,scores.read_text().splitlines())}
torch.set_num_threads(2);torch.set_num_interop_threads(1)
t=AutoTokenizer.from_pretrained(checkpoint,local_files_only=True,trust_remote_code=False)
m=AutoModelForCausalLM.from_pretrained(checkpoint,local_files_only=True,trust_remote_code=False,
 dtype=torch.float16 if dev=="cuda" else torch.float32,attn_implementation="eager").to(dev).eval().requires_grad_(False)
L=get_layers(m);layer=L[len(L)//2]; ends=m.generation_config.eos_token_id
ends=set(ends if isinstance(ends,(tuple,list)) else (ends or t.eos_token_id,))
def text(r,s,k):
 q=EX[r["lang"]]+r["variants"][s][k]
 p=t.apply_chat_template([{"role":"user","content":q}],tokenize=False,add_generation_prompt=True,enable_thinking=False) if t.chat_template else q+"\n"
 if p.endswith("<think>\n"):p+="\n</think>\n\n"
 return p+("Jibu: " if r["lang"]=="sw" else "Answer: ")
def tid(s):return tuple(t(s,add_special_tokens=False).input_ids)
def build(p):
 x=tid(p);n=len(x);trie={}
 for i in range(110):
  sym=str(i) if i<10 else f"{i-10:02d}"
  zz=tid(p+sym)
  if zz[:n]!=x:return None
  lab=zz[n:]
  for j,k in enumerate(lab):trie.setdefault(lab[:j],set()).add(k)
  trie.setdefault(lab,set()).update(ends)
 return dict(x=torch.tensor([x],device=dev),ids=x,trie=trie,n=n,p=p)
@torch.inference_mode()
def cap(e):
 states=[]
 def f(_,ar):states.append(ar[0][0].clone())
 with hooks((layer,f)):m(input_ids=e["x"],use_cache=False,logits_to_keep=1)
 return states[0]
@torch.inference_mode()
def gen(e,h=None,S=()):
 n=e["n"]
 def patch(_,ar):
  z=ar[0]
  if z.shape[1]!=n:return None
  v=z.clone();v[:,S]=h[S];return (v,*ar[1:])
 def allowed(_,x):return sorted(e["trie"].get(tuple(x[n:].tolist()),ends))
 with hooks(*([(layer,patch)] if h is not None else [])):
  zz=m.generate(e["x"],attention_mask=torch.ones_like(e["x"]),do_sample=False,
   eos_token_id=sorted(ends),pad_token_id=t.eos_token_id,max_new_tokens=6,prefix_allowed_tokens_fn=allowed)[0,n:].tolist()
 return t.decode(zz[:-1],skip_special_tokens=True) if zz and zz[-1] in ends else "INVALID"
def test(r):
 o=by[r["donor_pair"]];sc=z.get(r["id"],{})
 base={"id":r["id"],"paired_donor":o["id"],"lang":r["lang"],"family":r["family"],"deck_sha":hashlib.sha256(f).hexdigest(),
       "fixed_sameworld_state":sc.get("status","missing"),"cut":len(L)//2}
 if sc.get("status")!="measured":return dict(base,status="no_eligible_frozen_mask")
 tasks=("official","ledger","separate")
 a={(w,s,k):build(text(x,s,k)) for w,x in enumerate((r,o)) for s,k in itertools.product(("K","M"),tasks)}
 if any(v is None for v in a.values()):return dict(base,status="unstable_numeric_grammar")
 endpoint={j:gen(v) for j,v in a.items()}
 correct={j:endpoint[j]==(r,o)[j[0]]["oracle"][j[1]][j[2]] for j in a}
 quals=all(correct.values())
 base["qualification"]=dict(all_correct=quals,passed=sum(correct.values()),total=len(correct),
    outputs={":".join(map(str,j)):endpoint[j] for j in a},
    expected={":".join(map(str,j)):(r,o)[j[0]]["oracle"][j[1]][j[2]] for j in a})
 q=[]
 for s,k in itertools.product(("K","M"),tasks):
  opp="M" if s=="K" else "K"
  q.append((s,opp,k,a[(0,s,k)],a[(1,opp,k)],a[(1,s,k)]))
 h={j:cap(v) for j,v in a.items()} if quals else {}
 for key,res in sc["finalists"].items():
  S=res["mask"]
  if not quals:
   base.setdefault("methods",{})[key]={"status":"behavioral_gate_failed","mask":S}
   continue
  if not all(x["n"]==y["n"]==u["n"] and max(S)<x["n"] for _,_,_,x,y,u in q):
   base.setdefault("methods",{})[key]={"status":"recipient_donor_token_length_mismatch","mask":S}
   continue
  hs=[]
  for s,o2,k,v,_,_ in q:
    native=endpoint[(0,s,k)]
    identity=gen(v,h[(0,s,k)],S)
    flip=gen(v,h[(1,o2,k)],S)
    same=gen(v,h[(1,s,k)],S)
    expected=r["oracle"][o2][k]
    donor=o["oracle"][o2][k]
    hs.append(dict(role=s,task=k,base=native,identity=identity,patched=flip,same_role_control=same,recipient_target=expected,donor_value=donor))
  identity_ok=all(x["identity"]==x["base"] for x in hs)
  same_ok=all(x["same_role_control"]==x["base"] for x in hs)
  full_ok=all(x["patched"]==x["recipient_target"] for x in hs)
  copy=any(x["patched"]==x["donor_value"] for x in hs)
  base.setdefault("methods",{})[key]=dict(status="tested",mask=S,identity_ok=identity_ok,same_role_ok=same_ok,
      all_six_qualified=full_ok,bidirectional_recipient_selection=all(x["patched"]==x["recipient_target"] for x in hs if x["task"]=="official"),
      spectators_intact=all(x["patched"]==x["base"] for x in hs if x["task"]!="official"),
      any_donor_value_copied=copy,joint_success=identity_ok and same_ok and full_ok and not copy,replays=hs)
 return dict(base,status="tested" if quals else "behavioral_gate_failed")
done={r["id"] for r in map(json.loads,out.read_text().splitlines())} if out.exists() else set()
with out.open("a",encoding="utf8",buffering=1) as wf:
 for r in by.values():
  if r["split"]!="heldout" or r["id"] in done:continue
  tic=time.monotonic();q=test(r);q["seconds"]=time.monotonic()-tic
  wf.write(json.dumps(q)+"\n")
  print(q["id"],q["status"],q["seconds"],flush=True)
