#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <random>
#include <unordered_map>
#include <vector>
using namespace std;
using Clock=chrono::steady_clock;

struct CandidateF {
    int n,ell,k,block,blocks;
    uint32_t qmask;
    vector<uint32_t> tab,A;
    CandidateF(int n_,int ell_,uint64_t seed):n(n_),ell(ell_),k(n_*ell_),block(7),blocks((k+6)/7),qmask((1u<<ell_)-1u){
        mt19937_64 rng(seed); A.resize(n*k);
        for(auto &a:A)a=static_cast<uint32_t>(rng()&qmask);
        tab.assign(static_cast<size_t>(n)*blocks*128u,0u);
        for(int r=0;r<n;++r)for(int b=0;b<blocks;++b){
            int off=b*block,width=min(block,k-off),lim=1<<width;
            for(int m=1;m<lim;++m){unsigned bit=__builtin_ctz(static_cast<unsigned>(m));int prev=m&(m-1);
                tab[(r*blocks+b)*128u+m]=(tab[(r*blocks+b)*128u+prev]-A[r*k+off+bit])&qmask;}
        }
    }
    inline uint64_t operator()(uint64_t x)const{
        uint64_t y=0;
        for(int r=0;r<n;++r){uint32_t s=0;for(int b=0;b<blocks;++b){uint32_t ix=static_cast<uint32_t>((x>>(b*block))&127u);s=(s+tab[(r*blocks+b)*128u+ix])&qmask;}y|=static_cast<uint64_t>(s)<<(r*ell);}return y;
    }
    inline uint64_t naive(uint64_t x)const{
        uint64_t y=0;for(int r=0;r<n;++r){uint32_t s=0;for(int j=0;j<k;++j)if((x>>j)&1ULL)s=(s-A[r*k+j])&qmask;y|=static_cast<uint64_t>(s)<<(r*ell);}return y;
    }
};
static inline uint64_t splitmix64(uint64_t x){x+=0x9e3779b97f4a7c15ULL;x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;x=(x^(x>>27))*0x94d049bb133111ebULL;return x^(x>>31);}
struct RandomControl {uint64_t mask,seed;inline uint64_t operator()(uint64_t x)const{if(!x)return 0;return splitmix64(x^seed)&mask;}};
struct Cache {unordered_map<uint64_t,uint32_t> origin; vector<uint64_t> tails; uint64_t evals=0; uint64_t prefix_candidates=0; uint64_t duplicates=0; uint64_t payload_bytes=0;};

template<class F>
Cache build(F f,uint64_t N,int k,uint64_t T,int a,int b,uint32_t B,uint64_t seed){
    mt19937_64 rng(seed); const uint64_t mask=N-1;
    Cache c; c.origin.reserve(static_cast<size_t>(B)*(a+1)*1.35);
    const int tail_len=a+b+1; c.tails.resize(static_cast<size_t>(B)*tail_len);
    vector<uint64_t> prefix(static_cast<size_t>(a)+1);
    vector<uint64_t> tail(tail_len);
    for(uint32_t i=0;i<B;++i){
        uint64_t state=rng()&mask;
        const uint64_t final_step=T+static_cast<uint64_t>(a);
        for(uint64_t s=0;s<=final_step;++s){
            if(s<=static_cast<uint64_t>(a))prefix[static_cast<size_t>(s)]=state;
            if(s>=T-static_cast<uint64_t>(b))tail[static_cast<size_t>(s-(T-b))]=state;
            if(s<final_step)state=f(state);
        }
        c.evals+=final_step;
        for(int j=0;j<=a;++j){
            uint32_t code=(i<<6)|static_cast<uint32_t>(j); // a<=63, B<2^26 here
            auto [it,inserted]=c.origin.emplace(prefix[j],code);
            ++c.prefix_candidates;
            if(!inserted)++c.duplicates;
        }
        copy(tail.begin(),tail.end(),c.tails.begin()+static_cast<size_t>(i)*tail_len);
    }
    const uint64_t state_bytes=(k+7)/8;
    const uint64_t id_bytes=3; // 17-bit sample id + 6-bit j, packed to 23 bits
    c.payload_bytes=static_cast<uint64_t>(c.origin.size())*(state_bytes+id_bytes)+
                    static_cast<uint64_t>(B)*tail_len*state_bytes;
    return c;
}

