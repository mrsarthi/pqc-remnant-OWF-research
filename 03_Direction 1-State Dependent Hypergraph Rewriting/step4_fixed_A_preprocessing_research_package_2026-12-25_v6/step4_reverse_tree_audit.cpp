#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>

static uint64_t splitmix64(uint64_t &x) {
    uint64_t z = (x += 0x9e3779b97f4a7c15ULL);
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return z ^ (z >> 31);
}

struct Graph {
    uint32_t N;
    std::vector<uint32_t> f, head, nxt;
    Graph(uint32_t n) : N(n), f(n), head(n, UINT32_MAX), nxt(n, UINT32_MAX) {}
    void build_reverse() {
        for (uint32_t x = 0; x < N; ++x) {
            uint32_t y=f[x];
            nxt[x]=head[y];
            head[y]=x;
        }
    }
};

static uint32_t pack_coords(const std::vector<uint32_t>& coords, int ell) {
    uint32_t x=0;
    for (size_t r=0; r<coords.size(); ++r) x |= (coords[r] << (r*ell));
    return x;
}

static Graph make_candidate(int n, int ell, uint64_t seed) {
    int k=n*ell;
    uint32_t N=1u<<k, q=1u<<ell, mask=q-1;
    std::mt19937_64 rng(seed);
    std::vector<std::vector<uint32_t>> A(n, std::vector<uint32_t>(k));
    for(int r=0;r<n;++r) for(int j=0;j<k;++j) A[r][j]=uint32_t(rng() & mask);
    Graph g(N);
    std::vector<uint32_t> bits(k);
    for(uint32_t x=0;x<N;++x){
        for(int r=0;r<n;++r){
            uint32_t v=(x>>(r*ell))&mask;
            for(int s=0;s<ell;++s) bits[r*ell+s]=(v>>s)&1u;
        }
            std::vector<uint32_t> out(n,0);
        for(int r=0;r<n;++r){
            uint64_t sum=0;
            for(int j=0;j<k;++j) if(bits[j]) sum += A[r][j];
            out[r]=uint32_t((0-sum)&mask);
        }
        g.f[x]=pack_coords(out, ell);
    }
    return g;
}

static Graph make_random_control(uint32_t N, uint64_t seed) {
    Graph g(N);
    std::mt19937_64 rng(seed);
    for(uint32_t x=0;x<N;++x) g.f[x]=uint32_t(rng() % N);
    g.f[0]=0;
    return g;
}

struct RootStats { uint64_t l[9] = {0}; };
static std::vector<RootStats> per_root_stats(const Graph& g, const std::vector<uint32_t>& roots, int maxd) {
    std::vector<RootStats> out; out.reserve(roots.size());
    std::vector<uint32_t> seen(g.N,0), frontier, next;
    uint32_t stamp=0;
    for(uint32_t root: roots){
        ++stamp; frontier.clear(); frontier.push_back(root); seen[root]=stamp;
        RootStats s;
        for(int d=1; d<=maxd; ++d){
            next.clear();
            for(uint32_t v:frontier){
                for(uint32_t u=g.head[v];u!=UINT32_MAX;u=g.nxt[u]) if(seen[u]!=stamp){seen[u]=stamp;next.push_back(u);}
            }
            uint64_t c=next.size();
            s.l[d]=c;
            frontier.swap(next);
        }
        out.push_back(s);
    }
    return out;
}

static std::vector<uint64_t> multi_source_union(const Graph& g, const std::vector<uint32_t>& roots, const std::vector<int>& depths) {
    int maxd=*std::max_element(depths.begin(),depths.end());
    std::vector<int32_t> dist(g.N,-1);
    std::vector<uint32_t> q; q.reserve(g.N);
    for(uint32_t r:roots) if(dist[r]<0){dist[r]=0;q.push_back(r);}
    std::vector<uint64_t> counts(maxd+1,0);
    for(size_t h=0;h<q.size();++h){
        uint32_t v=q[h]; int d=dist[v]; counts[d]++;
        if(d==maxd) continue;
        for(uint32_t u=g.head[v];u!=UINT32_MAX;u=g.nxt[u]) if(dist[u]<0){dist[u]=d+1;q.push_back(u);}
    }
    std::vector<uint64_t> result; result.reserve(depths.size());
    for(int d:depths){uint64_t s=0;for(int i=0;i<=d;++i)s+=counts[i];result.push_back(s);}
    return result;
}

