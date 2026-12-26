#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
int main(int argc,char**argv){
 if(argc<3){cerr<<"usage: "<<argv[0]<<" n seed [Tmax=64]\n";return 2;}
 int n=atoi(argv[1]); uint64_t seed=strtoull(argv[2],nullptr,10); int Tmax=argc>3?atoi(argv[3]):64;
 uint32_t N=1U<<(2*n), B=1U<<n;
 mt19937_64 rng(seed);
 vector<uint32_t> f(N),states(N),next(N);
 for(uint32_t i=0;i<N;++i) f[i]=uint32_t(rng())&(N-1);
 iota(states.begin(),states.end(),0U);
 vector<uint64_t> counts(B);
 cout<<"n,seed,T,state_count,lowbit_support,collision_ratio,maxprob_ratio\n";
 for(int t=1;t<=Tmax;++t){
  fill(counts.begin(),counts.end(),0ULL);
  for(uint32_t i=0;i<N;++i){uint32_t y=f[states[i]];next[i]=y;uint32_t low=0;for(int j=0;j<n;++j)low|=((y>>(2*j))&1U)<<j;counts[low]++;}
  states.swap(next);
  uint64_t sumsq=0,maxc=0;uint32_t support=0;
  for(uint64_t c:counts){if(c){++support;sumsq+=c*c;if(c>maxc)maxc=c;}}
  long double ratio=static_cast<long double>(sumsq)*(1ULL<<n)/(static_cast<long double>(N)*N);
  long double maxratio=static_cast<long double>(maxc)*(1ULL<<n)/N;
  cout<<n<<","<<seed<<","<<t<<","<<N<<","<<support<<","<<(double)ratio<<","<<(double)maxratio<<"\n";
 }
}
