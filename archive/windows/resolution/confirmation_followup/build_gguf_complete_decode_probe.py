from pathlib import Path
p=Path("gguf_exact_cue_patch.cpp");s=p.read_text(encoding="utf8")
s=s.replace('struct Score {double margin; int top;};','struct Score {double margin; int top; std::string digits;};')
s=s.replace('const std::vector<Change>& patch){','const std::vector<Change>& patch,bool decode=false){',1)
old='return Score{double(l[target])-double(l[foil]),int(std::max_element(l,l+llama_vocab_n_tokens(voc))-l)};'
new=r'''Score z{double(l[target])-double(l[foil]),int(std::max_element(l,l+llama_vocab_n_tokens(voc))-l),""};
    if(decode){
      auto sc=llama_sampler_chain_init(llama_sampler_chain_default_params());
      auto gram=llama_sampler_init_grammar(voc,"root ::= [0-9] [0-9]?","root");
      must(sc&&gram,"grammar init failed");llama_sampler_chain_add(sc,gram);
      llama_sampler_chain_add(sc,llama_sampler_init_greedy());
      hook={}; // no new interventions during continuation; patched prefix state persists
      bool ended=false;
      for(int j=0;j<16;j++){
        auto tok=llama_sampler_sample(sc,ctx,-1);
        if(llama_vocab_is_eog(voc,tok)){ended=true;break;}
        char c[64]={};auto n=llama_token_to_piece(voc,tok,c,64,0,false);
        must(n>0&&n<64,"unexpected grammar token");
        z.digits.append(c,n);
        auto bt=llama_batch_get_one(&tok,1);
        must(llama_decode(ctx,bt)==0&&!hook.bad,"continuation decode failed");
      }
      llama_sampler_free(sc);
      if(!ended||z.digits.empty()||z.digits.size()>2||z.digits.find_first_not_of("0123456789")!=std::string::npos)z.digits="INVALID";
    }
    return z;'''
assert old in s;s=s.replace(old,new)
s=s.replace('auto A=run(a,{},{}),B=run(b,{},{});','auto A=run(a,{},{},true),B=run(b,{},{},true);')
s=s.replace('return run(v,at,p);','return run(v,at,p,true);')
s=s.replace('&&x.top==y.top;};','&&x.top==y.top&&x.digits==y.digits&&x.digits!="INVALID";};')
s=s.replace('<<",\\"full\\":[",','<<",\\"full\\":[",') if False else s
needle='<<",\\"full\\":["'
assert needle in s
s=s.replace(needle,r'''<<",\"generated_endpoint\":[\""<<A.digits<<"\",\""<<B.digits<<"\"],\"generated_full\":[\""<<fullA.digits<<"\",\""<<fullB.digits<<"\"],\"generated_self\":[\""<<idA.digits<<"\",\""<<idB.digits<<"\"]"
     <<",\"full\":["''')
old2=r'''<<kv.second.second.top<<"]}";'''
assert old2 in s
s=s.replace(old2,r'''<<kv.second.second.top<<"],\"digits\":[\""<<kv.second.first.digits<<"\",\""<<kv.second.second.digits<<"\"]}";''')
Path("gguf_exact_cue_decode_probe.cpp").write_text(s,encoding="utf8")
