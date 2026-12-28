// Private Qwen3 Q4_K_M CPU diagnostic, separate from BF16 HF native E3.
// SEPARATE follow-up: only autoregressive same-path complete candidate LP.
// Direct whole-sequence TF discrepancy remains a different numerical comparison.
// Original failed control remains immutable; no tolerance relaxation.
// Uses pinned llama.cpp b12602/418fe97b5 eval callbacks, no GPU, no gradients.
#include "llama.h"
#include "nlohmann/json.hpp"
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <map>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
using json=nlohmann::json;
using Vec=std::vector<float>;
using Tok=std::vector<llama_token>;
using Mask=std::vector<int>;
using State=std::map<int,Vec>;
struct Change{int row;Vec value;};
struct Hook{bool bad=false;std::map<std::string,Mask> need;std::map<std::string,State> actual;std::map<std::string,std::vector<Change>> changes;};
static bool inspect(ggml_tensor*t,bool ask,void*ptr){
 auto&h=*static_cast<Hook*>(ptr);std::string name=ggml_get_name(t);
 if(ask)return h.need.count(name)||h.changes.count(name);
 if(t->type!=GGML_TYPE_F32 || !ggml_is_contiguous(t) || t->ne[2]!=1 || t->ne[3]!=1){h.bad=true;return true;}
 size_t bytes=t->ne[0]*sizeof(float);
 auto idx=[&](int i){return i<0?t->ne[1]+i:i;};
 for(const auto&c:h.changes[name]){
  int i=idx(c.row);if(i<0||i>=t->ne[1]||c.value.size()!=size_t(t->ne[0])){h.bad=true;continue;}
  ggml_backend_tensor_set(t,c.value.data(),size_t(i)*bytes,bytes);
 }
 for(int row:h.need[name]){
  int i=idx(row);if(i<0||i>=t->ne[1]){h.bad=true;continue;}
  Vec x(t->ne[0]);ggml_backend_tensor_get(t,x.data(),size_t(i)*bytes,bytes);h.actual[name][row]=std::move(x);
 }
 return true;
}
void check(bool b,const std::string&s){if(!b)throw std::runtime_error(s);}
Tok encode(const llama_vocab*v,const std::string&s){Tok z(s.size()+32);int n=llama_tokenize(v,s.data(),s.size(),z.data(),z.size(),false,true);check(n>0,"tokenize failed");z.resize(n);return z;}
double lse(const std::vector<double>&x){double m=*std::max_element(x.begin(),x.end()),z=0;for(double a:x)z+=exp(a-m);return m+log(z);}
double normalizer(const Vec&x){double m=*std::max_element(x.begin(),x.end()),z=0;for(float a:x)z+=exp(double(a)-m);return m+log(z);}
double lp(const Vec&x,int id){return double(x.at(id))-normalizer(x);}
double eoslp(const Vec&x,const std::vector<int>&eos){double z=normalizer(x);std::vector<double> a;for(int i:eos)a.push_back(double(x.at(i))-z);return lse(a);}
Mask allmask(int n){Mask x(n);for(int j=0;j<n;++j)x[j]=j;return x;}
std::string layerkey(int c){return c==0?"embd":"l_out-"+std::to_string(c-1);}
double sec(std::chrono::steady_clock::time_point t){return std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count();}
struct Prefix{Vec first;std::vector<uint8_t>kv;std::map<std::string,State>states;};
struct Score{double margin=0.;std::map<std::string,double>lp;json generation=json::array();};
double error_lp(const std::map<std::string,double>&a,const std::map<std::string,double>&b){double z=0;for(auto&u:a)z=std::max(z,std::abs(u.second-b.at(u.first)));return z;}
json serial(const Score&s){return {{"margin",s.margin},{"candidate_lp",s.lp},{"generation",s.generation}};}
struct TF{double lp;State captures;};
int main(int argc,char**argv){
 try{
  check(argc>=4,"usage model runtime fixture.json [start] [count] [cuts] [threads] [seeds] [mode]");
  int start=argc>4?atoi(argv[4]):0, count=argc>5?atoi(argv[5]):1;
  std::string cutarg=argc>6?argv[6]:"18";int threads=argc>7?atoi(argv[7]):2;bool seeded=argc>8?atoi(argv[8])!=0:true;std::string mode=argc>9?argv[9]:"both";
  constexpr double tol=.02;std::cout<<std::unitbuf<<std::setprecision(12);
  std::ifstream f(argv[3]);check(bool(f),"missing fixture");json deck;f>>deck;
  llama_log_set([](enum ggml_log_level l,const char*s,void*){if(l>=GGML_LOG_LEVEL_WARN)std::cerr<<s;},nullptr);
  ggml_backend_load_all_from_path(argv[2]);llama_backend_init();
  auto mp=llama_model_default_params();mp.n_gpu_layers=0;
  auto model=llama_model_load_from_file(argv[1],mp);check(model,"model load failed");
  auto voc=llama_model_get_vocab(model);int V=llama_vocab_n_tokens(voc),L=llama_model_n_layer(model);
  std::vector<int> eos;for(int i=0;i<V;++i)if(llama_vocab_is_eog(voc,i))eos.push_back(i);check(!eos.empty(),"no EOS");
  Mask cuts;if(cutarg=="all")cuts=allmask(L);else{std::stringstream s(cutarg);std::string q;while(std::getline(s,q,','))cuts.push_back(stoi(q));}
  check(!cuts.empty(),"no cuts");for(int c:cuts)check(c>=0&&c<L,"bad cut");
  Hook hook;auto cp=llama_context_default_params();cp.n_ctx=512;cp.n_batch=512;cp.n_ubatch=512;cp.n_seq_max=1;cp.n_threads=threads;cp.n_threads_batch=threads;cp.cb_eval=inspect;cp.cb_eval_user_data=&hook;
  auto ctx=llama_init_from_model(model,cp);check(ctx,"context failed");
  std::cout<<json({{"kind","runtime"},{"checkpoint","Qwen3-4B-Q4_K_M"},{"backend","CPU"},{"n_gpu_layers",0},{"layers",L},{"cuts",cuts},{"threads",threads},{"eos",eos},{"control_tol_nats",tol},{"objective","same_autoregressive_path_cached_score_not_teacher_forced_equivalence"},{"fixture_sha_external",deck.value("model_sha256","")}}).dump()<<"\n";
  auto prefill=[&](const Tok&x,const std::map<std::string,Mask>&need,const std::string&key,const State&patch)->Prefix{
   hook={};hook.need=need;
   for(const auto &p:patch){hook.changes[key].push_back({p.first,p.second});auto &v=hook.need[key];if(find(v.begin(),v.end(),p.first)==v.end())v.push_back(p.first);}
   llama_memory_clear(llama_get_memory(ctx),true);auto bat=llama_batch_get_one(const_cast<Tok&>(x).data(),x.size());
   check(llama_decode(ctx,bat)==0&&!hook.bad,"prefix decode/hook error");
   for(auto&p:patch)check(hook.actual.count(key)&&hook.actual.at(key).count(p.first)&&hook.actual.at(key).at(p.first)==p.second,"patch readback failed");
   const float*last=llama_get_logits_ith(ctx,-1);check(last,"missing prefix logits");
   Prefix z;z.first=Vec(last,last+V);z.states=std::move(hook.actual);hook={};
   z.kv.resize(llama_state_seq_get_size(ctx,0));check(!z.kv.empty()&&llama_state_seq_get_data(ctx,z.kv.data(),z.kv.size(),0)==z.kv.size(),"prefix cache save failed");
   return z;
  };
  auto restore=[&](const Prefix&pr){hook={};llama_memory_clear(llama_get_memory(ctx),true);check(llama_state_seq_set_data(ctx,pr.kv.data(),pr.kv.size(),0)==pr.kv.size(),"cache restore failed");};
  auto advance=[&](llama_token tok){hook={};auto bt=llama_batch_get_one(&tok,1);check(llama_decode(ctx,bt)==0&&!hook.bad,"continuation decode failed");auto l=llama_get_logits_ith(ctx,-1);check(l,"no continuation logits");return Vec(l,l+V);};
  auto decode=[&](const Prefix&pr,int seed,const std::string&gold)->json{
   restore(pr);auto chain=llama_sampler_chain_init(llama_sampler_chain_default_params());auto gram=llama_sampler_init_grammar(voc,"root ::= [0-9] [0-9]?","root");check(chain&&gram,"grammar failed");
   llama_sampler_chain_add(chain,gram);if(seed<0)llama_sampler_chain_add(chain,llama_sampler_init_greedy());else{llama_sampler_chain_add(chain,llama_sampler_init_temp(.35f));llama_sampler_chain_add(chain,llama_sampler_init_dist(seed));}
   auto logits=pr.first;std::string raw;std::vector<int> ids;bool end=false;
   for(int j=0;j<6;++j){
    std::vector<llama_token_data> cd(V);for(int i=0;i<V;++i)cd[i]={i,logits[i],0.};
    llama_token_data_array ca={cd.data(),cd.size(),-1,false};llama_sampler_apply(chain,&ca);check(ca.selected>=0&&size_t(ca.selected)<ca.size,"sampler failed");auto tok=ca.data[ca.selected].id;llama_sampler_accept(chain,tok);ids.push_back(tok);
    if(llama_vocab_is_eog(voc,tok)){end=true;break;}
    char buf[64];int nb=llama_token_to_piece(voc,tok,buf,64,0,false);check(nb>0&&nb<64,"bad numeric token");raw.append(buf,nb);logits=advance(tok);
   }
   llama_sampler_free(chain);bool parsed=end&&raw.size()>=1&&raw.size()<=2&&raw.find_first_not_of("0123456789")==std::string::npos;
   return {{"seed",seed<0?json(nullptr):json(seed)},{"raw",raw},{"ids",ids},{"terminated",end},{"parsed",parsed},{"correct",parsed&&raw==gold}};
  };
  auto score=[&](const Prefix&pr,const std::map<std::string,Tok>&cand,const std::string&gold,bool sample)->Score{
   Score z;std::vector<double>rivals;
   for(auto&u:cand){
    restore(pr);Vec lg=pr.first;double q=0;
    for(auto tok:u.second){q+=lp(lg,tok);lg=advance(tok);}
    q+=eoslp(lg,eos);z.lp[u.first]=q;if(u.first!=gold)rivals.push_back(q);
   }
   z.margin=z.lp.at(gold)-lse(rivals);z.generation.push_back(decode(pr,-1,gold));
   if(sample)for(int s:{17,29,43,71,101})z.generation.push_back(decode(pr,s,gold));
   return z;
  };
  // Independent actual same-autoregressive-path control. Fresh native
  // prefill every candidate, sequential native decode, NO serialized restore.
  auto fresh_ar=[&](const Tok&prompt,const Tok&tail,const std::string&key,const State&patch)->double{
   hook={};
   for(const auto&p:patch){hook.changes[key].push_back({p.first,p.second});hook.need[key].push_back(p.first);}
   llama_memory_clear(llama_get_memory(ctx),true);
   auto bat=llama_batch_get_one(const_cast<Tok&>(prompt).data(),prompt.size());
   check(llama_decode(ctx,bat)==0&&!hook.bad,"fresh autoregressive prefill error");
   for(const auto&p:patch)check(hook.actual.count(key)&&hook.actual.at(key).at(p.first)==p.second,"fresh AR patch readback failed");
   auto l=llama_get_logits_ith(ctx,-1);check(l,"fresh AR missing logits");Vec logits(l,l+V);hook={};
   double q=0;for(auto tok:tail){q+=lp(logits,tok);logits=advance(tok);}
   return q+eoslp(logits,eos);
  };
  auto tf=[&](const Tok&prompt,const Tok&tail,const std::string&key,bool capture,const State&patch)->TF{
   Tok xx=prompt;xx.insert(xx.end(),tail.begin(),tail.end());int n=prompt.size(),N=xx.size();
   hook={};if(capture)hook.need[key]=allmask(N);
   for(auto&p:patch){hook.changes[key].push_back({p.first,p.second});auto&v=hook.need[key];if(find(v.begin(),v.end(),p.first)==v.end())v.push_back(p.first);}
   llama_memory_clear(llama_get_memory(ctx),true);auto bat=llama_batch_init(N,0,1);bat.n_tokens=N;
   for(int i=0;i<N;++i){bat.token[i]=xx[i];bat.pos[i]=i;bat.n_seq_id[i]=1;bat.seq_id[i][0]=0;bat.logits[i]=i>=n-1;}
   int code=llama_decode(ctx,bat);llama_batch_free(bat);check(code==0&&!hook.bad,"teacher forced decode failed");
   for(auto&p:patch)check(hook.actual.count(key)&&hook.actual.at(key).at(p.first)==p.second,"TF patch readback failed");
   double q=0;for(int j=0;j<int(tail.size());++j){auto l=llama_get_logits_ith(ctx,n-1+j);check(l,"TF missing logits");q+=lp(Vec(l,l+V),tail[j]);}
   auto l=llama_get_logits_ith(ctx,N-1);check(l,"TF missing EOS logits");q+=eoslp(Vec(l,l+V),eos);
   State h=hook.actual[key];hook={};return {q,std::move(h)};
  };
  size_t end=std::min(deck["pairs"].size(),size_t(start+count));
  for(int at=start;at<int(end);++at){
   auto row=deck["pairs"][at];std::string id=row["id"],gold=row["gold"],sa=row["a"],sb=row["b"];
   auto t0=std::chrono::steady_clock::now();
   try{
    Tok a=encode(voc,sa),b=encode(voc,sb);
    if(a!=row["token_ids_a"].get<Tok>()||b!=row["token_ids_b"].get<Tok>()||a.size()!=b.size()){std::cout<<json({{"kind","pair"},{"id",id},{"status","token_alignment_failed"},{"lengths",{a.size(),b.size()}}}).dump()<<"\n";continue;}
    int n=a.size();check(n+8<512,"context insufficient");
    std::map<std::string,Tok> cand;
    for(auto v:row["values"].get<std::vector<std::string>>()){
     Tok aa=encode(voc,sa+v),bb=encode(voc,sb+v);
     check(aa.size()>a.size()&&bb.size()>b.size()&&std::equal(a.begin(),a.end(),aa.begin())&&std::equal(b.begin(),b.end(),bb.begin()),"unstable answer boundary");
     Tok q(aa.begin()+n,aa.end());check(q==Tok(bb.begin()+n,bb.end()),"candidate tails differ");cand[v]=q;
    }
    Mask all=allmask(n);std::map<std::string,Mask> needs;for(int c:cuts)needs[layerkey(c)]=all;
    auto pa=prefill(a,needs,"",{}),pb=prefill(b,needs,"",{});auto A=score(pa,cand,gold,seeded),B=score(pb,cand,gold,seeded);
    std::cout<<json({{"kind","endpoint_pending_controls"},{"id",id},{"status","pending_controls"},{"a",serial(A)},{"b",serial(B)},{"seconds",sec(t0)}}).dump()<<"\n";
    std::cerr<<"Actual cached endpoints observed; fresh autoregressive and direct TF controls pending "<<id<<"\n";
    auto ea=prefill(a,{},"",{}),eb=prefill(b,{},"",{});auto E1=score(ea,cand,gold,false),E2=score(eb,cand,gold,false);
    double captureerr=std::max(error_lp(A.lp,E1.lp),error_lp(B.lp,E2.lp));bool genpar=A.generation[0]==E1.generation[0]&&B.generation[0]==E2.generation[0];
    // Distinct preregistered comparison: same actual autoregressive decode
    // with fresh prompt prefill and no serialized cache restore. Also record
    // direct full-sequence TF separately, retaining its actual discrepancy.
    std::map<std::string,double> ta,tb,ara,arb;json cpa=json::object(),cpb=json::object();
    for(auto&x:cand){
     ara[x.first]=fresh_ar(a,x.second,"",{});arb[x.first]=fresh_ar(b,x.second,"",{});
     ta[x.first]=tf(a,x.second,"",false,{}).lp;tb[x.first]=tf(b,x.second,"",false,{}).lp;
     cpa[x.first]={{"cached_ar",A.lp.at(x.first)},{"fresh_ar",ara[x.first]},{"direct_tf",ta[x.first]},{"cached_vs_fresh_abs",std::abs(A.lp.at(x.first)-ara[x.first])},{"cached_vs_tf_abs",std::abs(A.lp.at(x.first)-ta[x.first])}};
     cpb[x.first]={{"cached_ar",B.lp.at(x.first)},{"fresh_ar",arb[x.first]},{"direct_tf",tb[x.first]},{"cached_vs_fresh_abs",std::abs(B.lp.at(x.first)-arb[x.first])},{"cached_vs_tf_abs",std::abs(B.lp.at(x.first)-tb[x.first])}};
     std::cout<<json({{"kind","candidate_path_control"},{"id",id},{"status","observed_candidate_path"},{"value",x.first},{"a",cpa[x.first]},{"b",cpb[x.first]},{"seconds",sec(t0)}}).dump()<<"\n";
    }
    double tfe=std::max(error_lp(A.lp,ta),error_lp(B.lp,tb)),are=std::max(error_lp(A.lp,ara),error_lp(B.lp,arb));
    bool ctrl=captureerr<=tol&&genpar&&are<=tol;
    bool archiveA=A.generation[0]["raw"]==row["expected_a"]["greedy"]["raw"]&&A.generation[0]["parsed"].get<bool>();
    bool archiveB=B.generation[0]["raw"]==row["expected_b"]["greedy"]["raw"]&&B.generation[0]["parsed"].get<bool>();
    std::cout<<json({{"kind","endpoint"},{"id",id},{"status",ctrl?"measured":"controls_failed"},{"contrast",row["contrast"]},{"family",row["family"]},{"world",row["world"]},{"gold",gold},{"source_values",row["source_values"]},{"a",serial(A)},{"b",serial(B)},{"archive_greedy",{row["expected_a"]["greedy"]["raw"],row["expected_b"]["greedy"]["raw"]}},{"archive_exact",{archiveA,archiveB}},{"capture_lp_error",captureerr},{"capture_generation_exact",genpar},{"teacher_forced_lp_error",tfe},{"teacher_forced_path_equivalence_pass",tfe<=tol},{"fresh_autoregressive_lp_error",are},{"candidate_path_a",cpa},{"candidate_path_b",cpb},{"objective","cached_autoregressive_complete_answer; direct_TF_discrepancy_separate"},{"seconds",sec(t0)}}).dump()<<"\n";
    if(!ctrl)continue;
    for(int cut:cuts){
     t0=std::chrono::steady_clock::now();std::string key=layerkey(cut);
     if(!pa.states.count(key)||!pb.states.count(key)||pa.states[key].size()!=size_t(n)||pb.states[key].size()!=size_t(n)){
      std::cout<<json({{"kind","cut"},{"id",id},{"cut",cut},{"status","missing_tensor"},{"tensor",key}}).dump()<<"\n";continue;}
     auto&ha=pa.states.at(key);auto&hb=pb.states.at(key);
     auto patch=[&](const Tok&x,const State&dest,const Mask&m,bool sp)->std::pair<Score,Vec>{State p;for(int i:m)p[i]=dest.at(i);auto z=prefill(x,{},key,p);return {score(z,cand,gold,sp),z.first};};
     auto selfA=patch(a,ha,all,false).first,selfB=patch(b,hb,all,false).first;
     double iderr=std::max(error_lp(A.lp,selfA.lp),error_lp(B.lp,selfB.lp));
     bool selfgen=selfA.generation[0]==A.generation[0]&&selfB.generation[0]==B.generation[0];
     auto fa=patch(a,hb,all,seeded),fb=patch(b,ha,all,seeded);
     // Full *prompt* swap should reproduce donor first output distribution, while future
     // candidate tails may retain recipient lower-layer state and need not equal donor.
     double firsterr=0;for(int i=0;i<V;++i){firsterr=std::max(firsterr,std::abs(double(fa.second[i])-pb.first[i]));firsterr=std::max(firsterr,std::abs(double(fb.second[i])-pa.first[i]));}
     // Separate full sequence teacher-forced identity control, prespecified gold continuation.
     auto tA=tf(a,cand.at(gold),key,true,{}),tB=tf(b,cand.at(gold),key,true,{});
     double fcontrol=-1;
     if(tA.captures.size()==a.size()+cand.at(gold).size()&&tB.captures.size()==b.size()+cand.at(gold).size()){
      auto eA=tf(a,cand.at(gold),key,false,tB.captures),eB=tf(b,cand.at(gold),key,false,tA.captures);fcontrol=std::max(std::abs(eA.lp-tB.lp),std::abs(eB.lp-tA.lp));
     }
     State fpa=hb,fpb=ha;
     double fresh_pa=fresh_ar(a,cand.at(gold),key,fpa),fresh_pb=fresh_ar(b,cand.at(gold),key,fpb);
     double patched_foundation=std::max(std::abs(fresh_pa-fa.first.lp.at(gold)),std::abs(fresh_pb-fb.first.lp.at(gold)));
     bool good=iderr<=tol&&selfgen&&firsterr<=tol&&fcontrol>=0&&fcontrol<=tol&&patched_foundation<=tol;
     std::cout<<json({{"kind","cut"},{"id",id},{"contrast",row["contrast"]},{"cut",cut},{"tensor",key},{"status",good?"measured":"controls_failed"},{"identity_lp_error",iderr},{"identity_generation_exact",selfgen},{"empty_control_lp_error",captureerr},{"full_prompt_first_logit_error",firsterr},{"teacher_forced_full_gold_lp_error",fcontrol},{"fresh_AR_patched_gold_lp_error",patched_foundation},{"objective","same_AR_cached_score"},{"seconds",sec(t0)}}).dump()<<"\n";
     if(!good)continue;
     auto result=[&](const std::string&region,const Mask&mask,const Score&x,const Score&y,bool ix,bool iy,double dt){
      std::cout<<json({{"kind","intervention"},{"id",id},{"contrast",row["contrast"]},{"cut",cut},{"region",region},{"status","measured"},{"mask",mask},{"a",serial(x)},{"b",serial(y)},{"effects",{x.margin-A.margin,y.margin-B.margin}},{"endpoints",{A.margin,B.margin}},{"full_effects",{fa.first.margin-A.margin,fb.first.margin-B.margin}},{"bitwise_identity",{ix,iy}},{"source_values",row["source_values"]},{"seconds",dt}}).dump()<<"\n";
     };
     result("whole",all,fa.first,fb.first,false,false,sec(t0));if(mode=="whole")continue;
     std::map<std::string,Mask> methods;for(auto k:{"instruction","evidence","question","final","cue"})methods[k]=row["regions"][k].get<Mask>();
     // Equal intervention budget baseline masks (no differentiable gradients in GGUF).
     std::vector<std::pair<double,int>>norms;for(int i:all){double q=0;for(size_t j=0;j<ha.at(i).size();++j){double d=double(ha.at(i)[j])-hb.at(i)[j];q+=d*d;}if(q>0)norms.push_back({-q,i});}
     std::stable_sort(norms.begin(),norms.end());Mask norm3;for(int j=0;j<std::min<int>(3,norms.size());++j)norm3.push_back(norms[j].second);methods["norm3"]=norm3;
     for(auto&m:methods){
      t0=std::chrono::steady_clock::now();bool eq=true;for(int i:m.second)if(ha.at(i)!=hb.at(i)){eq=false;break;}
      if(eq){result(m.first,m.second,A,B,true,true,sec(t0));continue;}
      auto q=patch(a,hb,m.second,seeded).first,z=patch(b,ha,m.second,seeded).first;result(m.first,m.second,q,z,false,false,sec(t0));
     }
    }
   }catch(const std::exception&e){std::cout<<json({{"kind","pair"},{"id",id},{"status","failed"},{"error",e.what()},{"seconds",sec(t0)}}).dump()<<"\n";}
  }
  llama_free(ctx);llama_model_free(model);llama_backend_free();return 0;
 }catch(const std::exception&e){std::cerr<<e.what()<<"\n";return 1;}
}

