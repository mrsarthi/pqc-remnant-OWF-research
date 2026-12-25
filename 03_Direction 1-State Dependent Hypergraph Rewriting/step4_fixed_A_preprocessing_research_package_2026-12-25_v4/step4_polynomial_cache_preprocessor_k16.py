#!/usr/bin/env python3
"""Reproduce the polynomial-sample fixed-A cache experiment (n=2, ell=8).

The cache selector uses only k^3 sampled orbit walks. The full mapping is
materialized only by the evaluator to measure coverage, not by the selector.
Standard-library only; expected runtime is roughly 25 seconds.
"""
from __future__ import annotations

import random
import statistics
import time


def make_matrix(n: int, ell: int, rng: random.Random) -> list[list[int]]:
    q = 1 << ell
    k = n * ell
    return [[rng.randrange(q) for _ in range(k)] for _ in range(n)]


def eval_F(x: int, n: int, ell: int, A: list[list[int]]) -> int:
    q = 1 << ell
    k = n * ell
    y = 0
    for r in range(n):
        total = 0
        for j in range(k):
            if (x >> j) & 1:
                total -= A[r][j]
        y |= (total % q) << (r * ell)
    return y


def random_map_with_fixed_zero(N: int, rng: random.Random) -> list[int]:
    return [0] + [rng.randrange(N) for _ in range(N - 1)]


def polynomial_sample_selector(
    f: list[int], B: int, cutoffs: tuple[int, ...], cache_sizes: tuple[int, ...], rng: random.Random
) -> dict[tuple[int, int], list[int]]:
    """Select cache centres from B sampled trajectories using sparse counters."""
    N = len(f)
    d_max = max(cutoffs)
    counts = [dict() for _ in cutoffs]
    for _ in range(B):
        x = rng.randrange(N)
        for t in range(d_max + 1):
            for index, d in enumerate(cutoffs):
                if t <= d:
                    counts[index][x] = counts[index].get(x, 0) + 1
            x = f[x]

    result: dict[tuple[int, int], list[int]] = {}
    for index, d in enumerate(cutoffs):
        ranked = sorted(counts[index], key=lambda state: (-counts[index][state], state))
        for M in cache_sizes:
            result[d, M] = ranked[:M]
    return result


def measure_coverage(f: list[int], S: list[int], d: int, Q: int, rng: random.Random) -> float:
    """Evaluator-only estimate over Q fresh uniform starts."""
    cached = set(S)
    N = len(f)
    hits = 0
    for _ in range(Q):
        x = rng.randrange(N)
        if x in cached:
            hits += 1
            continue
        for _ in range(d):
            x = f[x]
            if x in cached:
                hits += 1
                break
    return hits / Q


def main() -> None:
    n, ell = 2, 8
    k = n * ell
    N = 1 << k
    B = k**3
    Q = 20_000
    samples = 24
    cutoffs = (4, 8, 16, 32)
    cache_sizes = (1, 4, 16)
    results = {(d, M): [[], []] for d in cutoffs for M in cache_sizes}
    started = time.time()

    for sample in range(samples):
        rng_A = random.Random(600_000 + sample)
        rng_select = random.Random(700_000 + sample)
        rng_queries = random.Random(800_000 + sample)

        A = make_matrix(n, ell, rng_A)
        # Full table is held by the evaluator only, to measure coverage exactly
        # on the sampled query starts. The selector sees only B sampled walks.
        candidate = [eval_F(x, n, ell, A) for x in range(N)]
        random_control = random_map_with_fixed_zero(N, rng_A)

        S_candidate = polynomial_sample_selector(candidate, B, cutoffs, cache_sizes, rng_select)
        S_random = polynomial_sample_selector(random_control, B, cutoffs, cache_sizes, rng_select)

        for d in cutoffs:
            for M in cache_sizes:
                results[d, M][0].append(
                    measure_coverage(candidate, S_candidate[d, M], d, Q, rng_queries)
                )
                results[d, M][1].append(
                    measure_coverage(random_control, S_random[d, M], d, Q, rng_queries)
                )
        print(f"completed matrix {sample + 1}/{samples}", flush=True)

    print(f"n={n}, ell={ell}, k={k}, N={N}, B=k^3={B}, samples={samples}, Q={Q}")
    print("d,M,candidate_mean,random_mean,candidate_sd,random_sd")
    for d in cutoffs:
        for M in cache_sizes:
            candidate_values, random_values = results[d, M]
            print(
                f"{d},{M},{statistics.mean(candidate_values):.6f},"
                f"{statistics.mean(random_values):.6f},"
                f"{statistics.stdev(candidate_values):.6f},"
                f"{statistics.stdev(random_values):.6f}"
            )
    print(f"elapsed_seconds={time.time() - started:.2f}")


if __name__ == "__main__":
    main()
