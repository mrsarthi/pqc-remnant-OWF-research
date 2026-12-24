#!/usr/bin/env python3
"""Toy audit of the fixed-matrix basis-trajectory preprocessing attack.

This is a small-integer experiment, NOT a cryptographic security test.

Model:
  p = 2, q = 2**ell, m = n*ell
  g(x) = coordinate-wise base-2 decomposition
  F_A(x) = -A*g(x) mod q

Preprocessing (once per fixed A): evaluate T-step trajectories from each
base input 2**b * e_j.  Online, decompose a fresh x into its m bits, linearly
combine the precomputed final outputs, and check whether the combined trace
is exact binary and whether the guessed output equals F_A^T(x).

Run:
  python fixed_matrix_basis_preprocessing_pilot.py
"""
from __future__ import annotations
import itertools
import json
import math
import random
import statistics
import time
from pathlib import Path


def decompose(x: tuple[int, ...], n: int, ell: int) -> tuple[int, ...]:
    return tuple((v >> b) & 1 for v in x for b in range(ell))


def apply_a(A: list[list[int]], u: tuple[int, ...], q: int) -> tuple[int, ...]:
    return tuple((-sum(a * v for a, v in zip(row, u))) % q for row in A)


def evaluate_trace(A, x, T, q, n, ell):
    current = tuple(x)
    trace = []
    for _ in range(T):
        u = decompose(current, n, ell)
        trace.append(u)
        current = apply_a(A, u, q)
    return current, trace


def preprocess_basis(A, T, q, n, ell):
    """Store a T-step trace and output for each binary-digit basis input."""
    traces, outputs = [], []
    for j in range(n):
        for b in range(ell):
            basis_input = [0] * n
            basis_input[j] = 1 << b
            out, trace = evaluate_trace(A, tuple(basis_input), T, q, n, ell)
            traces.append(trace)
            outputs.append(out)
    return traces, outputs


def online_guess(cache, x, T, q, n, ell):
    traces, outputs = cache
    coefficients = decompose(x, n, ell)
    m = n * ell
    guessed_output = tuple(
        sum(coefficients[k] * outputs[k][i] for k in range(m)) % q
        for i in range(n)
    )
    exact_binary_trace = True
    for t in range(T):
        for r in range(m):
            value = sum(coefficients[k] * traces[k][t][r] for k in range(m))
            if value not in (0, 1):
                exact_binary_trace = False
                break
        if not exact_binary_trace:
            break
    return guessed_output, exact_binary_trace


def iterate_binary_map(A, u, T, q, n, ell):
    current = tuple(u)
    for _ in range(T):
        current = decompose(apply_a(A, current, q), n, ell)
    return current


def mobius_anf_stats(values, m):
    """Return algebraic degree and number of nonzero ANF terms over GF(2)."""
    coeff = list(values)
    N = 1 << m
    for bit_index in range(m):
        bit = 1 << bit_index
        for mask in range(N):
            if mask & bit:
                coeff[mask] ^= coeff[mask ^ bit]
    nonzero = [mask for mask, value in enumerate(coeff) if value]
    degree = max((mask.bit_count() for mask in nonzero), default=-1)
    return degree, len(nonzero)


def run_anf_campaign(seed=20261232, ell=3, Ts=(1, 2, 4, 8), matrices=8):
    """Small truth-table audit for low-degree Boolean-polynomial shortcuts."""
    rng = random.Random(seed)
    rows = []
    for n in range(1, 5):
        m = n * ell
        q = 1 << ell
        N = 1 << m
        for T in Ts:
            max_degrees = []
            term_counts = []
            for _ in range(matrices):
                A = [[rng.randrange(q) for _ in range(m)] for __ in range(n)]
                outputs = [[0] * N for _ in range(m)]
                for mask in range(N):
                    u = tuple((mask >> b) & 1 for b in range(m))
                    result = iterate_binary_map(A, u, T, q, n, ell)
                    for b in range(m):
                        outputs[b][mask] = result[b]
                degrees = []
                terms = []
                for b in range(m):
                    degree, count = mobius_anf_stats(outputs[b], m)
                    degrees.append(degree)
                    terms.append(count)
                max_degrees.append(max(degrees))
                term_counts.append(sum(terms))
            rows.append({
                "n": n,
                "m": m,
                "T": T,
                "matrices": matrices,
                "max_degree_mean": statistics.mean(max_degrees),
                "max_degree_min": min(max_degrees),
                "max_degree_max": max(max_degrees),
                "nonzero_anf_terms_mean": statistics.mean(term_counts),
                "maximum_possible_terms": m * N,
            })
    return rows


