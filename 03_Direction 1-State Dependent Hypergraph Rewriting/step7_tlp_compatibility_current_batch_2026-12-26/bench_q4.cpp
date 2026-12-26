#include <array>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <random>
#include <vector>
#include <bit>

static constexpr int N=320, K=640, WORDS=10;
using Word=uint64_t;

struct RowMasks { std::array<Word,WORDS> m1{}, m2{}, m3{}; };

static inline std::array<uint8_t,N> f_masks(const std::vector<RowMasks>& rows, const std::array<uint8_t,K>& bits) {
    std::array<Word,WORDS> bw{};
    for(int j=0;j<K;j++) if(bits[j]) bw[j>>6] |= Word(1)<<(j&63);
    std::array<uint8_t,N> y{};
    for(int r=0;r<N;r++) {
        uint64_t s=0;
        const auto &R=rows[r];
        for(int w=0;w<WORDS;w++) {
            Word b=bw[w];
            s += std::popcount(b & R.m1[w]);
            s += 2*std::popcount(b & R.m2[w]);
            s += 3*std::popcount(b & R.m3[w]);
        }
        y[r] = uint8_t((-int(s&3)) & 3);
    }
    // pack y into next bit vector in external caller
    return y;
}

static bool verify_against_kat() {
    std::vector<uint8_t> A((N*K+3)/4), xb((N+3)/4), yb((N+3)/4);
    auto rd=[&](const char* p, std::vector<uint8_t>& v){
        std::ifstream f(p, std::ios::binary);
        f.read(reinterpret_cast<char*>(v.data()), v.size());
        return f.good() || f.eof();
    };
    if(!rd("kat_A_packed.bin", A) || !rd("kat_x_packed.bin", xb) || !rd("kat_y_packed.bin", yb)){
        std::fprintf(stderr, "KAT ERROR: failed to read KAT .bin files\n");
        return false;
    }
    std::vector<RowMasks> krows(N);
    for(int r=0;r<N;r++){
        for(int j=0;j<K;j++){
            int a=(A[(r*K+j)>>2]>>(2*((r*K+j)&3)))&3;
            if(a==1) krows[r].m1[j>>6] |= Word(1)<<(j&63);
            if(a==2) krows[r].m2[j>>6] |= Word(1)<<(j&63);
            if(a==3) krows[r].m3[j>>6] |= Word(1)<<(j&63);
        }
    }
    std::array<uint8_t,K> kbits{};
    for(int i=0;i<N;i++){
        int v=(xb[i>>2]>>(2*(i&3)))&3;
        kbits[i]=uint8_t(v&1);
        kbits[N+i]=uint8_t((v>>1)&1);
    }
    auto ky=f_masks(krows, kbits);
    for(int i=0;i<N;i++){
        int exp=(yb[i>>2]>>(2*(i&3)))&3;
        if(ky[i]!=exp){
            std::fprintf(stderr, "KAT FAIL i=%d got=%d exp=%d\n", i, ky[i], exp);
            return false;
        }
    }
    std::printf("bench_q4 KAT PASS (bit-sliced m1/m2/m3 matches kat_y_packed.bin)\n");
    return true;
}

int main(){
    if(!verify_against_kat()) return 1;
    std::mt19937_64 rng(0x7e7e2026ULL);
    std::uniform_int_distribution<int> dA(0,3), db(0,1);
    std::vector<RowMasks> rows(N);
    for(int r=0;r<N;r++){
        for(int j=0;j<K;j++){
            int a=dA(rng);
            if(a==1) rows[r].m1[j>>6] |= Word(1)<<(j&63);
            if(a==2) rows[r].m2[j>>6] |= Word(1)<<(j&63);
            if(a==3) rows[r].m3[j>>6] |= Word(1)<<(j&63);
        }
    }
    std::array<uint8_t,K> bits{};
    for(auto &b:bits) b=db(rng);
    const int iters=20000;
    std::array<uint8_t,N> y{};
    auto t0=std::chrono::steady_clock::now();
    uint64_t checksum=0;
    for(int it=0;it<iters;it++){
        y=f_masks(rows,bits);
        // encode output to 640 bits for next round: first half LSB, second half MSB
        bits.fill(0);
        for(int i=0;i<N;i++){
            bits[i]=y[i]&1;
            bits[N+i]=(y[i]>>1)&1;
            checksum += y[i];
        }
    }
    auto t1=std::chrono::steady_clock::now();
    double sec=std::chrono::duration<double>(t1-t0).count();
    std::printf("N=%d K=%d iters=%d seconds=%.6f iter/s=%.2f avg_us=%.3f checksum=%llu\n",N,K,iters,sec,iters/sec,sec*1e6/iters,(unsigned long long)checksum);
}
