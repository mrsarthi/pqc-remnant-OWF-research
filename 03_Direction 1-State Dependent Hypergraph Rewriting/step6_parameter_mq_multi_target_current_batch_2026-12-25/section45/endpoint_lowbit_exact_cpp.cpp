#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
using namespace std;

static int rank_rows(vector<uint32_t> a, int n, int k) {
    int r=0;
    for (int c=k-1; c>=0 && r<n; --c) {
        int p=-1;
        for (int i=r;i<n;++i) if ((a[i]>>c)&1U) {p=i; break;}
        if (p<0) continue;
        swap(a[r],a[p]);
        for (int i=0;i<n;++i) if (i!=r && ((a[i]>>c)&1U)) a[i]^=a[r];
        ++r;
    }
    return r;
}

int main(int argc,char**argv){
    if(argc<3){cerr<<"usage: "<<argv[0]<<" n seed [Tmax=4]\n";return 2;}
    int n=atoi(argv[1]); uint64_t seed=strtoull(argv[2],nullptr,10); int Tmax=argc>3?atoi(argv[3]):4;
    int k=2*n; uint32_t mask=(1U<<k)-1U; uint32_t N=1U<<(2*n); // n<=15
    mt19937_64 rng(seed);
    vector<uint32_t>A0(n),A1(n);
    do { for(int i=0;i<n;++i) A0[i]=uint32_t(rng())&mask; } while(rank_rows(A0,n,k)!=n);
    for(int i=0;i<n;++i) A1[i]=uint32_t(rng())&mask;
    vector<uint32_t> states(N), next(N);
    iota(states.begin(),states.end(),0U);
    vector<uint64_t> counts(1U<<n);
    cout<<"n,seed,T,state_count,lowbit_support,collision_ratio,maxprob_ratio\n";
    for(int t=1;t<=Tmax;++t){
        fill(counts.begin(),counts.end(),0ULL);
        for(uint32_t idx=0;idx<N;++idx){
            uint32_t x=states[idx], y=0, low=0;
            for(int i=0;i<n;++i){
                int c0=__builtin_popcount(A0[i]&x)&3;
                int c1=__builtin_popcount(A1[i]&x)&1;
                int val=(- (c0 + 2*c1)) & 3;
                y |= uint32_t(val) << (2*i);
                low |= uint32_t(val&1) << i;
            }
            next[idx]=y;
            counts[low]++;
        }
        states.swap(next);
        uint64_t sumsq=0,maxc=0; uint32_t support=0;
        for(uint64_t c:counts){if(c){++support;sumsq+=c*c;if(c>maxc)maxc=c;}}
        long double ratio=(long double)sumsq*(1ULL<<n)/(static_cast<long double>(N)*N);
        long double maxratio=(long double)maxc*(1ULL<<n)/N;
        cout<<n<<","<<seed<<","<<t<<","<<N<<","<<support<<","<<(double)ratio<<","<<(double)maxratio<<"\n";
    }
}
