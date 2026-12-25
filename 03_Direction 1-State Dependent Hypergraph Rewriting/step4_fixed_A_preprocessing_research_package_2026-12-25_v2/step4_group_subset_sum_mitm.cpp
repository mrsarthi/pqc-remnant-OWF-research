// Reusable meet-in-the-middle preimage solver for F_A(x)=-A G^{-1}(x) mod q.
// Specialization: n=2 and k=2*ell. The left/right half-sum structures are
// constructed once for fixed A and reused across all target queries.
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>

struct Key {
    uint64_t x, y;
    bool operator==(const Key& o) const noexcept { return x==o.x && y==o.y; }
};
struct KeyHash {
    size_t operator()(const Key& v) const noexcept {
        uint64_t z = v.x + 0x9e3779b97f4a7c15ULL;
        z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
        z ^= v.y + 0x94d049bb133111ebULL + (z << 6) + (z >> 2);
        z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
        return static_cast<size_t>(z ^ (z >> 31));
    }
};
static uint64_t splitmix64(uint64_t &x) {
    uint64_t z = (x += 0x9e3779b97f4a7c15ULL);
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return z ^ (z >> 31);
}

int main(int argc, char** argv) {
    if (argc < 5) {
        std::cerr << "Usage: " << argv[0] << " <k even> <ell> <queries> <seed> [output.csv]\n";
        return 2;
    }
    const int k = std::stoi(argv[1]);
    const int ell = std::stoi(argv[2]);
    const int Q = std::stoi(argv[3]);
    uint64_t seed = std::stoull(argv[4]);
    const std::string out = (argc >= 6) ? argv[5] : "step4_group_subset_sum_mitm.csv";
    if (k <= 0 || k % 2 || ell <= 0 || ell > 31 || k != 2*ell || Q <= 0) {
        std::cerr << "This harness requires n=2, k=2*ell, even k, 1<=ell<=31, Q>0.\n";
        return 2;
    }
    const int h=k/2;
    const uint64_t mask=(1ULL<<ell)-1ULL;
    std::vector<Key> A(k);
    for (auto &a : A) { a.x=splitmix64(seed)&mask; a.y=splitmix64(seed)&mask; }

    const uint64_t L=1ULL<<h;
    auto setup_start=std::chrono::steady_clock::now();
    std::unordered_map<Key,uint32_t,KeyHash> left;
    left.reserve(static_cast<size_t>(L*1.5));
    Key cur{0,0};
    uint64_t prevGray=0;
    for (uint64_t i=0;i<L;i++) {
        uint64_t gray=i^(i>>1);
        if (i) {
            uint64_t diff=gray^prevGray;
            int bit=__builtin_ctzll(diff);
            if (gray & diff) { cur.x=(cur.x+A[bit].x)&mask; cur.y=(cur.y+A[bit].y)&mask; }
            else { cur.x=(cur.x-A[bit].x)&mask; cur.y=(cur.y-A[bit].y)&mask; }
        }
        left.emplace(cur,static_cast<uint32_t>(gray));
        prevGray=gray;
    }
    std::vector<Key> right(L);
    cur={0,0}; prevGray=0;
    for (uint64_t i=0;i<L;i++) {
        uint64_t gray=i^(i>>1);
        if (i) {
            uint64_t diff=gray^prevGray;
            int bit=__builtin_ctzll(diff)+h;
            if (gray & diff) { cur.x=(cur.x+A[bit].x)&mask; cur.y=(cur.y+A[bit].y)&mask; }
            else { cur.x=(cur.x-A[bit].x)&mask; cur.y=(cur.y-A[bit].y)&mask; }
        }
        right[i]=cur;
        prevGray=gray;
    }
    auto setup_end=std::chrono::steady_clock::now();
    long long setup_us=std::chrono::duration_cast<std::chrono::microseconds>(setup_end-setup_start).count();

    std::ofstream csv(out);
    if (!csv) { std::cerr << "Cannot open output file\n"; return 3; }
    csv << "query,found,scan_count,query_elapsed_us,verified\n";
    uint64_t totalScans=0, foundCount=0;
    long long totalQueryUs=0;
    for (int qi=0;qi<Q;qi++) {
        // A random binary input b plants a guaranteed preimage for target A*b.
        uint64_t bmask=splitmix64(seed);
        Key target{0,0};
        for (int j=0;j<k;j++) if ((bmask>>j)&1ULL) {
            target.x=(target.x+A[j].x)&mask;
            target.y=(target.y+A[j].y)&mask;
        }
        auto t0=std::chrono::steady_clock::now();
        bool found=false, verified=false;
        uint64_t scans=0;
        for (uint64_t ri=0;ri<L;ri++) {
            Key need{(target.x-right[ri].x)&mask,(target.y-right[ri].y)&mask};
            auto it=left.find(need);
            scans++;
            if (it!=left.end()) {
                uint64_t foundB=static_cast<uint64_t>(it->second) | ((ri^(ri>>1))<<h);
                Key chk{0,0};
                for (int j=0;j<k;j++) if ((foundB>>j)&1ULL) {
                    chk.x=(chk.x+A[j].x)&mask; chk.y=(chk.y+A[j].y)&mask;
                }
                found=true; verified=(chk.x==target.x && chk.y==target.y);
                break;
            }
        }
        auto t1=std::chrono::steady_clock::now();
        long long us=std::chrono::duration_cast<std::chrono::microseconds>(t1-t0).count();
        totalScans+=scans; totalQueryUs+=us; if(found) foundCount++;
        csv << qi << ',' << (found?1:0) << ',' << scans << ',' << us << ',' << (verified?1:0) << '\n';
        if (!found || !verified) {
            std::cerr << "ERROR: planted target not recovered/verified at query " << qi << "\n";
            return 4;
        }
    }
    csv.close();
    std::cout << "k="<<k<<" n=2 ell="<<ell<<" Q="<<Q
              <<" left_unique="<<left.size()<<" right="<<right.size()
              <<" setup_us="<<setup_us<<" mean_scans="<<(double)totalScans/Q
              <<" mean_query_us="<<(double)totalQueryUs/Q
              <<" verified="<<foundCount<<"/"<<Q<<" output="<<out<<"\n";
    return 0;
}
