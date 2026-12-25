#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <random>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using Clock = chrono::steady_clock;

static vector<uint32_t> make_candidate_map(int n, int ell, uint64_t seed) {
    const int k = n * ell;
    const uint32_t N = 1u << k;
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

struct CacheBuild {
    vector<uint32_t> states;
    uint64_t evals = 0;
    uint64_t raw_entries = 0;
    uint64_t collision_checks = 0;
    uint64_t table_bytes = 0;
    uint64_t verification_checks = 0;
};

static CacheBuild build_full_orbit_cache(const vector<uint32_t>& f, uint32_t B,
                                          uint64_t T, int dmax, uint64_t seed) {
    mt19937_64 rng(seed);
    const uint32_t mask = static_cast<uint32_t>(f.size() - 1u);
    unordered_map<uint32_t, array<uint32_t, 33>> cache;
    cache.reserve(static_cast<size_t>(B) * (dmax + 1));
    CacheBuild out;
    array<uint32_t, 33> prefix{};
    array<uint32_t, 65> tail{};
    for (uint32_t i = 0; i < B; ++i) {
        uint32_t state = static_cast<uint32_t>(rng() & mask);
        const uint64_t final_step = T + static_cast<uint64_t>(dmax);
        for (uint64_t step = 0; step <= final_step; ++step) {
            if (step <= static_cast<uint64_t>(dmax))
                prefix[static_cast<size_t>(step)] = state;
            if (step >= T - static_cast<uint64_t>(dmax) && step <= final_step)
                tail[static_cast<size_t>(step - (T - dmax))] = state;
            if (step < final_step) state = f[state];
        }
        out.evals += final_step;
        for (int j = 0; j <= dmax; ++j) {
            const uint32_t u = prefix[j];
            auto it = cache.find(u);
            if (it == cache.end()) {
                array<uint32_t, 33> row{};
                for (int t = 0; t <= dmax; ++t)
                    row[t] = tail[dmax - t + j];
                cache.emplace(u, row);
                out.raw_entries++;
            } else {
                ++out.collision_checks;
                for (int t = 0; t <= dmax; ++t) {
                    const uint32_t expected = tail[dmax - t + j];
                    if (it->second[t] != expected) {
                        cerr << "cache consistency failure: same (u,t) has different endpoint\n";
                        exit(3);
                    }
                }
            }
        }
    }
    out.states.reserve(cache.size());
    for (const auto& kv : cache) out.states.push_back(kv.first);
    out.table_bytes = static_cast<uint64_t>(cache.size()) *
                      (sizeof(uint32_t) + sizeof(array<uint32_t, 33>));

    // Independent spot checks: for selected state/offset pairs recompute F^(T-t)(u).
    mt19937_64 vrng(seed ^ 0x5A5A5A5A12345678ULL);
    const size_t checks = min<size_t>(512, cache.size());
    for (size_t c = 0; c < checks; ++c) {
        const uint32_t u = out.states[vrng() % out.states.size()];
        const int t = static_cast<int>(vrng() % (dmax + 1));
        const auto& row = cache.find(u)->second;
        uint32_t v = u;
        for (uint64_t s = 0; s < T - static_cast<uint64_t>(t); ++s) v = f[v];
        if (v != row[t]) {
            cerr << "cache output spot-check failed\n";
            exit(4);
        }
        ++out.verification_checks;
    }
    return out;
}

struct CSR { vector<uint32_t> offset, edges; };
static CSR make_reverse_csr(const vector<uint32_t>& f) {
    const uint32_t N = static_cast<uint32_t>(f.size());
    CSR g; g.offset.assign(static_cast<size_t>(N) + 1u, 0u);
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
    vector<uint8_t> seen(N, 0), depth(N, 0);
    vector<uint32_t> queue;
    queue.reserve(min<uint64_t>(N, max<uint64_t>(1024, seeds.size() * 64ULL)));
    for (uint32_t s : seeds) if (!seen[s]) { seen[s] = 1; queue.push_back(s); }
    size_t head = 0;
    while (head < queue.size()) {
        const uint32_t u = queue[head++];
        const uint8_t du = depth[u];
        if (du >= max_depth) continue;
        for (uint32_t p = g.offset[u]; p < g.offset[u + 1u]; ++p) {
            const uint32_t v = g.edges[p];
            if (!seen[v]) { seen[v] = 1; depth[v] = static_cast<uint8_t>(du + 1u); queue.push_back(v); }
        }
    }
    return queue.size();
}

static void run_setting(int n, int ell, int samples, uint64_t seedtag) {
    const int k = n * ell;
    const uint32_t N = 1u << k;
    const uint32_t B = static_cast<uint32_t>(k * k * k);
    const uint64_t T = static_cast<uint64_t>(k) * k;
    const array<int, 4> ds{4, 8, 16, 32};
    cout << "# setting n=" << n << " ell=" << ell << " k=" << k << " N=" << N
         << " B=" << B << " sample_prefix_states_upper=" << (static_cast<uint64_t>(B) * 33ULL)
         << " prefix_fraction_upper=" << (static_cast<double>(B) * 33.0 / N)
         << " T=k^2=" << T << " precompute_orbit_evals_per_start=" << (T + 32)
         << " samples=" << samples << '\n';
    for (int s = 0; s < samples; ++s) {
        const uint64_t base = 0xC0FFEE123456789ULL + static_cast<uint64_t>(k) * 100003ULL
                              + static_cast<uint64_t>(s) * 7919ULL + seedtag;
        auto t0 = Clock::now();
        vector<uint32_t> fc = make_candidate_map(n, ell, base + 11);
        CacheBuild cc = build_full_orbit_cache(fc, B, T, 32, base + 23);
        CSR gc = make_reverse_csr(fc);
        for (int d : ds) {
            const uint64_t hits = reverse_bfs_coverage(gc, cc.states, d);
            cout << "candidate," << n << ',' << ell << ',' << k << ',' << s << ',' << d
                 << ',' << setprecision(12) << static_cast<double>(hits) / N << ','
                 << cc.states.size() << ',' << cc.evals << ',' << cc.raw_entries << ','
                 << cc.collision_checks << ',' << cc.table_bytes << ',' << cc.verification_checks << '\n';
        }
        cerr << "candidate k=" << k << " sample=" << (s+1) << '/' << samples
             << " states=" << cc.states.size() << " preproc_evals=" << cc.evals
             << " table_raw_MB=" << fixed << setprecision(1) << cc.table_bytes / 1e6
             << " elapsed=" << chrono::duration<double>(Clock::now()-t0).count() << "s\n";
        fc.clear(); fc.shrink_to_fit();

        auto tr = Clock::now();
        vector<uint32_t> fr = make_random_map(N, base + 37);
        CacheBuild cr = build_full_orbit_cache(fr, B, T, 32, base + 23); // same sampled starts
        CSR gr = make_reverse_csr(fr);
        for (int d : ds) {
            const uint64_t hits = reverse_bfs_coverage(gr, cr.states, d);
            cout << "random," << n << ',' << ell << ',' << k << ',' << s << ',' << d
                 << ',' << setprecision(12) << static_cast<double>(hits) / N << ','
                 << cr.states.size() << ',' << cr.evals << ',' << cr.raw_entries << ','
                 << cr.collision_checks << ',' << cr.table_bytes << ',' << cr.verification_checks << '\n';
        }
        cerr << "random k=" << k << " sample=" << (s+1) << '/' << samples
             << " states=" << cr.states.size() << " preproc_evals=" << cr.evals
             << " table_raw_MB=" << fixed << setprecision(1) << cr.table_bytes / 1e6
             << " elapsed=" << chrono::duration<double>(Clock::now()-tr).count() << "s\n";
    }
}

int main(int argc, char** argv) {
    if (argc != 5) { cerr << "usage: " << argv[0] << " <n> <ell> <samples> <seedtag>\n"; return 2; }
    const int n = stoi(argv[1]), ell = stoi(argv[2]), samples = stoi(argv[3]);
    const uint64_t seedtag = stoull(argv[4]);
    if (n != 2 || (ell != 10 && ell != 12)) return 2;
    cout << "kind,n,ell,k,sample,d,coverage,unique_states,preproc_F_evals,raw_cache_entries,collision_checks,raw_table_bytes,spot_checks\n";
    run_setting(n, ell, samples, seedtag);
    return 0;
}
