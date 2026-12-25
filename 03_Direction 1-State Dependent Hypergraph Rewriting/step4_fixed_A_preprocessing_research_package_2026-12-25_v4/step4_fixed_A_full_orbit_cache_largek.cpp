#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <random>
#include <unordered_set>
#include <vector>
using namespace std;
using Clock = chrono::steady_clock;

struct CandidateF {
    int n, ell, k, block, blocks;
    uint32_t qmask;
    vector<uint32_t> tab; // [row][block][subset]
    vector<uint32_t> A;   // retained for independent naive-evaluation checks
    CandidateF(int n_, int ell_, uint64_t seed)
      : n(n_), ell(ell_), k(n_*ell_), block(7), blocks((k+6)/7),
        qmask((1u<<ell_)-1u) {
        mt19937_64 rng(seed);
        A.resize(n*k);
        for (auto& a : A) a = static_cast<uint32_t>(rng() & qmask);
        tab.assign(static_cast<size_t>(n)*blocks*128u, 0u);
        for (int r=0;r<n;++r) {
            for (int b=0;b<blocks;++b) {
                const int off=b*block;
                const int width=min(block,k-off);
                const int limit=1<<width;
                for (int m=1;m<limit;++m) {
                    const unsigned bit=__builtin_ctz(static_cast<unsigned>(m));
                    const int prev=m&(m-1);
                    tab[(r*blocks+b)*128u+m] =
                        (tab[(r*blocks+b)*128u+prev] - A[r*k+off+bit]) & qmask;
                }
            }
        }
    }
    inline uint64_t operator()(uint64_t x) const {
        uint64_t y=0;
        for (int r=0;r<n;++r) {
            uint32_t s=0;
            for (int b=0;b<blocks;++b) {
                const uint32_t idx=static_cast<uint32_t>((x>>(b*block))&127u);
                s=(s+tab[(r*blocks+b)*128u+idx])&qmask;
            }
            y|=static_cast<uint64_t>(s)<<(r*ell);
        }
        return y;
    }
    inline uint64_t naive(uint64_t x) const {
        uint64_t y=0;
        for(int r=0;r<n;++r){
            uint32_t s=0;
            for(int j=0;j<k;++j) if((x>>j)&1ULL) s=(s-A[r*k+j])&qmask;
            y|=static_cast<uint64_t>(s)<<(r*ell);
        }
        return y;
    }
};

static inline uint64_t splitmix64(uint64_t x) {
    x += 0x9e3779b97f4a7c15ULL;
    x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL;
    x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL;
    return x ^ (x >> 31);
}
struct RandomControl {
    uint64_t mask; uint64_t seed;
    inline uint64_t operator()(uint64_t x) const {
        if (x==0) return 0;
        return splitmix64(x^seed)&mask;
    }
};

struct Origin { uint64_t u, start; uint8_t j; };
struct BuiltCache { vector<Origin> unique; uint64_t evals; uint64_t raw_entries; uint64_t raw_bytes; uint64_t collision_entries; };

template<class F>
static BuiltCache build_cache(F f, uint64_t N, int k, uint64_t T, int d, uint32_t B, uint64_t seed) {
    mt19937_64 rng(seed);
    const uint64_t mask=N-1ULL;
    vector<Origin> entries;
    entries.reserve(static_cast<size_t>(B)*(d+1));
    uint64_t evals=0;
    array<uint64_t,33> prefix{};
    array<uint64_t,65> tail{};
    for (uint32_t i=0;i<B;++i) {
        const uint64_t start=rng()&mask;
        uint64_t state=start;
        const uint64_t final_step=T+static_cast<uint64_t>(d);
        for (uint64_t step=0;step<=final_step;++step) {
            if (step<=static_cast<uint64_t>(d)) prefix[static_cast<size_t>(step)]=state;
            if (step>=T-static_cast<uint64_t>(d) && step<=final_step)
                tail[static_cast<size_t>(step-(T-static_cast<uint64_t>(d)))]=state;
            if (step<final_step) state=f(state);
        }
        evals+=final_step;
        for (int j=0;j<=d;++j) entries.push_back({prefix[j],start,static_cast<uint8_t>(j)});
        // Construct residual rows conceptually: R[F^j(start),t] = tail[d-t+j].
        // All t offsets are available from this single sampled orbit.
    }
    sort(entries.begin(),entries.end(),[](const Origin&a,const Origin&b){
        if(a.u!=b.u) return a.u<b.u;
        if(a.start!=b.start) return a.start<b.start;
        return a.j<b.j;
    });
    vector<Origin> unique;
    unique.reserve(entries.size());
    for(const auto&e:entries) if(unique.empty()||unique.back().u!=e.u) unique.push_back(e);
    const uint64_t unique_count=static_cast<uint64_t>(unique.size());
    const uint64_t raw_entries=unique_count*(d+1);
    const uint64_t bytes_per_row=2u*((k+7)/8) + static_cast<uint64_t>(d)*((k+7)/8);
    const uint64_t collision_count=static_cast<uint64_t>(entries.size())-unique_count;
    return {std::move(unique),evals,raw_entries,unique_count*bytes_per_row,collision_count};
}

