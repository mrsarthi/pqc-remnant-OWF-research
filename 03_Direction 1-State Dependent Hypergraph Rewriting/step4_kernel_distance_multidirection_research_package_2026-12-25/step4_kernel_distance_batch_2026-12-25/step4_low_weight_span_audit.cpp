#include <bits/stdc++.h>
using namespace std;

struct XorBasis {
    array<uint64_t,64> b{};
    int dim=0;
    bool add(uint64_t x){
        while(x){
            int p=63-__builtin_clzll(x);
            if(!b[p]){ b[p]=x; ++dim; return true; }
            x ^= b[p];
        }
        return false;
    }
};

static mt19937_64 rng(0xD1CEB00B5EED1234ULL);
uint64_t randmask(int N){
    uint64_t x=0;
    for(int i=0;i<N;i++) if(rng()&1ULL) x|=1ULL<<i;
    return x;
}

vector<uint64_t> random_code_basis(int n,int N){
    XorBasis B; vector<uint64_t> G;
    while((int)G.size()<n){
        uint64_t x=randmask(N);
        XorBasis T=B;
        if(T.add(x)){B=T;G.push_back(x);}    
    }
    return G;
}

int main(int argc,char**argv){
    vector<int> ns={8,10,12,14,16,18,20,22,24};
    int reps=20;
    if(argc>1) reps=stoi(argv[1]);
    cout<<"n,N,rep,d0,d1,threshold,lowC_count,lowC_span,lowCoset_count,lowCoset_direction_span\n";
    cout.setf(ios::fixed); cout<<setprecision(4);
    for(int n:ns){
        int N=2*n;
        vector<int> thr;
        for(double a: {0.12,0.15,0.18,0.20,0.25}) thr.push_back((int)ceil(a*N-1e-12));
        for(int rep=0; rep<reps; ++rep){
            auto G=random_code_basis(n,N);
            uint64_t ONE = (N==64)?~0ULL:((1ULL<<N)-1ULL);
            int total=1<<n;
            int d0=N+1,d1=N+1;
            vector<XorBasis> BC(thr.size()), BQ(thr.size());
            vector<uint64_t> countC(thr.size()), countQ(thr.size());
            uint32_t prevGray=0; uint64_t word=0;
            for(uint32_t z=1; z<(uint32_t)total; ++z){
                uint32_t gray=z^(z>>1);
                uint32_t diff=gray^prevGray;
                int bit=__builtin_ctz(diff);
                word ^= G[bit];
                prevGray=gray;
                int w=__builtin_popcountll(word);
                int wc=__builtin_popcountll(word^ONE);
                d0=min(d0,w); d1=min(d1,wc);
                for(size_t i=0;i<thr.size();++i){
                    if(w<=thr[i]){++countC[i]; BC[i].add(word);} // kernel directions directly
                    if(wc<=thr[i]){++countQ[i]; BQ[i].add(word);} // direction s=1+t, still in kernel
                }
            }
            for(size_t i=0;i<thr.size();++i){
                cout<<n<<","<<N<<","<<rep<<","<<d0<<","<<d1<<","<<thr[i]<<","<<countC[i]<<","<<BC[i].dim<<","<<countQ[i]<<","<<BQ[i].dim<<"\n";
            }
        }
    }
}
