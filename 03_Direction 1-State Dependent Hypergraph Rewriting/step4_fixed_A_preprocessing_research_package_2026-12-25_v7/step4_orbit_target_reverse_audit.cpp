#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <string>
#include <vector>

struct Graph { uint32_t N; std::vector<uint32_t> f, head, nxt; Graph(uint32_t n):N(n),f(n),head(n,UINT32_MAX),nxt(n,UINT32_MAX){} void reverse(){for(uint32_t x=0;x<N;++x){uint32_t y=f[x];nxt[x]=head[y];head[y]=x;}} };
static uint32_t pack(const std::vector<uint32_t>& c,int ell){uint32_t z=0;for(size_t r=0;r<c.size();++r)z|=(c[r]<<(r*ell));return z;}
static Graph candidate(int n,int ell,uint64_t seed){int k=n*ell;uint32_t N=1u<<k,q=1u<<ell,mask=q-1;std::mt19937_64 rng(seed);std::vector<std::vector<uint32_t>> A(n,std::vector<uint32_t>(k));for(int r=0;r<n;++r)for(int j=0;j<k;++j)A[r][j]=uint32_t(rng()&mask);Graph g(N);std::vector<uint32_t>b(k),out(n);for(uint32_t x=0;x<N;++x){for(int r=0;r<n;++r){uint32_t v=(x>>(r*ell))&mask;for(int s=0;s<ell;++s)b[r*ell+s]=(v>>s)&1u;}for(int r=0;r<n;++r){uint64_t sum=0;for(int j=0;j<k;++j)if(b[j])sum+=A[r][j];out[r]=uint32_t((0-sum)&mask);}g.f[x]=pack(out,ell);}return g;}
static Graph random_map(uint32_t N,uint64_t seed){Graph g(N);std::mt19937_64 rng(seed);for(uint32_t x=0;x<N;++x)g.f[x]=uint32_t(rng()&(N-1));g.f[0]=0;return g;}
static std::vector<uint64_t> reverse_balls(const Graph&g,const std::vector<uint32_t>&roots,const std::vector<int>&ds){int md=*std::max_element(ds.begin(),ds.end());std::vector<int32_t>d(g.N,-1);std::vector<uint32_t>q;q.reserve(g.N);for(auto x:roots)if(d[x]<0){d[x]=0;q.push_back(x);}std::vector<uint64_t> lev(md+1);for(size_t i=0;i<q.size();++i){uint32_t x=q[i];int z=d[x];lev[z]++;if(z==md)continue;for(uint32_t p=g.head[x];p!=UINT32_MAX;p=g.nxt[p])if(d[p]<0){d[p]=z+1;q.push_back(p);}}std::vector<uint64_t>ans;for(int target:ds){uint64_t s=0;for(int z=0;z<=target;++z)s+=lev[z];ans.push_back(s);}return ans;}
int main(int argc,char**argv){if(argc<6){std::cerr<<"usage: orbit_reverse_audit n ell reps M seed\n";return 2;}int n=atoi(argv[1]),ell=atoi(argv[2]),reps=atoi(argv[3]),M=atoi(argv[4]);uint64_t seed0=std::stoull(argv[5]);int k=n*ell;if(k>22){std::cerr<<"k>22 unsupported\n";return 2;}uint32_t N=1u<<k;std::vector<int> stages={0,1,2,4,8,16,32};std::vector<int>ds={1,2,4,8};std::string fn="step4_orbit_target_reverse_n"+std::to_string(n)+"_ell"+std::to_string(ell)+".csv";std::ofstream o(fn);o<<"n,k,ell,rep,kind,orbit_stage,roots_sampled,roots_unique,reverse_depth,reverse_ball_size\n";for(int rep=0;rep<reps;++rep){uint64_t s=seed0+uint64_t(rep)*0x9e3779b97f4a7c15ULL;Graph c=candidate(n,ell,s^0x123456789abcdef0ULL),r=random_map(N,s^0xfedcba9876543210ULL);c.reverse();r.reverse();std::mt19937_64 rg(s^0xa5a5a5a55a5a5a5aULL);std::vector<uint32_t>starts(M);for(auto&x:starts)x=uint32_t(rg()&(N-1));std::vector<uint32_t>curc=starts,curr=starts;for(int stage:stages){if(stage>0){while(true){static int dummy=0;break;} // advance exactly to requested stage below using previous stage difference
        int prev=0; // reset from start for each requested stage (small fixed horizons)
        curc=starts;curr=starts;for(int t=0;t<stage;++t){for(auto&x:curc)x=c.f[x];for(auto&x:curr)x=r.f[x];}
    }
    for(int kind=0;kind<2;++kind){auto roots=kind?curr:curc;std::sort(roots.begin(),roots.end());roots.erase(std::unique(roots.begin(),roots.end()),roots.end());auto balls=reverse_balls(kind?r:c,roots,ds);for(size_t z=0;z<ds.size();++z)o<<n<<","<<k<<","<<ell<<","<<rep<<","<<(kind?"random_control":"candidate")<<","<<stage<<","<<M<<","<<roots.size()<<","<<ds[z]<<","<<balls[z]<<"\n";}
    }
    std::cerr<<"rep "<<rep+1<<"/"<<reps<<" stage-orbit audit k="<<k<<"\n";
  }}
