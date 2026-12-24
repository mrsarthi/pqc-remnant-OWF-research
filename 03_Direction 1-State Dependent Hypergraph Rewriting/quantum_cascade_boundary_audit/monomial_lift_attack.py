#!/usr/bin/env python3
"""Exact test of ANF/Carleman monomial-feature state lifts for F_A.

The encoding phi_D(x) consists of every square-free Boolean monomial
of degree <= D in the k input bits. It is injective for D>=1.

An exact linear update phi_D(F_A(x)) = M phi_D(x) can exist only if every
coordinate feature after applying F_A has ANF degree <=D. This script tests
that necessary-and-sufficient closure condition on exhaustive toy domains.

This is a restricted redundant-encoding family, not a search over all
polynomial-size encodings and not a quantum attack/lower-bound proof.
"""
from __future__ import annotations
import itertools
import json
from pathlib import Path
import numpy as np


def build_F_table(n: int, ell: int, A: np.ndarray) -> np.ndarray:
    q = 1 << ell
    k = n * ell
    N = 1 << k
    idx = np.arange(N, dtype=np.int64)
    states = np.stack([((idx >> (i * ell)) & (q - 1)) for i in range(n)], axis=1)
    shifts = np.arange(ell, dtype=np.int64)
    bits = np.stack([((states[:, i, None] >> shifts[None, :]) & 1)
                     for i in range(n)], axis=1).reshape(N, k)
    out = (-bits @ A.T) % q
    out_bits = np.stack([((out[:, i, None] >> shifts[None, :]) & 1)
                         for i in range(n)], axis=1).reshape(N, k)
    powers = (1 << np.arange(k, dtype=np.int64))[None, :]
    return (out_bits * powers).sum(axis=1).astype(np.int64)


def anf_coeffs(truth: np.ndarray, k: int) -> np.ndarray:
    c = truth.astype(np.uint8).copy()
    N = 1 << k
    for j in range(k):
        bit = 1 << j
        for mask in range(N):
            if mask & bit:
                c[mask] ^= c[mask ^ bit]
    return c


def anf_degree(truth: np.ndarray, k: int) -> int:
    coeff = anf_coeffs(truth, k)
    indices = np.flatnonzero(coeff)
    return max((int(i).bit_count() for i in indices), default=0)


def feature_count(k: int, D: int) -> int:
    return sum(math_comb(k, r) for r in range(D + 1))


def math_comb(n: int, r: int) -> int:
    from math import comb
    return comb(n, r)


def feature_lift_closure(F: np.ndarray, k: int, D: int) -> dict:
    out_bits = ((F[:, None] >> np.arange(k)[None, :]) & 1).astype(np.uint8)
    feature_list = [S for degree in range(D + 1)
                    for S in itertools.combinations(range(k), degree)]
    maximum = 0
    witness = None
    for S in feature_list:
        if not S:
            values = np.ones(1 << k, dtype=np.uint8)
        else:
            values = np.prod(out_bits[:, S], axis=1).astype(np.uint8)
        degree = anf_degree(values, k)
        maximum = max(maximum, degree)
        if degree > D and witness is None:
            witness = {"feature_input_subset": list(S),
                       "degree_after_transition": degree}
    return {
        "feature_count": len(feature_list),
        "max_anf_degree_after_transition": maximum,
        "closed_under_one_transition": maximum <= D,
        "first_nonclosure_witness": witness,
    }


def run(instances: int = 12, seed_base: int = 70124) -> dict:
    n, ell, q = 4, 2, 4
    k = n * ell
    D_values = [1, 2, 4, 8]
    rows = []
    summaries = {D: {"closed": 0, "max_degree": [], "feature_count": None}
                 for D in D_values}
    degree_by_T = {T: [] for T in range(1, 5)}

    for instance in range(instances):
        rng = np.random.default_rng(seed_base + instance)
        A = rng.integers(0, q, size=(n, k), dtype=np.int64)
        F = build_F_table(n, ell, A)

        current = np.arange(1 << k, dtype=np.int64)
        iterate_rows = []
        for T in range(1, 5):
            current = F[current]
            bits = ((current[:, None] >> np.arange(k)[None, :]) & 1).astype(np.uint8)
            degrees = [anf_degree(bits[:, i], k) for i in range(k)]
            row = {"T": T, "max_output_anf_degree": max(degrees),
                   "mean_output_anf_degree": float(np.mean(degrees)),
                   "output_bit_degrees": degrees}
            iterate_rows.append(row)
            degree_by_T[T].append(row["max_output_anf_degree"])

        closure_rows = {}
        for D in D_values:
            test = feature_lift_closure(F, k, D)
            closure_rows[str(D)] = test
            summaries[D]["closed"] += int(test["closed_under_one_transition"])
            summaries[D]["max_degree"].append(test["max_anf_degree_after_transition"])
            summaries[D]["feature_count"] = test["feature_count"]
        rows.append({"instance": instance, "seed": seed_base + instance,
                     "A": A.tolist(), "iterated_output_degrees": iterate_rows,
                     "lift_closure": closure_rows})

    return {
        "title": "ANF monomial-feature lift closure audit",
        "classification": "exact exhaustive Boolean-function test on toy instances; restricted redundant-encoding family only",
        "parameters": {"n": n, "ell": ell, "q": q, "k": k,
                       "instances": instances, "seed_base": seed_base,
                       "A_distribution": "uniform independent entries in Z_q"},
        "definition": "phi_D(x) consists of all square-free monomials in the k input bits of degree at most D; update closure requires every coordinate of phi_D(F_A(x)) to have ANF degree at most D",
        "iterate_degree_summary": {
            str(T): {"samples": len(vals), "min_max_degree": int(min(vals)),
                     "mean_max_degree": float(np.mean(vals)),
                     "max_max_degree": int(max(vals))}
            for T, vals in degree_by_T.items()
        },
        "lift_summary": {
            str(D): {"feature_count": summaries[D]["feature_count"],
                     "instances_closed": summaries[D]["closed"],
                     "instances_total": instances,
                     "mean_max_degree_after_transition": float(np.mean(summaries[D]["max_degree"])),
                     "min_max_degree_after_transition": int(min(summaries[D]["max_degree"])),
                     "max_max_degree_after_transition": int(max(summaries[D]["max_degree"]))}
            for D in D_values
        },
        "rows": rows,
        "limitations": [
            "Only n=4, ell=2, k=8 toy instances are tested.",
            "This tests exact linear closure of the standard monomial feature lift, not all nonlinear encodings.",
            "No quantum circuit is synthesized and no circuit-depth lower bound is proved.",
            "A different polynomial-size encoding could in principle behave differently."
        ]
    }


def main() -> None:
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, default=Path("monomial_lift_results.json"))
    p.add_argument("--instances", type=int, default=12)
    p.add_argument("--seed-base", type=int, default=70124)
    args = p.parse_args()
    result = run(args.instances, args.seed_base)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(args.out),
                      "iterate_degree_summary": result["iterate_degree_summary"],
                      "lift_summary": result["lift_summary"]}, indent=2))

if __name__ == "__main__":
    main()
