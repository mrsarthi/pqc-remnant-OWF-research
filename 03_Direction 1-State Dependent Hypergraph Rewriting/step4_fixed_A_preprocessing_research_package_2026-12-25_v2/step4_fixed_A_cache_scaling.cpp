#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

using namespace std;
using Clock = chrono::steady_clock;
static uint64_t GLOBAL_SEEDTAG = 0;

static inline uint32_t eval_matrix(uint32_t x, int n, int ell,
                                   const vector<uint16_t>& A) {
    const uint32_t qmask = (1u << ell) - 1u;
    const int k = n * ell;
    uint32_t y = 0;
    for (int r = 0; r < n; ++r) {
        uint32_t s = 0;
        for (int j = 0; j < k; ++j) {
            if ((x >> j) & 1u) s = (s - A[r * k + j]) & qmask;
        }
        y |= s << (r * ell);
    }
    return y;
}

static vector<uint32_t> make_candidate_map(int n, int ell, uint64_t seed) {
    const int k = n * ell;
    const uint32_t N = 1u << k;
    const uint32_t bitmask = N - 1u;
    const uint32_t qmask = (1u << ell) - 1u;
    mt19937_64 rng(seed);
    vector<uint16_t> A(n * k);
    for (auto& a : A) a = static_cast<uint16_t>(rng() & qmask);
    vector<uint32_t> f(N);
    vector<uint32_t> sums(n, 0);
    uint32_t x = 0;
    for (uint32_t i = 0; i < N; ++i) {
        uint32_t y = 0;
        for (int r = 0; r < n; ++r) y |= sums[r] << (r * ell);
        f[x] = y;
        if (i + 1u < N) {
            const unsigned bit = __builtin_ctz(i + 1u);
            const uint32_t bm = 1u << bit;
            const bool adding = ((x & bm) == 0u);
            for (int r = 0; r < n; ++r) {
                if (adding) sums[r] = (sums[r] - A[r * k + bit]) & qmask;
                else        sums[r] = (sums[r] + A[r * k + bit]) & qmask;
            }
            x ^= bm;
        }
    }
    return f;
}

static vector<uint32_t> make_random_map(uint32_t N, uint64_t seed) {
    mt19937_64 rng(seed);
    vector<uint32_t> f(N);
    f[0] = 0;
    for (uint32_t x = 1; x < N; ++x) f[x] = static_cast<uint32_t>(rng() & (N - 1u));
    return f;
}

struct CacheSelection {
    // [cutoff index][rank 0..15]
    array<array<uint32_t, 16>, 4> centers{};
};

static CacheSelection select_centers(const vector<uint32_t>& f, uint32_t B,
                                     uint64_t seed) {
    const array<int, 4> ds{4, 8, 16, 32};
    mt19937_64 rng(seed);
    unordered_map<uint32_t, array<uint32_t, 4>> counts;
    counts.reserve(static_cast<size_t>(B) * 34u / 2u);
    const uint32_t mask = static_cast<uint32_t>(f.size() - 1u);
    for (uint32_t b = 0; b < B; ++b) {
        uint32_t x = static_cast<uint32_t>(rng() & mask);
        for (int t = 0; t <= 32; ++t) {
            auto it = counts.try_emplace(x, array<uint32_t, 4>{}).first;
            for (int di = 0; di < 4; ++di) if (t <= ds[di]) ++(it->second[di]);
            if (t != 32) x = f[x];
        }
    }
    CacheSelection out;
    for (int di = 0; di < 4; ++di) {
        vector<pair<uint32_t, uint32_t>> ranked;
        ranked.reserve(counts.size());
        for (const auto& kv : counts) ranked.emplace_back(kv.second[di], kv.first);
        const size_t take = min<size_t>(16, ranked.size());
        partial_sort(ranked.begin(), ranked.begin() + take, ranked.end(),
                     [](const auto& a, const auto& b) {
                         if (a.first != b.first) return a.first > b.first;
                         return a.second < b.second;
                     });
        for (size_t i = 0; i < take; ++i) out.centers[di][i] = ranked[i].second;
    }
    return out;
}

struct CSR {
    vector<uint32_t> offset;
    vector<uint32_t> edges;
};

static CSR make_reverse_csr(const vector<uint32_t>& f) {
    const uint32_t N = static_cast<uint32_t>(f.size());
    CSR g;
    g.offset.assign(static_cast<size_t>(N) + 1u, 0u);
    for (uint32_t x = 0; x < N; ++x) ++g.offset[f[x] + 1u];
    for (uint32_t i = 0; i < N; ++i) g.offset[i + 1u] += g.offset[i];
    vector<uint32_t> cursor(g.offset.begin(), g.offset.begin() + N);
    g.edges.resize(N);
    for (uint32_t x = 0; x < N; ++x) {
        const uint32_t y = f[x];
        g.edges[cursor[y]++] = x;
    }
    return g;
}

static uint64_t reverse_bfs_coverage(const CSR& g, const vector<uint32_t>& seeds,
                                     int max_depth) {
    const uint32_t N = static_cast<uint32_t>(g.offset.size() - 1u);
    vector<uint8_t> seen(N, 0);
    vector<uint8_t> depth(N, 0);
    vector<uint32_t> queue;
    queue.reserve(max<size_t>(1024, seeds.size() * 64u));
    for (uint32_t s : seeds) {
        if (!seen[s]) {
            seen[s] = 1;
            depth[s] = 0;
            queue.push_back(s);
        }
    }
    size_t head = 0;
    while (head < queue.size()) {
        const uint32_t u = queue[head++];
        const uint8_t du = depth[u];
        if (du >= max_depth) continue;
        for (uint32_t p = g.offset[u]; p < g.offset[u + 1u]; ++p) {
            const uint32_t v = g.edges[p];
            if (!seen[v]) {
                seen[v] = 1;
                depth[v] = static_cast<uint8_t>(du + 1u);
                queue.push_back(v);
            }
        }
    }
    return static_cast<uint64_t>(queue.size());
}

