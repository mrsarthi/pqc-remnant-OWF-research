#include <array>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <vector>
#include <cassert>

int main(){
  constexpr int N=320,K=640;
  std::vector<uint8_t>A((N*K+3)/4), xb((N+3)/4), yb((N+3)/4);
  auto rd=[&](const char* p, std::vector<uint8_t>& v){std::ifstream f(p,std::ios::binary); f.read((char*)v.data(),v.size()); return f.good()||f.eof();};
  assert(rd("kat_A_packed.bin",A)); assert(rd("kat_x_packed.bin",xb)); assert(rd("kat_y_packed.bin",yb));
  std::array<int,N> x{}; for(int i=0;i<N;i++) x[i]=(xb[i>>2]>>(2*(i&3)))&3;
  std::vector<int> bits(K); for(int i=0;i<N;i++){bits[i]=x[i]&1; bits[N+i]=(x[i]>>1)&1;}
  std::array<int,N> y{};
  for(int r=0;r<N;r++){
    int s=0;
    for(int j=0;j<K;j++){
      int a=(A[(r*K+j)>>2]>>(2*((r*K+j)&3)))&3;
      s += a*bits[j];
    }
    y[r]=(-s)&3;
  }
  for(int i=0;i<N;i++){int exp=(yb[i>>2]>>(2*(i&3)))&3; if(y[i]!=exp){std::fprintf(stderr,"FAIL i=%d got=%d exp=%d\n",i,y[i],exp); return 1;}}
  std::printf("KAT PASS N=%d ell=2 q=4 state=%d bits, A=%zu bytes\n",N,K,A.size());
  return 0;
}
