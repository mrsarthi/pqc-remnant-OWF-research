#!/usr/bin/env python3
"""Small-instance fixed-A cache coverage experiment for F_A.

Standard-library only. Reproduces the two experiment families reported in
step4_reversible_pebbling_and_fixed_A_preprocessing_2026-12-25.md.

The 'best-centre' experiment is deliberately omniscient: it computes the
best cache set after seeing the entire small mapping. It is a diagnostic
upper bound for this cache strategy, NOT a polynomial-time preprocessing
algorithm.
"""
from __future__ import annotations

import random
import statistics
import time
from typing import Callable


def make_candidate_map(n: int, ell: int, rng: random.Random) -> list[int]:
    q = 1 << ell
    k = n * ell
    N = 1 << k
    A = [[rng.randrange(q) for _ in range(k)] for _ in range(n)]
    out: list[int] = []
    for packed_x in range(N):
        bits: list[int] = []
        for r in range(n):
            xr = (packed_x >> (r * ell)) & (q - 1)
            bits.extend((xr >> b) & 1 for b in range(ell))
        packed_y = 0
        for r in range(n):
            yr = (-sum(A[r][j] * bits[j] for j in range(k))) % q
            packed_y |= yr << (r * ell)
        out.append(packed_y)
    return out


def random_map(N: int, rng: random.Random, fixed_zero: bool = False) -> list[int]:
    if fixed_zero:
        return [0] + [rng.randrange(N) for _ in range(N - 1)]
    return [rng.randrange(N) for _ in range(N)]


def reverse_neighbourhood_masks(f: list[int], cutoff: int) -> list[int]:
    """For each s, return bitmask of x with f^t(x)=s for some 0<=t<=cutoff."""
    N = len(f)
    predecessors = [0] * N
    for x, y in enumerate(f):
        predecessors[y] |= 1 << x

    result: list[int] = []
    for s in range(N):
        frontier = 1 << s
        seen = frontier
        for _ in range(cutoff):
            new_frontier = 0
            z = frontier
            while z:
                low = z & -z
                parent = low.bit_length() - 1
                z -= low
                new_frontier |= predecessors[parent]
            seen |= new_frontier
            frontier = new_frontier
            if not frontier:
                break
        result.append(seen)
    return result


def best_coverage_one_or_two(masks: list[int], M: int) -> int:
    if M == 1:
        return max(mask.bit_count() for mask in masks)
    if M == 2:
        best = 0
        for i, left in enumerate(masks):
            for right in masks[i + 1 :]:
                best = max(best, (left | right).bit_count())
        return best
    raise ValueError("This reproduction script supports M=1 or M=2.")


def fixed_zero_hit_fraction(f: list[int], cutoff: int) -> float:
    N = len(f)
    hits = 0
    for x in range(N):
        y = x
        if y == 0:
            hits += 1
            continue
        for _ in range(cutoff):
            y = f[y]
            if y == 0:
                hits += 1
                break
    return hits / N


def run_best_centres() -> None:
    n, ell, samples = 2, 3, 1000
    N = 1 << (n * ell)
    cutoffs = (1, 2, 4, 8, 16)
    rng = random.Random(94521 + n * 10 + ell)
    candidate_values = {(d, M): [] for d in cutoffs for M in (1, 2)}
    random_values = {(d, M): [] for d in cutoffs for M in (1, 2)}

    started = time.time()
    for _ in range(samples):
        f = make_candidate_map(n, ell, rng)
        g = random_map(N, rng)
        for d in cutoffs:
            f_masks = reverse_neighbourhood_masks(f, d)
            g_masks = reverse_neighbourhood_masks(g, d)
            for M in (1, 2):
                candidate_values[d, M].append(best_coverage_one_or_two(f_masks, M) / N)
                random_values[d, M].append(best_coverage_one_or_two(g_masks, M) / N)

    print(f"Best-centre diagnostic: n={n}, ell={ell}, N={N}, samples={samples}")
    print("cutoff,M,candidate_mean,random_map_mean,candidate_median,random_map_median")
    for d in cutoffs:
        for M in (1, 2):
            a = candidate_values[d, M]
            b = random_values[d, M]
            print(
                f"{d},{M},{statistics.mean(a):.6f},{statistics.mean(b):.6f},"
                f"{statistics.median(a):.6f},{statistics.median(b):.6f}"
            )
    print(f"elapsed_seconds={time.time() - started:.2f}\n")


def run_known_zero(n: int, ell: int, samples: int, cutoffs: tuple[int, ...]) -> None:
    N = 1 << (n * ell)
    rng = random.Random(881 + n * 10 + ell)
    candidate_values = {d: [] for d in cutoffs}
    random_values = {d: [] for d in cutoffs}
    started = time.time()
    for _ in range(samples):
        f = make_candidate_map(n, ell, rng)
        g = random_map(N, rng, fixed_zero=True)
        for d in cutoffs:
            candidate_values[d].append(fixed_zero_hit_fraction(f, d))
            random_values[d].append(fixed_zero_hit_fraction(g, d))

    print(f"Known-zero cache: n={n}, ell={ell}, N={N}, samples={samples}")
    print("cutoff,candidate_mean,random_f0_fixed_mean,candidate_median,random_median")
    for d in cutoffs:
        a = candidate_values[d]
        b = random_values[d]
        print(
            f"{d},{statistics.mean(a):.6f},{statistics.mean(b):.6f},"
            f"{statistics.median(a):.6f},{statistics.median(b):.6f}"
        )
    print(f"elapsed_seconds={time.time() - started:.2f}\n")


def main() -> None:
    run_best_centres()
    run_known_zero(2, 3, 5000, (1, 2, 4, 8, 16, 32))
    run_known_zero(2, 4, 1000, (1, 2, 4, 8, 16, 32, 64))


if __name__ == "__main__":
    main()
