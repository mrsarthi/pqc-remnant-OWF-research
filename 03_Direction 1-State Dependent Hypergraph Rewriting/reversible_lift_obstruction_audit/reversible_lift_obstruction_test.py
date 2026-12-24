#!/usr/bin/env python3
"""
Audit the distinction between a classical closed redundant lift and a reversible
quantum transition for F_A(x) = -A G^{-1}(x) mod 2^ell.

The core identity is:
  if Lambda is injective and F(x)=F(x') for x!=x', then
  Lambda(F(x)) == Lambda(F(x')).
A unitary cannot map two orthogonal basis states |Lambda(x)>, |Lambda(x')>
to the same basis state. Therefore a same-width canonical lift cannot be a
reversible transition whenever F is non-injective.
"""
from __future__ import annotations
import argparse
import json
import random
from collections import Counter
from dataclasses import dataclass


def bits_int(x: int, k: int) -> list[int]:
    return [(x >> i) & 1 for i in range(k)]


def F(x: int, A: list[list[int]], n: int, ell: int) -> int:
    q = 1 << ell
    k = n * ell
    b = bits_int(x, k)
    out = []
    for r in range(n):
        s = sum(A[r][j] * b[j] for j in range(k))
        out.append((-s) % q)
    y = 0
    for r, v in enumerate(out):
        y |= v << (r * ell)
    return y


def collision_stats(A: list[list[int]], n: int, ell: int) -> dict:
    N = 1 << (n * ell)
    vals = [F(x, A, n, ell) for x in range(N)]
    counts = Counter(vals)
    image = len(counts)
    pairs = sum(m * (m - 1) // 2 for m in counts.values())
    max_pre = max(counts.values())
    pair = None
    first = {}
    for x, y in enumerate(vals):
        if y in first:
            pair = (first[y], x, y)
            break
        first[y] = x
    return {
        "domain": N,
        "image": image,
        "collision_pairs": pairs,
        "max_preimage": max_pre,
        "colliding_pair": pair,
    }


def random_A(n: int, ell: int, rng: random.Random) -> list[list[int]]:
    q = 1 << ell
    return [[rng.randrange(q) for _ in range(n * ell)] for _ in range(n)]


def run(n: int, ell: int, trials: int, seed: int) -> dict:
    rng = random.Random(seed)
    records = []
    injective = 0
    for t in range(trials):
        A = random_A(n, ell, rng)
        st = collision_stats(A, n, ell)
        records.append({"trial": t, **st})
        injective += int(st["image"] == st["domain"])
    expected_collision_pairs = ((1 << (n * ell)) - 1) / 2
    return {
        "n": n,
        "ell": ell,
        "trials": trials,
        "seed": seed,
        "injective_trials": injective,
        "injective_fraction": injective / trials,
        "expected_collision_pairs_from_2_universality": expected_collision_pairs,
        "records": records,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", default="2,2,200;2,3,2000;3,3,1000;4,2,1000")
    ap.add_argument("--seed", type=int, default=20261224)
    ap.add_argument("--out", default="reversible_lift_obstruction_results.json")
    args = ap.parse_args()
    cases = []
    for spec in args.cases.split(";"):
        n, ell, trials = map(int, spec.split(","))
        cases.append(run(n, ell, trials, args.seed + len(cases)))
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(cases, f, indent=2)
    print(json.dumps([
        {
            "n": c["n"], "ell": c["ell"], "trials": c["trials"],
            "injective_trials": c["injective_trials"],
            "injective_fraction": c["injective_fraction"],
            "expected_collision_pairs": c["expected_collision_pairs_from_2_universality"]
        }
        for c in cases
    ], indent=2))


if __name__ == "__main__":
    main()
