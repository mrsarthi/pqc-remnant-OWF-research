#include <array>
#include <cctype>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <string>
#include <unordered_map>
#include <vector>
#include <cassert>

static std::array<int,320> step_q4(const std::vector<uint8_t>& A, const std::array<int,320>& x) {
  constexpr int N=320, K=640;
  std::vector<int> bits(K);
  for(int i=0;i<N;i++){ bits[i]=x[i]&1; bits[N+i]=(x[i]>>1)&1; }
  std::array<int,N> y{};
  for(int r=0;r<N;r++){
    int s=0;
    for(int j=0;j<K;j++){
      int a=(A[(r*K+j)>>2]>>(2*((r*K+j)&3)))&3;
      s += a*bits[j];
    }
    y[r]=(-s)&3;
  }
  return y;
}

int main(){
  constexpr int N=320,K=640;
  std::vector<uint8_t>A((N*K+3)/4), xb((N+3)/4), yb((N+3)/4);
  auto rd=[&](const char* p, std::vector<uint8_t>& v){std::ifstream f(p,std::ios::binary); f.read((char*)v.data(),v.size()); return f.good()||f.eof();};
  assert(rd("kat_A_packed.bin",A)); assert(rd("kat_x_packed.bin",xb)); assert(rd("kat_y_packed.bin",yb));
  std::array<int,N> x{}; for(int i=0;i<N;i++) x[i]=(xb[i>>2]>>(2*(i&3)))&3;
  auto y = step_q4(A, x);
  for(int i=0;i<N;i++){int exp=(yb[i>>2]>>(2*(i&3)))&3; if(y[i]!=exp){std::fprintf(stderr,"FAIL T=1 i=%d got=%d exp=%d\n",i,y[i],exp); return 1;}}

  // Multi-round checkpoint check against kat_multi.txt
  std::unordered_map<int,int> exp_sums;
  std::unordered_map<int,std::vector<uint8_t>> exp_packed;
  std::ifstream mf("kat_multi.txt");
  std::string line;
  while(std::getline(mf, line)){
    int t=0;
    char sha[65]={};
    char packed_hex[161]={};
    int s=0;
    if(std::sscanf(line.c_str(), "T=%d sha256=%64s packed=%160s sum=%d", &t, sha, packed_hex, &s)==4){
      exp_sums[t]=s;
      std::vector<uint8_t> decoded((N+3)/4);
      bool valid=true;
      for(size_t i=0;i<decoded.size();i++){
        int hi=std::tolower(packed_hex[2*i]); int lo=std::tolower(packed_hex[2*i+1]);
        auto hex=[](int c){ if(c>='0'&&c<='9') return c-'0'; if(c>='a'&&c<='f') return c-'a'+10; return -1; };
        int h=hex(hi), l=hex(lo);
        if(h<0||l<0){valid=false;break;}
        decoded[i]=uint8_t((h<<4)|l);
      }
      if(valid) exp_packed[t]=decoded;
    }
  }
  std::array<int,N> cur = y;
  for(int t=1;t<=100;t++){
    if(t>1) cur = step_q4(A, cur);
    auto it = exp_sums.find(t);
    if(it!=exp_sums.end()){
      int got=0; for(int v:cur) got+=v;
      if(got!=it->second){std::fprintf(stderr,"FAIL T=%d got_sum=%d exp_sum=%d\n",t,got,it->second); return 1;}
      auto packed=exp_packed.find(t);
      if(packed!=exp_packed.end()){
        for(int i=0;i<N;i++){
          int got_q=(cur[i]&3);
          int exp_q=(packed->second[i>>2]>>(2*(i&3)))&3;
          if(got_q!=exp_q){std::fprintf(stderr,"FAIL T=%d i=%d got=%d exp=%d\n",t,i,got_q,exp_q); return 1;}
        }
      }
    }
  }
  std::printf("KAT PASS N=%d ell=2 q=4 state=%d bits, A=%zu bytes (T=1 exact + T=1,2,10,100 checkpoints)\n",N,K,A.size());
  return 0;
}
