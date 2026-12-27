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
struct Score {double margin; int top;};
// Quantized counterpart: sparse reciprocal intervention, no gradients/rollout claims.
// Grouped finite-difference approximation to signed conductance on the exact GGUF.
// Uses the same embedding path; per-token rankings are not estimated here.
int main(int argc,char **argv){
 try{
  must(argc>=4,"usage model.gguf runtime_dir fixture_dir [points] [eps] [embed_key]");
  int pts=argc>4?atoi(argv[4]):8;
  double eps=argc>5?atof(argv[5]):.01;
  must((pts==4||pts==8||pts==16)&&eps>0&&eps<.5/pts,"invalid quadrature");
  std::string embed=argc>6?argv[6]:"embd",d=std::string(argv[3])+"/";
  std::cout<<std::setprecision(12)<<std::unitbuf;
  ggml_backend_load_all_from_path(argv[2]);llama_backend_init();
  auto mp=llama_model_default_params();mp.n_gpu_layers=0;
  auto model=llama_model_load_from_file(argv[1],mp);must(model,"load failed");auto voc=llama_model_get_vocab(model);
  int cut=llama_model_n_layer(model)/2;std::string hk="l_out-"+std::to_string(cut-1);
  Hook h;auto cp=llama_context_default_params();
  cp.n_ctx=1536;cp.n_ubatch=1536;cp.n_batch=1536;cp.n_seq_max=1;cp.n_threads=2;cp.n_threads_batch=2;cp.cb_eval=inspect;cp.cb_eval_user_data=&h;
  auto ctx=llama_init_from_model(model,cp);must(ctx,"ctx init failed");
  std::istringstream manifest(read(d+"pairs.tsv"));
  std::string id,lg,world,gold,rival;int fam,na,nb;
  must(bool(manifest>>id>>lg>>fam>>world>>gold>>rival>>na>>nb),"missing fixture");
  auto a=tokenize(voc,read(d+id+"-0.txt")), b=tokenize(voc,read(d+id+"-1.txt"));
  must(a.size()==b.size()&&int(a.size())==na&&int(b.size())==nb,"unaligned archive lengths");
  auto gid=tokenize(voc,gold)[0],rid=tokenize(voc,rival)[0];must(gid!=rid,"invalid margin labels");
  std::vector<int> all,changed;
  for(int i=0;i<int(a.size());i++){all.push_back(i);if(a[i]!=b[i])changed.push_back(i);}
  must(!changed.empty()&&changed.back()<int(a.size())-3,"invalid cue span");
  std::vector<int> group[3];group[0]=changed;
  for(int i:all)if(std::find(changed.begin(),changed.end(),i)==changed.end())group[i>=int(a.size())-3?1:2].push_back(i);
  int evaluations=0;
  auto run=[&](Tok x,std::map<std::string,std::vector<int>> need={},std::map<std::string,std::vector<Change>> patch={}){
   ++evaluations;h={};h.need=need;h.changes=patch;
   llama_memory_clear(llama_get_memory(ctx),true);
   auto batch=llama_batch_get_one(x.data(),x.size());
   must(llama_decode(ctx,batch)==0&&!h.bad,"graph/tensor layout gate failed");
   for(const auto& kv:need)for(int r:kv.second)must(h.actual.count(kv.first)&&h.actual.at(kv.first).count(r),"missing capture "+kv.first);
   for(const auto& kv:patch)for(const auto &r:kv.second)must(h.actual.at(kv.first).at(r.row)==r.value,"failed readback of "+kv.first);
   auto l=llama_get_logits_ith(ctx,-1);must(l,"missing logits");
   return Score{double(l[gid])-l[rid],int(std::max_element(l,l+llama_vocab_n_tokens(voc))-l)};
  };
  auto A=run(a),B=run(b);
  auto tapA=run(a,{{embed,all}});auto embA=h.actual.at(embed);
  auto tapB=run(b,{{embed,all}});auto embB=h.actual.at(embed);
  auto equal=[](Score x,Score y){return std::abs(x.margin-y.margin)<=.002&&x.top==y.top;};
  must(equal(A,tapA)&&equal(B,tapB),"embedding capture changed output");
  std::vector<int> diff;
  for(int i:all)if(embA.at(i)!=embB.at(i))diff.push_back(i);
  must(std::includes(changed.begin(),changed.end(),diff.begin(),diff.end())&&!diff.empty(),"embedding differences outside cue");
  auto E=[&](double t){
   std::vector<Change> ch;
   for(int i:diff){
    Vec z=embA.at(i);const auto& y=embB.at(i);
    for(size_t k=0;k<z.size();k++){if(t==1)z[k]=y[k];else if(t!=0)z[k]=float(double(z[k])+t*(double(y[k])-z[k]));}
    ch.push_back({i,std::move(z)});
   }return ch;
  };
  auto embeds=[&](double t,bool store=true){
   auto v=E(t);
   std::map<std::string,std::vector<int>> need={{embed,diff}};
   if(store)need[hk]=all;
   return run(a,need,{{embed,v}});
  };
  must(equal(embeds(0),A)&&equal(embeds(1),B),"token-space endpoints do not match the embedding intervention");
  double cred[3]={};double sumDirectional=0;
  for(int j=0;j<pts;j++){
   double alpha=(j+.5)/pts;
   auto u=embeds(alpha+eps);auto up=h.actual.at(hk);
   auto l=embeds(alpha-eps);auto dn=h.actual.at(hk);
   auto at=embeds(alpha);auto center=h.actual.at(hk);
   sumDirectional+=(u.margin-l.margin)/(2*eps*pts);
   double v[3]={};
   for(int g=0;g<3;g++){
    double out[2]={};
    for(int dir=0;dir<2;dir++){
     std::vector<Change> changes;
     for(int i:group[g]){
      Vec q=center.at(i);const auto &p=up.at(i),&n=dn.at(i);
      for(size_t k=0;k<q.size();k++)q[k]=float(double(q[k])+(dir==0?.5:-.5)*(double(p[k])-n[k]));
      changes.push_back({i,std::move(q)});
     }
     auto s=run(a,{{embed,diff},{hk,group[g]}},{{embed,E(alpha)},{hk,changes}});out[dir]=s.margin;
    }
    v[g]=(out[0]-out[1])/(2*eps*pts);cred[g]+=v[g];
   }
   std::cout<<"{\"type\":\"step\",\"id\":\""<<id<<"\",\"node\":"<<j<<",\"alpha\":"<<alpha<<",\"center_margin\":"<<at.margin
    <<",\"group_contribution\":["<<v[0]<<","<<v[1]<<","<<v[2]<<"],\"whole_direction_contribution\":"<<(u.margin-l.margin)/(2*eps*pts)<<"}\n";
  }
  std::cout<<"{\"type\":\"summary\",\"id\":\""<<id<<"\",\"cut\":"<<cut<<",\"points\":"<<pts<<",\"eps\":"<<eps
   <<",\"groups\":[\"cue\",\"last_three\",\"complement\"],\"endpoints\":["<<A.margin<<","<<B.margin<<"],\"endpoint_swap_verified\":true,\"selector_verified\":true"
   <<",\"closure_defect\":"<<cred[0]+cred[1]+cred[2]-(B.margin-A.margin)<<",\"whole_direction_defect\":"<<sumDirectional-(B.margin-A.margin)
   <<",\"credit\":["<<cred[0]<<","<<cred[1]<<","<<cred[2]<<"],\"evaluate_calls\":"<<evaluations<<"}\n";
  llama_free(ctx);llama_model_free(model);llama_backend_free();return 0;
 }catch(const std::exception &e){std::cerr<<e.what()<<"\n";return 1;}
}