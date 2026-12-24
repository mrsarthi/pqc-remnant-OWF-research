#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <set>
#include <string>
#include <vector>

using namespace std;

static bool sample_simple_biregular(
    int N, int M, int L, int q, mt19937_64& rng,
    uint64_t max_attempts, vector<vector<int>>& edges, uint64_t& attempts_used) {
    if (1LL * N * L != 1LL * M * q) return false;
    vector<int> stubs;
    stubs.reserve(static_cast<size_t>(N) * L);
    for (int v = 0; v < N; ++v)
        for (int k = 0; k < L; ++k) stubs.push_back(v);

    vector<uint64_t> seen_stamp(N, 0);
    edges.clear();
    edges.reserve(M);
    for (uint64_t attempt = 1; attempt <= max_attempts; ++attempt) {
        shuffle(stubs.begin(), stubs.end(), rng);
        bool simple = true;
        for (int j = 0; j < M && simple; ++j) {
            const int start = j * q;
            for (int k = 0; k < q; ++k) {
                int v = stubs[start + k];
                const uint64_t stamp = (attempt - 1) * static_cast<uint64_t>(M) + static_cast<uint64_t>(j) + 1;
                if (seen_stamp[v] == stamp) { simple = false; break; }
                seen_stamp[v] = stamp;
            }
        }
        if (simple) {
            edges.assign(M, {});
            for (int j = 0; j < M; ++j) {
                edges[j].assign(stubs.begin() + j*q, stubs.begin() + (j+1)*q);
                sort(edges[j].begin(), edges[j].end());
            }
            attempts_used = attempt;
            return true;
        }
    }
    attempts_used = max_attempts;
    return false;
}

int main(int argc, char** argv) {
    if (argc < 6) {
        cerr << "Usage: " << argv[0] << " n K degree seed output.json [max_attempts]\n";
        return 2;
    }
    const int n = stoi(argv[1]);
    const int K = stoi(argv[2]);
    const int L = stoi(argv[3]);
    const uint64_t seed = stoull(argv[4]);
    const string output = argv[5];
    const uint64_t max_attempts = argc >= 7 ? stoull(argv[6]) : 100000000ULL;
    if (n <= 0 || n % 2 || K <= 0 || K % 2 || L <= 0) {
        cerr << "n, K must be positive even integers; degree must be positive\n";
        return 2;
    }
    const int q = K / 2;
    const int N = n / 2;
    if (1LL * N * L % q != 0) {
        cerr << "N*L must be divisible by q\n";
        return 2;
    }
    const int M = N * L / q;
    if (N < q || M < 1) {
        cerr << "dimensions too small\n";
        return 2;
    }

    mt19937_64 rng(seed);
    vector<vector<int>> left, right;
    uint64_t tries_left = 0, tries_right = 0;
    cerr << "Sampling left incidence graph...\n";
    if (!sample_simple_biregular(N, M, L, q, rng, max_attempts, left, tries_left)) {
        cerr << "left side failed after " << tries_left << " attempts\n";
        return 3;
    }
    cerr << "Left accepted after " << tries_left << " attempts. Sampling right...\n";
    if (!sample_simple_biregular(N, M, L, q, rng, max_attempts, right, tries_right)) {
        cerr << "right side failed after " << tries_right << " attempts\n";
        return 3;
    }

    vector<int> labels(n);
    iota(labels.begin(), labels.end(), 0);
    shuffle(labels.begin(), labels.end(), rng);
    vector<int> planted(labels.begin(), labels.begin() + N);
    sort(planted.begin(), planted.end());
    vector<vector<int>> edges(M);
    vector<int> degree(n, 0);
    for (int j = 0; j < M; ++j) {
        for (int v : left[j]) edges[j].push_back(labels[v]);
        for (int v : right[j]) edges[j].push_back(labels[N + v]);
        sort(edges[j].begin(), edges[j].end());
        if (static_cast<int>(edges[j].size()) != K) return 4;
        int occupied = 0;
        for (int v : edges[j]) {
            if (binary_search(planted.begin(), planted.end(), v)) ++occupied;
            ++degree[v];
        }
        if (occupied != q) return 4;
    }
    for (int d : degree) if (d != L) return 4;

    ofstream out(output);
    if (!out) { cerr << "Could not open output file\n"; return 5; }
    out << "{\n  \"n\": " << n << ",\n  \"K\": " << K << ",\n  \"R\": " << q << ",\n  \"degree\": " << L << ",\n  \"m_edges\": " << M << ",\n  \"seed\": " << seed << ",\n";
    out << "  \"attempts_left\": " << tries_left << ",\n  \"attempts_right\": " << tries_right << ",\n";
    out << "  \"sampler\": \"uniform stub configuration conditioned on simple incidence graphs; independent planted colour sides; repeated full scopes allowed\",\n";
    out << "  \"planted\": [";
    for (size_t i=0; i<planted.size(); ++i) out << (i ? ", " : "") << planted[i];
    out << "],\n  \"edges\": [\n";
    for (int j=0; j<M; ++j) {
        out << "    [";
        for (size_t k=0; k<edges[j].size(); ++k) out << (k ? ", " : "") << edges[j][k];
        out << "]" << (j+1<M ? "," : "") << "\n";
    }
    out << "  ]\n}\n";
    cerr << "Wrote " << output << " (n=" << n << ", L=" << L << ", M=" << M
         << ", attempts=" << tries_left << "+" << tries_right << ")\n";
    return 0;
}