int main(int argc,char**argv){
    if(argc<6){std::cerr<<"usage: reverse_audit n ell reps roots_per_rep seed\n";return 2;}
    int n=std::stoi(argv[1]), ell=std::stoi(argv[2]), reps=std::stoi(argv[3]), M=std::stoi(argv[4]); uint64_t seed0=std::stoull(argv[5]);
    int k=n*ell; uint32_t N=1u<<k;
    if(k>22){std::cerr<<"k too large for this full-graph audit\n";return 2;}
    std::ofstream out("step4_reverse_tree_audit_n"+std::to_string(n)+"_ell"+std::to_string(ell)+".csv");
    out<<"n,k,ell,rep,kind,roots,depth,mean_frontier,mean_cumulative,median_frontier,mean_indegree_root,mean_total_reverse_ball\n";
    const std::vector<int> depths={1,2,3,4,5,6,7,8};
    for(int rep=0;rep<reps;++rep){
        uint64_t s=seed0+uint64_t(rep)*0x9e3779b97f4a7c15ULL;
        Graph cand=make_candidate(n,ell,s^0x123456789abcdef0ULL);
        Graph rnd=make_random_control(N,s^0xfedcba9876543210ULL);
        cand.build_reverse(); rnd.build_reverse();
        std::mt19937_64 rr(s^0xa5a5a5a55a5a5a5aULL);
        std::vector<uint32_t> starts; starts.reserve(M);
        for(int i=0;i<M;++i) starts.push_back(uint32_t(rr()%N));
        std::vector<uint32_t> rc, rrts;rc.reserve(M);rrts.reserve(M);
        for(uint32_t x:starts){rc.push_back(cand.f[x]);rrts.push_back(rnd.f[x]);}
        // Per-root reverse tree statistics. Frontier counts are exclusive levels.
        for(int which=0;which<2;++which){
            const Graph& g=which?rnd:cand; const auto& roots=which?rrts:rc;
            auto stats=per_root_stats(g,roots,8);
            std::vector<uint64_t> indeg; indeg.reserve(M);
            for(uint32_t r:roots){uint64_t d=0;for(uint32_t u=g.head[r];u!=UINT32_MAX;u=g.nxt[u])++d;indeg.push_back(d);}
            std::sort(indeg.begin(),indeg.end());
            for(int d=1;d<=8;++d){
                std::vector<uint64_t> front; front.reserve(M);uint64_t cum=0;
                for(auto &z:stats){uint64_t v=z.l[d];front.push_back(v);uint64_t c=0;for(int j=1;j<=d;++j)c+=z.l[j];cum+=c;}
                std::sort(front.begin(),front.end());
                double mf=std::accumulate(front.begin(),front.end(),0.0)/M;
                double mc=double(cum)/M;
                double med=front[M/2];
                double mi=double(std::accumulate(indeg.begin(),indeg.end(),uint64_t(0)))/M;
                out<<n<<","<<k<<","<<ell<<","<<rep<<","<<(which?"random_control":"candidate")<<","<<M<<","<<d<<","<<std::setprecision(10)<<mf<<","<<mc<<","<<med<<","<<mi<<",0\n";
            }
        }
        // Multi-source reverse balls from same sampled start set's outputs.
        for(int which=0;which<2;++which){
            const Graph& g=which?rnd:cand; const auto& roots=which?rrts:rc;
            auto uni=multi_source_union(g,roots,depths);
            for(size_t z=0;z<depths.size();++z){
                out<<n<<","<<k<<","<<ell<<","<<rep<<","<<(which?"random_control":"candidate")<<","<<M<<","<<depths[z]<<",0,0,0,0,"<<uni[z]<<"\n";
            }
        }
        std::cerr<<"rep "<<rep+1<<"/"<<reps<<" done for k="<<k<<"\n";
    }
}
