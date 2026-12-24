#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
#include <bit>
using u128 = unsigned __int128;
static u128 parse_u128(const std::string& s) {
    u128 v=0;
    for(char c:s){ if(c<'0'||c>'9') throw std::runtime_error("invalid u128"); v=v*10+static_cast<unsigned>(c-'0'); }
    return v;
}
static u128 pop128(u128 x) {
    return static_cast<u128>(__builtin_popcountll(static_cast<unsigned long long>(x))) +
           static_cast<u128>(__builtin_popcountll(static_cast<unsigned long long>(x>>64)));
}
int main(int argc,char**argv){
    if(argc!=2){std::cerr<<"Usage: exact_gf2_count_cpp128 INSTANCE.txt\n";return 2;}
    std::ifstream in(argv[1]); if(!in){std::cerr<<"Cannot open input\n";return 2;}
    int n,m,d,target; in>>n>>m>>d>>target;
    if(!in||n>120||d>32){std::cerr<<"Unsupported dimensions: require n<=120 and nullity<=32\n";return 2;}
    std::vector<u128> basis(d),edges(m);
    std::string tok;
    for(auto &x:basis){in>>tok;x=parse_u128(tok);}
    for(auto &x:edges){in>>tok;x=parse_u128(tok);}
    if(!in){std::cerr<<"Malformed input\n";return 2;}
    const uint64_t total=uint64_t(1)<<d;
    u128 x=0;uint64_t prev=0,count=0;
    for(uint64_t i=0;i<total;++i){
        uint64_t gray=i^(i>>1);
        if(i){uint64_t diff=gray^prev;int bit=std::countr_zero(diff);x^=basis[bit];}
        prev=gray;bool ok=true;
        for(u128 e:edges){if(pop128(x&e)!=static_cast<u128>(target)){ok=false;break;}}
        if(ok)++count;
    }
    std::cout<<"n="<<n<<" m="<<m<<" nullity="<<d<<" candidates="<<total<<" exact_solutions="<<count<<"\n";
    return 0;
}
