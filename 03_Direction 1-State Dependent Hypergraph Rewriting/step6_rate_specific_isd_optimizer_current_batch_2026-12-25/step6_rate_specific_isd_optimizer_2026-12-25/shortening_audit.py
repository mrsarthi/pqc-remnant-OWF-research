#!/usr/bin/env python3
"""Exhaustive small-instance verification of the d0/d1 puncturing identities."""
from __future__ import annotations
import csv
import itertools
from pathlib import Path
import numpy as np


def gf2_rank(A):
    A = np.array(A, dtype=np.uint8).copy()
    m, n = A.shape
    r = 0
    for c in range(n):
        piv = next((i for i in range(r, m) if A[i, c]), None)
        if piv is None:
            continue
        A[[r, piv]] = A[[piv, r]]
        for i in range(m):
            if i != r and A[i, c]:
                A[i] ^= A[r]
        r += 1
        if r == m:
            break
    return r


def min_weight_solution(H, s):
    m, n = H.shape
    best = None
    for bits in itertools.product((0, 1), repeat=n):
        x = np.fromiter(bits, dtype=np.uint8)
        if np.array_equal((H @ x) % 2, s):
            wt = int(x.sum())
            best = wt if best is None else min(best, wt)
    return best


def audit(n, k):
    all_matrices = 1 << (n * k)
    full_rank = 0
    for mask in range(all_matrices):
        A = np.array([(mask >> i) & 1 for i in range(n * k)],
                     dtype=np.uint8).reshape(n, k)
        if gf2_rank(A) != n:
            continue
        full_rank += 1
        vectors = [
            np.fromiter(bits, dtype=np.uint8)
            for bits in itertools.product((0, 1), repeat=k)
        ]
        codewords = [x for x in vectors if np.all((A @ x) % 2 == 0)]
        ones = np.ones(k, dtype=np.uint8)
        d0 = min(int(x.sum()) for x in codewords if x.sum() > 0)
        d1 = min(int((ones ^ x).sum()) for x in codewords)

        candidate_d0 = []
        candidate_d1 = []
        for j in range(k):
            keep = [i for i in range(k) if i != j]
            H = A[:, keep]
            a = A[:, j]
            syndrome_d1 = (A @ ones) % 2
            m0 = min_weight_solution(H, a)
            m1 = min_weight_solution(H, syndrome_d1)
            if m0 is not None:
                candidate_d0.append(m0 + 1)
            if m1 is not None:
                candidate_d1.append(m1)

        assert candidate_d0 and candidate_d1
        assert min(candidate_d0) == d0
        assert min(candidate_d1) == d1

    return {
        "n": n,
        "k": k,
        "all_matrices": all_matrices,
        "full_row_rank_matrices_tested": full_rank,
        "d0_identity_passes": full_rank,
        "d1_identity_passes": full_rank,
        "mismatches": 0,
    }


def main():
    rows = [audit(1, 3), audit(2, 4)]
    out = Path("d0_d1_shortening_audit_reproduced.csv")
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    for row in rows:
        print(row)


if __name__ == "__main__":
    main()
