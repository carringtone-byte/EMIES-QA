// Exact pinned GGUF counterpart of Paper III single-ledger cross, with caller-owned
// eval callback interventions. Build against the pinned official headers and .so.
#include "llama.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <set>
#include <regex>
#include <limits>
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

using State=std::map<int,Vec>;
using Mask=std::vector<int>;
struct Complete {double margin=0; std::map<std::string,double> logps;};
double lse(const std::vector<double>& x){
 double hi=*std::max_element(x.begin(),x.end()),z=0;
 for(double v:x) z+=std::exp(v-hi);return hi+std::log(z);
}
double normalizer(const float* x,int sz){
 double hi=*std::max_element(x,x+sz),z=0;
 for(int i=0;i<sz;i++)z+=std::exp(double(x[i])-hi);return hi+std::log(z);
}
std::vector<double> scores(const float* x,int sz,const std::vector<int>& candidates){
 auto Z=normalizer(x,sz);std::vector<double> out;
 for(int ix:candidates)out.push_back(double(x[ix])-Z);return out;
}
int main(int argc,char**argv){
 try{
 must(argc>=4,"usage model runtime fixture [start] [limit] [nodes] [threads]");
 const int skip=argc>4?atoi(argv[4]):8,lim=argc>5?atoi(argv[5]):16,nodes=argc>6?atoi(argv[6]):2,threads=argc>7?atoi(argv[7]):2;
 must(nodes>0&&lim>skip,"bad arguments");
 constexpr int pooln=8,shortn=4,K=3; constexpr double eps=.04;
 std::cout<<std::unitbuf<<std::setprecision(11);
 llama_log_set([](enum ggml_log_level lev,const char* msg,void*){if(lev>=GGML_LOG_LEVEL_WARN)std::cerr<<msg;},nullptr);
 ggml_backend_load_all_from_path(argv[2]);llama_backend_init();
 auto mp=llama_model_default_params();mp.n_gpu_layers=0;
 auto model=llama_model_load_from_file(argv[1],mp);must(model,"load failed");
 auto voc=llama_model_get_vocab(model);
 int V=llama_vocab_n_tokens(voc),mid=llama_model_n_layer(model)/2;
 std::vector<int> eos;for(int i=0;i<V;i++)if(llama_vocab_is_eog(voc,i))eos.push_back(i);
 must(!eos.empty(),"native end tokens missing");
 std::string key="l_out-"+std::to_string(mid-1),d=std::string(argv[3])+"/";
 Hook hook;
 auto cp=llama_context_default_params();cp.n_ctx=448;cp.n_batch=448;cp.n_ubatch=448;cp.n_seq_max=1;
 cp.n_threads=threads;cp.n_threads_batch=threads;cp.cb_eval=inspect;cp.cb_eval_user_data=&hook;
 auto ctx=llama_init_from_model(model,cp);must(ctx,"context failed");
 std::istringstream man(read(d+"pairs.tsv"));
 std::string id,lang,w,gold,rival;int fam,na,nb,count=0;
 while(count<lim&&man>>id>>lang>>fam>>w>>gold>>rival>>na>>nb){
  if(count++<skip)continue;
  auto sa=read(d+id+"-0.txt"),sb=read(d+id+"-1.txt");
  auto a=tokenize(voc,sa),b=tokenize(voc,sb);
  auto status=[&](std::string s){std::cout<<"{\"id\":\""<<id<<"\",\"status\":\""<<s<<"\",\"lengths\":["<<a.size()<<","<<b.size()<<"]}\n";};
  if(a.size()!=size_t(na)||b.size()!=size_t(nb)){status("archive_length_mismatch");continue;}
  if(a.size()!=b.size()){status("unaligned");continue;}
  const int n=a.size();
  auto values=[&](std::string x){std::set<std::string> v;std::regex re(R"(\b[0-9]+\b)");for(auto m=std::sregex_iterator(x.begin(),x.end(),re);m!=std::sregex_iterator();++m)v.insert(m->str());return v;};
  auto va=values(sa.substr(sa.find("Now answer the following question:")!=std::string::npos?sa.find("Now answer the following question:"):sa.find("Sasa jibu swali lifuatalo:")));
  auto vb=values(sb.substr(sb.find("Now answer the following question:")!=std::string::npos?sb.find("Now answer the following question:"):sb.find("Sasa jibu swali lifuatalo:")));
  if(va!=vb||va.size()!=5||!va.count(gold)||!va.count("0")){status("candidate_universe_invalid");continue;}
  std::map<std::string,Tok> cand;bool valid=true;
  for(auto v:va){
   auto u=tokenize(voc,sa+v),z=tokenize(voc,sb+v);
   if(u.size()<=a.size()||z.size()<=b.size()||!std::equal(a.begin(),a.end(),u.begin())||!std::equal(b.begin(),b.end(),z.begin())){valid=false;break;}
   auto l=Tok(u.begin()+n,u.end());if(l!=Tok(z.begin()+n,z.end())){valid=false;break;}cand[v]=l;
  }
  if(!valid){status("answer_boundary_invalid");continue;}
  Mask all,cue;for(int i=0;i<n;i++){all.push_back(i);if(a[i]!=b[i])cue.push_back(i);}
  if(cue.empty()||cue.size()>18||cue.back()>n-6){status("nonselective_span");continue;}
  int evals=0,steps=0;
  auto run=[&](Tok x,const Mask& need,const State& patches){
   ++evals;hook={};if(!need.empty())hook.need[key]=need;
   for(auto const& k:patches){hook.changes[key].push_back({k.first,k.second}); if(std::find(hook.need[key].begin(),hook.need[key].end(),k.first)==hook.need[key].end())hook.need[key].push_back(k.first);}
   llama_memory_clear(llama_get_memory(ctx),true);
   auto bat=llama_batch_get_one(x.data(),x.size());must(!llama_decode(ctx,bat)&&!hook.bad,"prefill failed");
   auto l=llama_get_logits_ith(ctx,-1);must(l,"missing prefill logits");
   if(!need.empty())for(int i:need)must(hook.actual.at(key).count(i),"capture missing");
   for(auto const& k:patches)must(hook.actual.at(key).at(k.first)==k.second,"patch readback mismatch");
   auto h=need.empty()?State{}:hook.actual.at(key);
   std::vector<uint8_t> stash(llama_state_seq_get_size(ctx,0));
   must(!stash.empty()&&llama_state_seq_get_data(ctx,stash.data(),stash.size(),0)==stash.size(),"prefix cache capture failed");
   std::vector<int> starts;for(auto const& k:cand)starts.push_back(k.second.front());
   auto first=scores(l,V,starts);
   Complete z;std::vector<double> others;int at=0;
   for(auto const& u:cand){
    hook={};llama_memory_clear(llama_get_memory(ctx),true);
    must(llama_state_seq_set_data(ctx,stash.data(),stash.size(),0)==stash.size(),"prefix restore failed");
    double q=first[at++];
    for(size_t j=0;j<u.second.size();j++){
      auto tok=u.second[j];auto nx=llama_batch_get_one(&tok,1);++steps;
      must(!llama_decode(ctx,nx)&&!hook.bad,"continuation decode failed");const float* ll=llama_get_logits_ith(ctx,-1);must(ll,"continuation logits missing");
      q+=(j+1==u.second.size())?lse(scores(ll,V,eos)):scores(ll,V,{u.second[j+1]})[0];
    }
    z.logps[u.first]=q;if(u.first!=gold)others.push_back(q);
   }
   z.margin=z.logps.at(gold)-lse(others);return std::pair<Complete,State>{z,h};
  };
  auto [za,ha]=run(a,all,{});auto [zb,hb]=run(b,all,{});
  auto aa=run(a,{},{}).first.margin,bb=run(b,{},{}).first.margin;
  must(std::abs(aa-za.margin)<.002&&std::abs(bb-zb.margin)<.002,"read-only mismatch on complete score");
  std::vector<double> norm(n);for(int i:all)for(size_t j=0;j<ha.at(i).size();j++){double u=hb.at(i)[j]-ha.at(i)[j];norm[i]+=u*u;}
  auto pool=all;std::stable_sort(pool.begin(),pool.end(),[&](int x,int y){return norm[x]>norm[y];});pool.resize(pooln);
  auto proj=[&](const State& base,const State& end,const Mask& mask,double t){
   State out;
   for(int i:mask){auto v=base.at(i);auto const& b=end.at(i);
    for(size_t j=0;j<v.size();j++)v[j]=t==0?v[j]:t==1?b[j]:float(double(v[j])+t*(double(b[j])-v[j]));
    out[i]=std::move(v);}
   return out;
  };
  auto q=[&](const Tok& x,const State& patch){return run(x,{},patch).first.margin;};
  must(std::abs(q(a,proj(ha,hb,pool,0))-aa)<.01&&std::abs(q(b,proj(hb,ha,pool,0))-bb)<.01,"identity controls failed");
  auto endA=q(a,proj(ha,hb,pool,1)),endB=q(b,proj(hb,ha,pool,1));
  auto da=endA-aa,db=endB-bb;
  std::vector<double> local(n),signed_a(n),signed_b(n);
  auto at=[&](Tok& x,const State& src,const State& dst,int i,double t){
   auto cen=proj(src,dst,pool,t);
   auto pp=cen,mm=cen;auto const& u=src.at(i);auto const& v=dst.at(i);
   for(size_t j=0;j<u.size();j++){double z=eps*(double(v[j])-u[j]);pp[i][j]=float(double(cen[i][j])+z);mm[i][j]=float(double(cen[i][j])-z);}
   return (q(x,pp)-q(x,mm))/(2*eps);
  };
  for(int i:pool){
   local[i]=std::abs(at(a,ha,hb,i,0))+std::abs(at(b,hb,ha,i,0));
   for(int j=0;j<nodes;j++){
    double t=(j+.5)/nodes;
    signed_a[i]+=at(a,ha,hb,i,t)/nodes;signed_b[i]+=at(b,hb,ha,i,t)/nodes;
   }
  }
  auto rk=[&](auto f){auto idx=pool;std::stable_sort(idx.begin(),idx.end(),[&](int x,int y){return f(x)>f(y);});idx.resize(shortn);return idx;};
  std::map<std::string,Mask> methods={{"signed_pool",rk([&](int i){return std::abs(signed_a[i])+std::abs(signed_b[i]);})},
    {"local_fd_pool",rk([&](int i){return local[i];})},{"norm_pool",rk([&](int i){return norm[i];})}};
  std::map<Mask,std::vector<double>> tested;
  auto patch=[&](Mask s){
   std::sort(s.begin(),s.end());if(!tested.count(s)){auto f=q(a,proj(ha,hb,s,1)),r=q(b,proj(hb,ha,s,1));tested[s]={.5*(std::abs(f-endA)+std::abs(r-endB)),f,r};}
   return tested.at(s);
  };
  auto show=[&](const Mask& x){std::cout<<"[";for(size_t j=0;j<x.size();j++)std::cout<<(j?",":"")<<x[j];std::cout<<"]";};
  auto wholeA=q(a,proj(ha,hb,all,1)),wholeB=q(b,proj(hb,ha,all,1));
  double su=0,sv=0;for(int i:pool){su+=signed_a[i];sv+=signed_b[i];}
  std::map<std::string,Mask> picks;
  for(auto const& m:methods){
   Mask S;for(int z=0;z<K;z++){
     std::pair<double,int> best={std::numeric_limits<double>::infinity(),-1};
     for(int i:m.second)if(std::find(S.begin(),S.end(),i)==S.end()){
      auto t=S;t.push_back(i);std::pair<double,int> now={patch(t)[0],i};if(now<best)best=now;
     }
     S.push_back(best.second);
   }
   picks[m.first]=S;
  }
  std::cout<<"{\"id\":\""<<id<<"\",\"status\":\"measured\",\"cut\":"<<mid<<",\"nodes\":"<<nodes<<",\"eps\":"<<eps<<",\"raw_complete\":["<<aa<<","<<bb<<"],\"prompt_full_targets\":["<<wholeA<<","<<wholeB<<"],\"targets\":["<<endA<<","<<endB<<"],\"pool_closure\":["<<su-da<<","<<sv-db<<"],\"pool\":";
  show(pool);std::cout<<",\"unique_exact_evals_per_method\":9,\"complete_score_calls\":"<<evals<<",\"continuation_steps\":"<<steps<<",\"methods\":{";
  bool fst=true;for(auto const& m:picks){
   if(!fst)std::cout<<",";fst=false;auto e=patch(m.second);
   std::cout<<"\""<<m.first<<"\":{\"shortlist\":";show(methods[m.first]);std::cout<<",\"mask\":";show(m.second);std::cout<<",\"mae\":"<<e[0]<<",\"forrev\":["<<e[1]<<","<<e[2]<<"]}";
  }std::cout<<"}}\n";
 }
 llama_free(ctx);llama_model_free(model);llama_backend_free();return 0;
 }catch(const std::exception&e){std::cerr<<e.what()<<"\n";return 1;}
}
