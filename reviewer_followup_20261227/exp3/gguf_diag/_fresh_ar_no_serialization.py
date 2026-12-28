from pathlib import Path
p=Path(r'C:\Users\researcher\Documents\GitHub\ACME-Paper-III\reviewer_followup_20261227\exp3\gguf_diag\gguf_autoregressive_path_diagnostic.cpp')
s=p.read_text(encoding='utf8')
old="""   auto z=prefill(prompt,{},key,patch);
   Vec logits=z.first;double q=0;
   for(auto tok:tail){q+=lp(logits,tok);logits=advance(tok);}
   return q+eoslp(logits,eos);"""
new="""   hook={};
   for(const auto&p:patch){hook.changes[key].push_back({p.first,p.second});hook.need[key].push_back(p.first);}
   llama_memory_clear(llama_get_memory(ctx),true);
   auto bat=llama_batch_get_one(const_cast<Tok&>(prompt).data(),prompt.size());
   check(llama_decode(ctx,bat)==0&&!hook.bad,"fresh autoregressive prefill error");
   for(const auto&p:patch)check(hook.actual.count(key)&&hook.actual.at(key).at(p.first)==p.second,"fresh AR patch readback failed");
   auto l=llama_get_logits_ith(ctx,-1);check(l,"fresh AR missing logits");Vec logits(l,l+V);hook={};
   double q=0;for(auto tok:tail){q+=lp(logits,tok);logits=advance(tok);}
   return q+eoslp(logits,eos);"""
assert old in s;s=s.replace(old,new);p.write_text(s,encoding='utf8')