template<class F>
static array<double,4> measure(F f, const vector<Origin>& cache_states, uint64_t N,
                               int dmax, uint64_t Q, uint64_t seed) {
    unordered_set<uint64_t> set;
    set.reserve(cache_states.size()*2);
    for (const auto& e:cache_states) set.insert(e.u);
    mt19937_64 rng(seed);
    const array<int,4> ds{4,8,16,32};
    array<uint64_t,4> hits{};
    for(uint64_t q=0;q<Q;++q) {
        uint64_t x=rng()&(N-1ULL);
        int first=-1;
        for(int t=0;t<=dmax;++t) {
            if(set.find(x)!=set.end()) { first=t; break; }
            if(t<dmax) x=f(x);
        }
        if(first>=0) for(int i=0;i<4;++i) if(first<=ds[i]) ++hits[i];
    }
    array<double,4> cov{};
    for(int i=0;i<4;++i) cov[i]=static_cast<double>(hits[i])/Q;
    return cov;
}

template<class F>
static void spot_check(F f,const vector<Origin>& states,uint64_t T,int d,uint64_t seed) {
    mt19937_64 rng(seed);
    const size_t n=states.size();
    for(int c=0;c<128;++c) {
        const auto&o=states[rng()%n];
        const int t=static_cast<int>(rng()%(d+1));
        uint64_t a=o.start,b=o.u;
        for(uint64_t s=0;s<T-static_cast<uint64_t>(t)+o.j;++s) a=f(a);
        for(uint64_t s=0;s<T-static_cast<uint64_t>(t);++s) b=f(b);
        if(a!=b) { cerr<<"residual identity spot-check failed\n"; exit(4); }
    }
}

static void run_k(int k,int samples,uint64_t seedtag,uint64_t Q) {
    const int n=2,ell=k/2,d=32;
    const uint64_t N=1ULL<<k;
    const uint32_t B=static_cast<uint32_t>(k*k*k);
    const uint64_t T=static_cast<uint64_t>(k)*k;
    cout<<"# setting k="<<k<<" N="<<N<<" B=k^3="<<B<<" T=k^2="<<T
        <<" dmax="<<d<<" Q="<<Q<<" sample_path_upper="<<static_cast<uint64_t>(B)*33ULL<<'\n';
    cout<<"kind,k,sample,d,coverage,unique_states,preproc_F_evals,raw_cache_entries,raw_cache_bytes,collisions,queries\n";
    for(int s=0;s<samples;++s) {
        const uint64_t base=0xDEADBEEF1234567ULL+seedtag+static_cast<uint64_t>(s)*1000003ULL;
        auto t0=Clock::now();
        CandidateF fc(n,ell,base+11);
        mt19937_64 checkrng(base+17);
        for(int z=0;z<10000;++z){
            const uint64_t x=checkrng()&(N-1ULL);
            if(fc(x)!=fc.naive(x)){cerr<<"blocked evaluator disagrees with naive F_A\n";exit(5);}
        }
        auto cc=build_cache([&](uint64_t x){return fc(x);},N,k,T,d,B,base+23);
        spot_check([&](uint64_t x){return fc(x);},cc.unique,T,d,base+29);
        auto cv=measure([&](uint64_t x){return fc(x);},cc.unique,N,d,Q,base+31);
        const array<int,4> ds{4,8,16,32};
        for(int i=0;i<4;++i) cout<<"candidate,"<<k<<','<<s<<','<<ds[i]<<','<<setprecision(12)<<cv[i]<<','<<cc.unique.size()<<','<<cc.evals<<','<<cc.raw_entries<<','<<cc.raw_bytes<<','<<cc.collision_entries<<','<<Q<<'\n';
        cerr<<"candidate k="<<k<<" sample="<<s+1<<'/'<<samples<<" unique="<<cc.unique.size()<<" preproc_eval="<<cc.evals<<" cache_MB="<<cc.raw_bytes/1e6<<" elapsed="<<chrono::duration<double>(Clock::now()-t0).count()<<"s\n";
        // Reuse the exact same sampled start states for the random-map control.
        RandomControl fr{N-1ULL,base+41};
        auto cr=build_cache([&](uint64_t x){return fr(x);},N,k,T,d,B,base+23);
        spot_check([&](uint64_t x){return fr(x);},cr.unique,T,d,base+29);
        auto rv=measure([&](uint64_t x){return fr(x);},cr.unique,N,d,Q,base+31);
        for(int i=0;i<4;++i) cout<<"random_prf,"<<k<<','<<s<<','<<ds[i]<<','<<setprecision(12)<<rv[i]<<','<<cr.unique.size()<<','<<cr.evals<<','<<cr.raw_entries<<','<<cr.raw_bytes<<','<<cr.collision_entries<<','<<Q<<'\n';
        cerr<<"random k="<<k<<" sample="<<s+1<<'/'<<samples<<" unique="<<cr.unique.size()<<" elapsed="<<chrono::duration<double>(Clock::now()-t0).count()<<"s\n";
    }
}

int main(int argc,char**argv){
    if(argc!=5){cerr<<"usage: "<<argv[0]<<" <k-even:28|32|36|40|44> <samples> <seedtag> <Q>\n";return 2;}
    int k=stoi(argv[1]),samples=stoi(argv[2]);uint64_t seedtag=stoull(argv[3]),Q=stoull(argv[4]);
    if((k!=28&&k!=32&&k!=36&&k!=40&&k!=44)||samples<1||Q<1000)return 2;
    run_k(k,samples,seedtag,Q);return 0;
}