static uint64_t T_global=0;
template<class F>
array<double,4> measure(F f,const Cache& c,uint64_t N,int a,int b,uint64_t Q,uint64_t seed,bool verify){
    mt19937_64 rng(seed); const int tail_len=a+b+1; const array<int,4> ds{4,8,16,32};
    array<uint64_t,4> hits{}; uint64_t checked=0;
    for(uint64_t q=0;q<Q;++q){uint64_t x=rng()&(N-1),start=x;int first=-1;uint64_t result=0;uint32_t code=0;
        for(int t=0;t<=b;++t){auto it=c.origin.find(x);if(it!=c.origin.end()){first=t;code=it->second;uint32_t i=code>>6,j=code&63u;result=c.tails[static_cast<size_t>(i)*tail_len+static_cast<size_t>(b-t+j)];break;}if(t<b)x=f(x);}
        if(first>=0){for(int z=0;z<4;++z)if(first<=ds[z])++hits[z];
            if(verify&&checked<256){uint64_t truth=start;for(int z=0;z<static_cast<int>(T_global);++z)truth=f(truth);if(truth!=result){cerr<<"endpoint cache lookup verification failed\n";exit(7);}++checked;}
        }
    }
    array<double,4> out{};for(int z=0;z<4;++z)out[z]=static_cast<double>(hits[z])/Q;
    if(verify)cerr<<"verified hit endpoints="<<checked<<"\n";
    return out;
}
static void run(int k,int samples,uint64_t seedtag,uint64_t Q,int a,int b){
    int n=2,ell=k/2;uint64_t N=1ULL<<k;uint32_t B=static_cast<uint32_t>(k*k*k);uint64_t T=static_cast<uint64_t>(k)*k;T_global=T;
    if(a<0||a>63||b<1||a+b>126){cerr<<"require 0<=a<=63, b>=1, a+b<=126\n";exit(2);}
    cout<<"# k="<<k<<" N="<<N<<" B="<<B<<" T="<<T<<" prefix_horizon="<<a<<" online_horizon="<<b<<" Q="<<Q<<"\n";
    cout<<"kind,k,sample,a,b,d,coverage,unique_prefix_states,preproc_F_evals,cache_payload_bytes,duplicates,queries\n";
    for(int s=0;s<samples;++s){uint64_t base=0xC0FFEE123456789ULL+seedtag+static_cast<uint64_t>(s)*1000003ULL;
        CandidateF fc(n,ell,base+11);mt19937_64 ck(base+17);
        for(int z=0;z<10000;++z){uint64_t x=ck()&(N-1);if(fc(x)!=fc.naive(x)){cerr<<"candidate evaluator mismatch\n";exit(5);}}
        auto c=build([&](uint64_t x){return fc(x);},N,k,T,a,b,B,base+23);
        auto cv=measure([&](uint64_t x){return fc(x);},c,N,a,b,Q,base+31,true);
        array<int,4> ds{4,8,16,32};
        for(int z=0;z<4;++z)cout<<"candidate,"<<k<<','<<s<<','<<a<<','<<b<<','<<ds[z]<<','<<setprecision(12)<<cv[z]<<','<<c.origin.size()<<','<<c.evals<<','<<c.payload_bytes<<','<<c.duplicates<<','<<Q<<'\n';
        cerr<<"candidate k="<<k<<" sample="<<s+1<<"/"<<samples<<" keys="<<c.origin.size()<<" evals="<<c.evals<<" payload_MB="<<c.payload_bytes/1e6<<"\n";
        RandomControl fr{N-1,base+41};auto r=build([&](uint64_t x){return fr(x);},N,k,T,a,b,B,base+23);
        auto rv=measure([&](uint64_t x){return fr(x);},r,N,a,b,Q,base+31,true);
        for(int z=0;z<4;++z)cout<<"random_prf,"<<k<<','<<s<<','<<a<<','<<b<<','<<ds[z]<<','<<setprecision(12)<<rv[z]<<','<<r.origin.size()<<','<<r.evals<<','<<r.payload_bytes<<','<<r.duplicates<<','<<Q<<'\n';
        cerr<<"random k="<<k<<" sample="<<s+1<<"/"<<samples<<" keys="<<r.origin.size()<<" payload_MB="<<r.payload_bytes/1e6<<"\n";
    }
}
int main(int argc,char**argv){if(argc!=7){cerr<<"usage: "<<argv[0]<<" <k:28|32|36|40|44> <samples> <seedtag> <Q> <a:0..63> <b>\n";return 2;}int k=stoi(argv[1]),s=stoi(argv[2]),a=stoi(argv[5]),b=stoi(argv[6]);uint64_t seed=stoull(argv[3]),Q=stoull(argv[4]);if((k!=28&&k!=32&&k!=36&&k!=40&&k!=44)||s<1||Q<1000)return 2;run(k,s,seed,Q,a,b);}