static array<array<double, 3>, 4> evaluate_coverages(
    const vector<uint32_t>& f, const CacheSelection& sel) {
    const array<int, 4> ds{4, 8, 16, 32};
    const array<int, 3> Ms{1, 4, 16};
    CSR reverse = make_reverse_csr(f);
    const double N = static_cast<double>(f.size());
    array<array<double, 3>, 4> out{};
    for (int di = 0; di < 4; ++di) {
        vector<uint32_t> centers;
        for (int mi = 0; mi < 3; ++mi) {
            centers.assign(sel.centers[di].begin(), sel.centers[di].begin() + Ms[mi]);
            const uint64_t hits = reverse_bfs_coverage(reverse, centers, ds[di]);
            out[di][mi] = static_cast<double>(hits) / N;
        }
    }
    return out;
}

static void print_row(const string& kind, int n, int ell, int k, int sample,
                      int d, int M, double coverage) {
    cout << kind << ',' << n << ',' << ell << ',' << k << ',' << sample << ','
         << d << ',' << M << ',' << setprecision(12) << coverage << '\n';
}

static void run_setting(int n, int ell, int samples) {
    const int k = n * ell;
    const uint32_t N = 1u << k;
    const uint32_t B = static_cast<uint32_t>(k * k * k);
    const uint64_t T = static_cast<uint64_t>(k) * k * k;
    const array<int, 4> ds{4, 8, 16, 32};
    const array<int, 3> Ms{1, 4, 16};
    cout << "# setting n=" << n << " ell=" << ell << " k=" << k
         << " N=" << N << " B=" << B << " Bwalk="
         << (static_cast<uint64_t>(B) * 33u) << " fraction="
         << (static_cast<double>(B) * 33.0 / N) << " T=k^3=" << T
         << " samples=" << samples << '\n';
    for (int s = 0; s < samples; ++s) {
        const uint64_t base = 0xBADC0FFEEULL + static_cast<uint64_t>(k) * 1000003ULL
                              + static_cast<uint64_t>(s) * 7919ULL + GLOBAL_SEEDTAG;
        auto t0 = Clock::now();
        vector<uint32_t> fc = make_candidate_map(n, ell, base + 11);
        CacheSelection sc = select_centers(fc, B, base + 23);
        auto ec = evaluate_coverages(fc, sc);
        // Verify the actual cache residual values on a sample of cache hits.
        // Compute all residual endpoints for the largest cache at each cutoff.
        const int maxM = 16;
        uint64_t endpoint_evals = 0;
        uint64_t checks = 0;
        for (int di = 0; di < 4; ++di) {
            const int d = ds[di];
            for (int mi = 0; mi < maxM; ++mi) {
                uint32_t st = sc.centers[di][mi];
                for (uint64_t t = 0; t < T - static_cast<uint64_t>(d); ++t) {
                    st = fc[st];
                    ++endpoint_evals;
                }
                vector<uint32_t> residual(d + 1);
                residual[d] = st;
                for (int t = d - 1; t >= 0; --t) {
                    st = fc[st];
                    residual[t] = st;
                }
                endpoint_evals += d;
                // Independently verify R[s,t] = F_A^(T-t)(s) for every t.
                for (int t = 0; t <= d; ++t) {
                    uint32_t direct = sc.centers[di][mi];
                    for (uint64_t j = 0; j < T - static_cast<uint64_t>(t); ++j)
                        direct = fc[direct];
                    if (direct != residual[t]) {
                        cerr << "cache residual verification failed\n";
                        exit(3);
                    }
                    ++checks;
                }
            }
        }
        // Candidate output rows.
        for (int di = 0; di < 4; ++di)
            for (int mi = 0; mi < 3; ++mi)
                print_row("candidate", n, ell, k, s, ds[di], Ms[mi], ec[di][mi]);
        const auto cand_seconds = chrono::duration<double>(Clock::now() - t0).count();
        fc.clear(); fc.shrink_to_fit();

        auto tr = Clock::now();
        vector<uint32_t> fr = make_random_map(N, base + 37);
        CacheSelection sr = select_centers(fr, B, base + 23); // paired start states with candidate
        auto er = evaluate_coverages(fr, sr);
        for (int di = 0; di < 4; ++di)
            for (int mi = 0; mi < 3; ++mi)
                print_row("random", n, ell, k, s, ds[di], Ms[mi], er[di][mi]);
        const auto rand_seconds = chrono::duration<double>(Clock::now() - tr).count();
        cerr << "completed n=" << n << " ell=" << ell << " sample=" << (s + 1)
             << "/" << samples << " candidate_s=" << fixed << setprecision(2)
             << cand_seconds << " random_s=" << rand_seconds
             << " residual_checks=" << checks << " residual_eval_count="
             << endpoint_evals << '\n';
    }
}

int main(int argc, char** argv) {
    if (argc != 5) {
        cerr << "usage: " << argv[0] << " <n> <ell> <samples> <seedtag>\n";
        return 2;
    }
    const int n = stoi(argv[1]);
    const int ell = stoi(argv[2]);
    const int samples = stoi(argv[3]);
    const uint64_t seedtag = stoull(argv[4]);
    if (n != 2 || (ell != 10 && ell != 12)) return 2;
    cout << "kind,n,ell,k,sample,d,M,coverage\n";
    // Seed tag separates independent batches while preserving reproducibility.
    // Stored in the process-wide base through a fixed environment-free offset.
    GLOBAL_SEEDTAG = seedtag;
    run_setting(n, ell, samples);
    return 0;
}
