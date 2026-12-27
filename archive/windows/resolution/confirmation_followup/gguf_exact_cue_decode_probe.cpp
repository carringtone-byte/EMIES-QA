// Exact pinned GGUF counterpart of Paper III single-ledger cross, with caller-owned
// eval callback interventions. Build against the pinned official headers and .so.
#include "llama.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

using Vec=std::vector<float>;
struct Change { int row; Vec value; };
struct Hook {
    bool bad=false;
    int rows=0;
    std::map<std::string,std::vector<int>> need;
    std::map<std::string,std::map<int,Vec>> actual;
    std::map<std::string,std::vector<Change>> changes;
};
static bool inspect(ggml_tensor *t,bool ask,void *ptr) {
    auto &h=*static_cast<Hook*>(ptr);
    std::string n=ggml_get_name(t);
    if(ask)return h.need.count(n)||h.changes.count(n);
    if(t->type!=GGML_TYPE_F32 || !ggml_is_contiguous(t) || t->ne[2]!=1 || t->ne[3]!=1){
        h.bad=true;return true;
    }
    size_t row_n=t->ne[0],bytes=row_n*sizeof(float);
    auto index=[&](int i){return i<0? t->ne[1]+i:i;};
    for(const auto &v:h.changes[n]){
        int i=index(v.row);
        if(i<0||i>=t->ne[1]||v.value.size()!=row_n){h.bad=true;continue;}
        ggml_backend_tensor_set(t,v.value.data(),size_t(i)*bytes,bytes);
    }
    for(int r:h.need[n]){
        int i=index(r);
        if(i<0||i>=t->ne[1]){h.bad=true;continue;}
        Vec z(row_n);
        ggml_backend_tensor_get(t,z.data(),size_t(i)*bytes,bytes);
        h.actual[n][r]=std::move(z);
    }
    return true;
}
static std::string read(const std::string &p){std::ifstream f(p,std::ios::binary);if(!f)throw std::runtime_error("missing "+p);return {std::istreambuf_iterator<char>(f),{}};}
using Tok=std::vector<llama_token>;
static Tok tokenize(const llama_vocab *v,const std::string &s) {
    Tok z(s.size()+16);
    int n=llama_tokenize(v,s.data(),s.size(),z.data(),z.size(),false,true);
    if(n<=0)throw std::runtime_error("tokenize failed");
    z.resize(n);return z;
}
static int diff(const Tok &a,const Tok& b,int oldv,int newv) {
    if(a.size()!=b.size())throw std::runtime_error("unequal quantity edit lengths");
    int p=-1;
    for(int i=0;i<int(a.size());++i)if(a[i]!=b[i]){
        if(p>=0||a[i]!=oldv||b[i]!=newv)throw std::runtime_error("non-atomic quantity edit");
        p=i;
    }
    if(p<0)throw std::runtime_error("missing quantity edit");
    return p;
}
static void must(bool b,const std::string &s){if(!b)throw std::runtime_error(s);}
struct Score {double margin; int top; std::string digits;};
// Quantized counterpart: sparse reciprocal intervention, no gradients/rollout claims.
int main(int argc,char **argv) {
 try {
  must(argc>=4,"usage model.gguf runtime_dir fixture_dir [limit] [threads] [skip_first]");
  int limit=argc>4?std::atoi(argv[4]):16, threads=argc>5?std::atoi(argv[5]):3, skip=argc>6?std::atoi(argv[6]):0;
  std::cout<<std::unitbuf<<std::setprecision(12);
  ggml_backend_load_all_from_path(argv[2]);
  llama_backend_init();auto mp=llama_model_default_params();mp.n_gpu_layers=0;
  auto model=llama_model_load_from_file(argv[1],mp);must(model,"model unavailable");
  auto voc=llama_model_get_vocab(model);
  int mid=int(llama_model_n_layer(model))/2;
  std::string key="l_out-"+std::to_string(mid-1), d=std::string(argv[3])+"/";
  Hook hook;
  auto cp=llama_context_default_params();cp.n_ctx=1536;cp.n_batch=1536;cp.n_ubatch=1536;cp.n_seq_max=1;cp.n_threads=threads;cp.n_threads_batch=threads;cp.cb_eval=inspect;cp.cb_eval_user_data=&hook;
  auto ctx=llama_init_from_model(model,cp);must(ctx,"context unavailable");
  std::istringstream manifest(read(d+"pairs.tsv"));
  std::string id,lang,world,gold,rival;int fam,at=0,na,nb;
  while(at<limit && manifest>>id>>lang>>fam>>world>>gold>>rival>>na>>nb){
   ++at;
   if (at<=skip) continue;
   auto a=tokenize(voc,read(d+id+"-0.txt")),b=tokenize(voc,read(d+id+"-1.txt"));
   auto g=tokenize(voc,gold),r=tokenize(voc,rival);
   auto log=[&](const std::string& status){
    std::cout<<"{\"id\":\""<<id<<"\",\"lang\":\""<<lang<<"\",\"family\":"<<fam<<",\"world\":\""<<world<<"\",\"status\":\""<<status<<"\",\"lengths\":["<<a.size()<<","<<b.size()<<"],\"archive_lengths\":["<<na<<","<<nb<<"]}"<<"\n";
   };
   if(int(a.size())!=na||int(b.size())!=nb){log("archive_token_count_mismatch");continue;}
   if(a.size()!=b.size()){log("unequal_lengths");continue;}
   if(g[0]==r[0]){log("shared_first_candidate_token");continue;}
   std::vector<int> all, cue;
   for(int i=0;i<int(a.size());i++){all.push_back(i);if(a[i]!=b[i])cue.push_back(i);}
   if(cue.empty()||cue.size()>18||cue.back()>int(a.size())-6){log("nonselective_span");continue;}
   int target=g[0],foil=r[0];
   auto run=[&](Tok v,const std::vector<int>& need,const std::vector<Change>& patch,bool decode=false){
    hook={};if(!need.empty())hook.need[key]=need;if(!patch.empty())hook.changes[key]=patch;
    llama_memory_clear(llama_get_memory(ctx),true);
    auto batch=llama_batch_get_one(v.data(),v.size());
    must(llama_decode(ctx,batch)==0&&!hook.bad,"graph / shape failure");
    for(int i:need)must(hook.actual.count(key)&&hook.actual.at(key).count(i),"missing capture "+key);
    for(const auto &c:patch)must(hook.actual.at(key).at(c.row)==c.value,"patch readback mismatch");
    auto l=llama_get_logits_ith(ctx,-1);must(l,"missing score");
    Score z{double(l[target])-double(l[foil]),int(std::max_element(l,l+llama_vocab_n_tokens(voc))-l),""};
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
    return z;
   };
   auto A=run(a,{},{},true),B=run(b,{},{},true);
   auto tA=run(a,all,{});auto hA=hook.actual.at(key);
   auto tB=run(b,all,{});auto hB=hook.actual.at(key);
   must(std::abs(A.margin-tA.margin)<1e-5&&A.top==tA.top&&std::abs(B.margin-tB.margin)<1e-5&&B.top==tB.top,"read-only capture changed outcome");
   std::vector<double> norm(all.size());
   for(int i:all)for(size_t j=0;j<hA.at(i).size();j++){double u=double(hA.at(i)[j])-hB.at(i)[j];norm[i]+=u*u;}
   std::vector<int> rnk=all;
   std::stable_sort(rnk.begin(),rnk.end(),[&](int a,int b){return norm[a]>norm[b];});rnk.resize(3);
   std::vector<int> cue3=cue;if(cue3.size()>3)cue3.resize(3);
   std::vector<int> tail{int(a.size())-3,int(a.size())-2,int(a.size())-1};
   std::vector<int> before;
   for(int i=cue.front()-int(cue3.size());i<cue.front();++i)if(i>=0)before.push_back(i);
   auto patch=[&](Tok v,const std::map<int,Vec>& donor,const std::vector<int>& at){
    std::vector<Change> p;for(int i:at)p.push_back({i,donor.at(i)});
    return run(v,at,p,true);
   };
   auto fullA=patch(a,hB,all),fullB=patch(b,hA,all),idA=patch(a,hA,cue3),idB=patch(b,hB,cue3);
   auto exact=[](Score x,Score y){return std::abs(x.margin-y.margin)<=2e-3&&x.top==y.top&&x.digits==y.digits&&x.digits!="INVALID";};
   bool gates=exact(fullA,B)&&exact(fullB,A)&&exact(idA,A)&&exact(idB,B);
   std::map<std::string,std::vector<int>> methods={{"cue_all",cue},{"cue_first3",cue3},{"norm_top3",rnk},{"final3",tail},{"preceding_span",before}};
   std::map<std::string,std::pair<Score,Score>> vals;
   if(gates)for(auto &kv:methods)vals[kv.first]={patch(a,hB,kv.second),patch(b,hA,kv.second)};
   std::cout<<"{\"id\":\""<<id<<"\",\"lang\":\""<<lang<<"\",\"family\":"<<fam<<",\"world\":\""<<world<<"\",\"status\":\"measured\",\"cut\":"<<mid<<",\"full_identity_pass\":"<<(gates?"true":"false")<<",\"length\":"<<a.size()
     <<",\"gold\":\""<<gold<<"\",\"rival\":\""<<rival<<"\",\"first_ids\":["<<target<<","<<foil<<"],\"endpoint\":["<<A.margin<<","<<B.margin<<"],\"endpoint_top\":["<<A.top<<","<<B.top<<"]"
     <<",\"generated_endpoint\":[\""<<A.digits<<"\",\""<<B.digits<<"\"],\"generated_full\":[\""<<fullA.digits<<"\",\""<<fullB.digits<<"\"],\"generated_self\":[\""<<idA.digits<<"\",\""<<idB.digits<<"\"]"
     <<",\"full\":["<<fullA.margin<<","<<fullB.margin<<"],\"self\":["<<idA.margin<<","<<idB.margin<<"],\"patches\":{";
   bool first=true;
   for(auto& kv:vals){
    if(!first)std::cout<<",";first=false;
    std::cout<<"\""<<kv.first<<"\":{\"n\":"<<methods[kv.first].size()<<",\"margin\":["<<kv.second.first.margin<<","<<kv.second.second.margin<<"],\"top\":["<<kv.second.first.top<<","<<kv.second.second.top<<"],\"digits\":[\""<<kv.second.first.digits<<"\",\""<<kv.second.second.digits<<"\"]}";
   }
   std::cout<<"}}\n";
  }
  llama_free(ctx);llama_model_free(model);llama_backend_free();return 0;
 }catch(const std::exception &e){std::cerr<<e.what()<<"\n";return 1;}
}
