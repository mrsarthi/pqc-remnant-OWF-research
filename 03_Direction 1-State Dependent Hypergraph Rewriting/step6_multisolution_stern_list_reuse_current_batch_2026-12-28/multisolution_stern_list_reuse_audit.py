#!/usr/bin/env python3
"""Section 66: multi-solution Stern/list-reuse audit.

This experiment asks whether one Stern information-set round can expose
multiple independent low-weight codewords often enough to beat the
single-word cost model.

Toy instances enumerate all matching Stern hits for each valid information
set and compare the observed mean hit count with the random-code expectation
E[A_w] * P_pattern.

The target calculation uses the same Section 61 Stern screen:
N=640,K=320,W=75, ell=25,p=8.
It is an analytic random-code screen, not a cryptographic implementation.
"""
import itertools
import math
import random
import statistics
import collections

def rank_basis_add(basis, x):
    y = x
    while y:
        p = y.bit_length() - 1
        if basis[p]:
            y ^= basis[p]
        else:
            basis[p] = y
            return True
    return False

def rank_rows(rows, n):
    basis = [0] * n
    r = 0
    for x in rows:
        if rank_basis_add(basis, x):
            r += 1
    return r

def invmat(rows, n):
    a = [rows[i] | (1 << (n + i)) for i in range(n)]
    for c in range(n):
        p = next((i for i in range(c, n) if (a[i] >> c) & 1), None)
        if p is None:
            return None
        a[c], a[p] = a[p], a[c]
        for i in range(n):
            if i != c and ((a[i] >> c) & 1):
                a[i] ^= a[c]
    return [x >> n for x in a]

def mv(rows, x):
    y = 0
    for i, r in enumerate(rows):
        y |= ((r & x).bit_count() & 1) << i
    return y

def submatrix(rows, cols):
    return [sum(((r >> c) & 1) << j for j, c in enumerate(cols))
            for r in rows]

def random_full_rank_h(n, rng):
    while True:
        rows = [rng.getrandbits(2 * n) for _ in range(n)]
        if rank_rows(rows, 2 * n) == n:
            return rows

def stern_round(rows, w, p, rng):
    n = len(rows)
    N = 2 * n
    perm = list(range(N))
    rng.shuffle(perm)
    I, J = perm[:n], perm[n:]
    inv = invmat(submatrix(rows, I), n)
    if inv is None:
        return None, 0

    syndromes = [mv(rows, 1 << c) for c in range(N)]
    h = n // 2
    left = collections.defaultdict(list)
    right = collections.defaultdict(list)

    for table, cols in ((left, J[:h]), (right, J[h:])):
        for choice in itertools.combinations(range(h), p):
            s = 0
            mask = 0
            for j in choice:
                s ^= syndromes[cols[j]]
                mask |= 1 << cols[j]
            table[s].append(mask)

    hits = set()
    pair_tests = 0
    for s1, masks1 in left.items():
        for s2, masks2 in right.items():
            pair_tests += len(masks1) * len(masks2)
            xi = mv(inv, s1 ^ s2)
            if xi.bit_count() != w - 2 * p:
                continue
            info_mask = 0
            for j, c in enumerate(I):
                if (xi >> j) & 1:
                    info_mask |= 1 << c
            for a in masks1:
                for b in masks2:
                    hits.add(info_mask | a | b)
    return hits, pair_tests

def all_kernel_weight_count(rows, n, w):
    N = 2 * n
    cols = list(range(N))
    rng = random.Random(99173 + n)
    for _ in range(1000):
        rng.shuffle(cols)
        I, J = cols[:n], cols[n:]
        inv = invmat(submatrix(rows, I), n)
        if inv is not None:
            break
    if inv is None:
        raise RuntimeError("failed to find an information set")

    syndromes = [mv(rows, 1 << c) for c in range(N)]
    count = 0
    for z in range(1 << n):
        syn = 0
        for j, c in enumerate(J):
            if (z >> j) & 1:
                syn ^= syndromes[c]
        info = mv(inv, syn)
        if z.bit_count() + info.bit_count() == w:
            count += 1
    return count

def toy_batch(n, w, p, samples=5, rounds=200):
    out = []
    for sample in range(samples):
        rng = random.Random(1000 + 17 * n + sample)
        rows = random_full_rank_h(n, rng)
        total_weight_w = all_kernel_weight_count(rows, n, w)
        hits_per_valid = []
        independent_per_valid = []
        basis = [0] * (2 * n)
        rejects = 0
        for _ in range(rounds):
            hits, _ = stern_round(rows, w, p, rng)
            if hits is None:
                rejects += 1
                continue
            hits_per_valid.append(len(hits))
            inc = 0
            for x in hits:
                if rank_basis_add(basis, x):
                    inc += 1
            independent_per_valid.append(inc)

        expected_words = math.comb(2 * n, w) / (2 ** n)
        pattern_p = (
            math.comb(n // 2, p) ** 2 *
            math.comb(n, w - 2 * p) /
            math.comb(2 * n, w)
        )
        expected_hits = expected_words * pattern_p
        out.append({
            "sample": sample,
            "weight_w_words": total_weight_w,
            "expected_weight_w_words": expected_words,
            "observed_mean_hits": statistics.mean(hits_per_valid),
            "expected_mean_hits": expected_hits,
            "observed_median_hits": statistics.median(hits_per_valid),
            "observed_mean_independent": statistics.mean(independent_per_valid),
            "reject_rate": rejects / rounds,
        })
    return out

def target_screen():
    N, K, W = 640, 320, 75
    ell, p = 25, 8
    m = K + ell
    r = N - K - ell
    log2 = math.log2
    logC = lambda n, k: log2(math.comb(n, k)) if 0 <= k <= n else float("-inf")

    logA = logC(N, W) - K
    logP = logC(m, p) + logC(r, W - p) - logC(N, W)
    L = logC(m // 2, p // 2)
    log_iter = max(L, 2 * L - ell)
    classical_any = log_iter - logP - logA
    invert = -log2(math.prod(1 - 2 ** (-i) for i in range(1, K + 1)))
    mu_log = logA + logP

    print("TARGET")
    print("log2 E[A_W] =", logA)
    print("E[A_W] =", 2 ** logA)
    print("ell,p =", ell, p)
    print("log2 P_pattern =", logP)
    print("log2 list exponent L =", L)
    print("log2 per-round work exponent =", log_iter)
    print("log2 expected hits/round =", mu_log)
    print("expected hits/round =", 2 ** mu_log)
    print("multiplicity-adjusted Stern exponent =", classical_any)
    print("invertibility overhead =", invert)
    print("with invertibility overhead =", classical_any + invert)
    print("rank multipliers (random-vector model):")
    for t in [1, 2, 4, 8, 16, 32, 64, 128, 256, 320]:
        draws = sum(1 / (1 - 2 ** (j - K)) for j in range(min(t, K)))
        print(t, "draw multiplier log2 =", log2(draws),
              "total exponent =", classical_any + log2(draws))

if __name__ == "__main__":
    for args in [(12, 6, 2), (16, 6, 2), (20, 8, 3)]:
        print("\nTOY", args)
        for row in toy_batch(*args):
            print(row)
    print()
    target_screen()
