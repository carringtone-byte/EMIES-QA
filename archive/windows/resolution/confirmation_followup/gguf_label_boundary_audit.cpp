#include "llama.h"
#include <fstream>
#include <iostream>
#include <iterator>
#include <sstream>
#include <string>
#include <vector>
#include <algorithm>
std::string read(std::string p){std::ifstream f(p,std::ios::binary);return {std::istreambuf_iterator<char>(f),{}};}
std::vector<llama_token> get(const llama_vocab*v,std::string s){std::vector<llama_token> o(s.size()+16);int n=llama_tokenize(v,s.data(),s.size(),o.data(),o.size(),false,true);if(n<0) throw n;o.resize(n);return o;}
int main(int argc,char**argv){
 if(argc!=4)return 2;
 ggml_backend_load_all_from_path(argv[2]);llama_backend_init();
 auto p=llama_model_default_params();p.vocab_only=true;p.n_gpu_layers=0;
 auto m=llama_model_load_from_file(argv[1],p);if(!m)return 3;
 auto v=llama_model_get_vocab(m);std::string d=std::string(argv[3])+"/";
 std::istringstream in(read(d+"pairs.tsv")); std::string id,lang,world,gold,rival;int fam,na,nb;
 while(in>>id>>lang>>fam>>world>>gold>>rival>>na>>nb){
   bool valid=true;int lengths[2];
   for(int k=0;k<=1;k++){
     auto s=read(d+id+"-"+std::to_string(k)+".txt");auto x=get(v,s);
     lengths[k]=x.size();
     for(auto a:{gold,rival}){
        auto y=get(v,s+a);auto z=get(v,a);
        valid=valid && !z.empty() && y.size()>x.size() && std::equal(x.begin(),x.end(),y.begin()) && y[x.size()]==z.front();
     }
   }
   std::cout<<id<<"\t"<<lengths[0]<<"\t"<<lengths[1]<<"\t"<<(valid?"stable":"invalid")<<"\n";
 }
 llama_model_free(m);llama_backend_free();return 0;
}