def run(seed=20261223, ell=3, Ts=(1, 2, 4, 8), matrices_small=10,
        matrices_large=8, large_samples=4000):
    rng = random.Random(seed)
    rows = []
    for n in range(1, 7):
        q = 1 << ell
        domain_size = q ** n
        if n <= 4:
            challenges = list(itertools.product(range(q), repeat=n))
            matrix_count = matrices_small
            challenge_mode = "exhaustive"
        else:
            matrix_count = matrices_large
            challenge_mode = f"{large_samples} random/matrix"
        for T in Ts:
            output_matches = 0
            binary_traces = 0
            total = 0
            for _ in range(matrix_count):
                A = [[rng.randrange(q) for _ in range(n * ell)] for _ in range(n)]
                cache = preprocess_basis(A, T, q, n, ell)
                if n <= 4:
                    sample = challenges
                else:
                    sample = [tuple(rng.randrange(q) for _ in range(n))
                              for _ in range(large_samples)]
                for x in sample:
                    true_output, _ = evaluate_trace(A, x, T, q, n, ell)
                    guessed_output, binary = online_guess(cache, x, T, q, n, ell)
                    output_matches += (guessed_output == true_output)
                    binary_traces += binary
                    total += 1
            m = n * ell
            rows.append({
                "n": n,
                "ell": ell,
                "q": q,
                "m": m,
                "T": T,
                "matrices": matrix_count,
                "challenge_mode": challenge_mode,
                "samples": total,
                "output_match_count": output_matches,
                "output_match_rate": output_matches / total,
                "exact_binary_trace_count": binary_traces,
                "exact_binary_trace_rate": binary_traces / total,
                "weight_le_1_baseline": (m + 1) / (2 ** m),
                "uniform_output_collision_baseline": 1 / domain_size,
            })
    return rows


def main():
    started = time.time()
    rows = run()
    anf_rows = run_anf_campaign()
    result = {
        "experiment": "fixed_matrix_preprocessing_and_anf_pilot",
        "seed": 20261223,
        "scope": "toy arithmetic only; not cryptographic evidence",
        "model": "F_A(x) = -A * binary_decompose(x) mod q; p=2; q=2^ell",
        "preprocessing": "T-step trajectories for all n*ell digit-basis inputs, for each fixed A",
        "online": "linear combination of stored outputs using fresh challenge bits",
        "elapsed_seconds": round(time.time() - started, 3),
        "basis_attack_results": rows,
        "anf_results": anf_rows,
    }
    out = Path(__file__).with_name("fixed_matrix_basis_preprocessing_pilot_results.json")
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out}")
    print("n  m  T  samples  output-match  exact-binary  wt<=1 baseline")
    for r in rows:
        if r["n"] >= 5 and r["T"] >= 2:
            print(f"{r['n']:>1} {r['m']:>3} {r['T']:>2} {r['samples']:>7} "
                  f"{r['output_match_rate']:.7f} "
                  f"{r['exact_binary_trace_rate']:.7f} "
                  f"{r['weight_le_1_baseline']:.7f}")
    print("\nANF degree audit (small truth tables):")
    print("n  m  T  max-degree mean/min/max  mean nonzero terms / maximum")
    for r in anf_rows:
        print(f"{r['n']:>1} {r['m']:>3} {r['T']:>2} "
              f"{r['max_degree_mean']:.2f}/"
              f"{r['max_degree_min']}/"
              f"{r['max_degree_max']}  "
              f"{r['nonzero_anf_terms_mean']:.1f}/"
              f"{r['maximum_possible_terms']}")


if __name__ == "__main__":
    main()
