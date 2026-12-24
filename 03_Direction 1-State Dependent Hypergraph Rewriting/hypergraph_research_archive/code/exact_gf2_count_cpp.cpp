#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>
#include <bit>
#include <vector>

int main(int argc, char** argv) {
    if (argc != 2) {
        std::cerr << "Usage: exact_gf2_count_cpp INSTANCE.txt\n";
        return 2;
    }
    std::ifstream in(argv[1]);
    if (!in) { std::cerr << "Cannot open input\n"; return 2; }
    int n, m, d, target;
    in >> n >> m >> d >> target;
    if (!in || n > 63 || d > 30) {
        std::cerr << "Unsupported dimensions: require n<=63 and nullity<=30\n";
        return 2;
    }
    std::vector<uint64_t> basis(d), edges(m);
    for (auto &x : basis) in >> x;
    for (auto &x : edges) in >> x;
    if (!in) { std::cerr << "Malformed input\n"; return 2; }

    // Enumerate the affine GF(2) solution space in Gray-code order.
    // The caller has already supplied a basis of A z = 0; the balanced
    // 6-in-12 case has target=6 for the original integer constraints.
    const uint64_t total = uint64_t(1) << d;
    uint64_t x = 0, prev_gray = 0, count = 0;
    std::vector<uint64_t> solutions;
    for (uint64_t i = 0; i < total; ++i) {
        uint64_t gray = i ^ (i >> 1);
        if (i) {
            uint64_t diff = gray ^ prev_gray;
            int bit = std::countr_zero(diff);
            x ^= basis[bit];
        }
        prev_gray = gray;
        bool ok = true;
        for (uint64_t e : edges) {
            if (std::popcount(x & e) != target) { ok = false; break; }
        }
        if (ok) {
            ++count;
            if (solutions.size() < 100) solutions.push_back(x);
        }
    }
    std::cout << "n=" << n << " m=" << m << " nullity=" << d
              << " candidates=" << total << " exact_solutions=" << count << "\n";
    for (uint64_t s : solutions) std::cout << "solution_mask=" << s << "\n";
    return 0;
}
