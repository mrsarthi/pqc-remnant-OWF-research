#!/usr/bin/env python3
"""Small exact audit of the Allcock-Hamoudi-Joux-Klingelhoefer-Santha DP bin table.

Builds one subset-sum residue-count table for a fixed item list and modulus p,
then uses it to unrank subsets for many different target residues.  This checks
that the table is target-independent and that the rank/unrank routine is exact.
It does NOT implement Grover search, quantum RAM, or the paper's full algorithm.
"""
from __future__ import annotations
import csv
import math
import random
from pathlib import Path

OUT = Path('/mnt/data/step4_dp_fixed_A_multi_target_audit.csv')
LOG = Path('/mnt/data/step4_dp_fixed_A_multi_target_audit.txt')
SEED = 20261225


def pack_instance(A, y, q):
    """Exact base-beta product-group -> integer Subset Sum encoding."""
    k = len(A)
    n = len(y)
    h = math.ceil(math.log2(k + 1))
    beta = k * (q - 1) + q * ((1 << h) - 1) + 1
    weights = [sum(A[j][r] * (beta ** r) for r in range(n)) for j in range(k)]
    for r in range(n):
        for u in range(h):
            weights.append(q * (1 << u) * (beta ** r))
    target = sum((y[r] + k * q) * (beta ** r) for r in range(n))
    return weights, target, beta, h


def build_dp(weights, p):
    """dp[i][r] = number of subsets of first i items with sum r mod p."""
    n = len(weights)
    dp = [[0] * p for _ in range(n + 1)]
    dp[0][0] = 1
    for i, w in enumerate(weights, 1):
        prev = dp[i - 1]
        cur = dp[i]
        wr = w % p
        for r in range(p):
            cur[r] = prev[r] + prev[(r - wr) % p]
    return dp


def unrank_subset(weights, p, dp, residue, rank):
    """Return rank-th subset in the paper's binary/colex ordering (0-based)."""
    n = len(weights)
    total = dp[n][residue]
    if not (0 <= rank < total):
        raise ValueError(f'rank {rank} outside bin of size {total}')
    chosen = []
    r = residue
    for i in range(n, 0, -1):
        without_count = dp[i - 1][r]
        if rank >= without_count:
            chosen.append(i - 1)
            rank -= without_count
            r = (r - weights[i - 1]) % p
    if r != 0 or rank != 0:
        raise AssertionError('unrank recurrence failed')
    return tuple(sorted(chosen))


def brute_bins(weights, p):
    bins = [[] for _ in range(p)]
    for mask in range(1 << len(weights)):
        s = sum(weights[i] for i in range(len(weights)) if (mask >> i) & 1)
        bins[s % p].append(mask)
    return bins


def main():
    rng = random.Random(SEED)
    n, ell = 2, 3
    q = 1 << ell
    k = n * ell
    # Avoid all-zero columns, though the encoding works with them too.
    while True:
        A = [[rng.randrange(q) for _ in range(n)] for _ in range(k)]
        if all(any(A[j][r] for r in range(n)) for j in range(k)):
            break
    p = 19
    all_targets = [(a, b) for a in range(q) for b in range(q)]

    # The encoded item list is A-dependent but independent of y.
    weights0, _, beta, h = pack_instance(A, [0] * n, q)
    weights = tuple(weights0)
    dp = build_dp(weights, p)
    bins = brute_bins(weights, p)

    # Exhaustively verify the DP counts and every rank in every residue bin.
    for r in range(p):
        if dp[len(weights)][r] != len(bins[r]):
            raise AssertionError(f'bin count mismatch at residue {r}')
        for rank, mask in enumerate(bins[r]):
            got = unrank_subset(weights, p, dp, r, rank)
            exp = tuple(i for i in range(len(weights)) if (mask >> i) & 1)
            if got != exp:
                raise AssertionError((r, rank, got, exp))

    rows = []
    table_fingerprint = tuple(tuple(row) for row in dp)
    total_targets = 0
    target_residues = set()
    for y in all_targets:
        w2, target, beta2, h2 = pack_instance(A, list(y), q)
        if tuple(w2) != weights or beta2 != beta or h2 != h:
            raise AssertionError('encoded item list unexpectedly depends on target')
        residue = target % p
        target_residues.add(residue)
        # Verify the queried bin and exact-target predicate on all its members.
        exact_count = 0
        for rank in range(dp[len(weights)][residue]):
            subset = unrank_subset(weights, p, dp, residue, rank)
            s = sum(weights[i] for i in subset)
            if s == target:
                exact_count += 1
            elif s % p != target % p:
                raise AssertionError('returned subset not in requested residue bin')
        rows.append({
            'target_y0': y[0], 'target_y1': y[1], 'integer_target': target,
            'target_residue_mod_p': residue,
            'residue_bin_size': dp[len(weights)][residue],
            'exact_preimage_count_in_bin': exact_count,
            'dp_table_rebuilt_for_target': 0,
            'same_A_dependent_weight_list': 1,
        })
        total_targets += 1
    assert tuple(tuple(row) for row in dp) == table_fingerprint

    with OUT.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    msg = (
        f'PASS: {total_targets} distinct target vectors checked for one fixed A.\n'
        f'n={n}, ell={ell}, k={k}, q={q}, encoded item count M={len(weights)}, p={p}.\n'
        f'DP table built once; all {p} residue-bin counts and all subset ranks exhaustively verified.\n'
        f'All target vectors reused the exact same encoded item weights and DP table.\n'
        f'Target residues exercised: {len(target_residues)} of {p}.\n'
        f'This verifies the classical DP/rank-query dependency split only. It does not implement\n'
        f'coherent RAM, Grover search, or a batched quantum algorithm.\n'
        f'Seed={SEED}.\n'
    )
    LOG.write_text(msg)
    print(msg, end='')
    print(f'Wrote {OUT}')

if __name__ == '__main__':
    main()
