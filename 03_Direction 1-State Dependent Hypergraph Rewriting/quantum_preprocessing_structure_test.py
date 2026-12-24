#!/usr/bin/env python3
"""Exact small-instance structure test for the lattice sequential map.

This is an exploratory Boolean-dependency/ANF test, NOT a quantum simulator,
cryptanalysis break, or lower-bound proof.

Map:
    F_A(x) = -A G^{-1}(x) mod q
with q=2^ell, x in Z_q^n, and G^{-1}(x) the coordinate-wise
little-endian binary decomposition. A is sampled uniformly from Z_q^{n x n*ell}.

The default campaign exhaustively enumerates all 2^(n*ell) inputs for
20 random matrices at n=4, ell=2 (k=8 bits), iterating through T=5.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
from pathlib import Path
from typing import Callable, List, Sequence, Tuple

Bits = Tuple[int, ...]
Map = Callable[[Bits], Bits]


def bits_to_x(bits: Bits, n: int, ell: int) -> Tuple[int, ...]:
    return tuple(
        sum(bits[i * ell + j] << j for j in range(ell))
        for i in range(n)
    )


def x_to_bits(values: Sequence[int], ell: int) -> Bits:
    return tuple((value >> j) & 1 for value in values for j in range(ell))


def make_map(a: Sequence[Sequence[int]], q: int, ell: int) -> Map:
    n = len(a)
    k = n * ell
    if q != (1 << ell):
        raise ValueError("q must equal 2**ell")
    if any(len(row) != k for row in a):
        raise ValueError("A must have shape n x (n*ell)")

    def f(bits: Bits) -> Bits:
        if len(bits) != k or any(bit not in (0, 1) for bit in bits):
            raise ValueError("input must be a k-bit tuple")
        x = bits_to_x(bits, n, ell)
        y = tuple(
            (-sum(a[i][j * ell + r] * ((x[j] >> r) & 1)
                  for j in range(n) for r in range(ell))) % q
            for i in range(n)
        )
        return x_to_bits(y, ell)

    return f


def truth_table(f: Map, k: int) -> List[Bits]:
    return [f(tuple((x >> i) & 1 for i in range(k))) for x in range(1 << k)]


def dependency_stats(table: Sequence[Bits], k: int) -> Tuple[List[int], float]:
    """For each output bit, count input bits that can affect it anywhere."""
    output_width = len(table[0])
    counts: List[int] = []
    for out_bit in range(output_width):
        count = 0
        for in_bit in range(k):
            mask = 1 << in_bit
            if any(table[x][out_bit] != table[x ^ mask][out_bit]
                   for x in range(1 << k)):
                count += 1
        counts.append(count)
    density = sum(counts) / (output_width * k)
    return counts, density


def anf_degrees(table: Sequence[Bits], k: int) -> List[int]:
    """Compute exact Boolean ANF degree of every output bit via Mobius transform."""
    output_width = len(table[0])
    size = 1 << k
    degrees: List[int] = []
    for out_bit in range(output_width):
        coefficients = [table[x][out_bit] for x in range(size)]
        for variable in range(k):
            bit = 1 << variable
            for mask in range(size):
                if mask & bit:
                    coefficients[mask] ^= coefficients[mask ^ bit]
        degrees.append(max((mask.bit_count() for mask, c in enumerate(coefficients) if c), default=0))
    return degrees


def compose_after(f: Map, previous: Map) -> Map:
    return lambda bits: f(previous(bits))


def run_campaign(n: int = 4, ell: int = 2, instances: int = 20,
                 max_t: int = 5, seed_base: int = 2600) -> dict:
    q = 1 << ell
    k = n * ell
    if k > 12:
        raise ValueError("Exhaustive truth tables are capped at k<=12 by this script")

    per_instance = []
    per_t = {t: {"density": [], "fully_dependent_outputs": [], "max_anf_degree": []}
             for t in range(1, max_t + 1)}

    for instance in range(instances):
        rng = random.Random(seed_base + instance)
        a = [[rng.randrange(q) for _ in range(k)] for _ in range(n)]
        f = make_map(a, q, ell)
        current = f
        instance_rows = []
        for t in range(1, max_t + 1):
            table = truth_table(current, k)
            counts, density = dependency_stats(table, k)
            degrees = anf_degrees(table, k)
            row = {
                "T": t,
                "dependency_density": density,
                "dependencies_per_output_bit": counts,
                "fully_dependent_output_bits": sum(c == k for c in counts),
                "max_anf_degree": max(degrees),
                "anf_degree_per_output_bit": degrees,
            }
            instance_rows.append(row)
            per_t[t]["density"].append(density)
            per_t[t]["fully_dependent_outputs"].append(row["fully_dependent_output_bits"])
            per_t[t]["max_anf_degree"].append(row["max_anf_degree"])
            current = compose_after(f, current)
        per_instance.append({"instance": instance, "seed": seed_base + instance,
                             "A": a, "measurements": instance_rows})

    summary = []
    for t in range(1, max_t + 1):
        vals = per_t[t]
        summary.append({
            "T": t,
            "mean_dependency_density": sum(vals["density"]) / instances,
            "min_dependency_density": min(vals["density"]),
            "max_dependency_density": max(vals["density"]),
            "mean_fully_dependent_output_bits": sum(vals["fully_dependent_outputs"]) / instances,
            "min_fully_dependent_output_bits": min(vals["fully_dependent_outputs"]),
            "max_fully_dependent_output_bits": max(vals["fully_dependent_outputs"]),
            "mean_max_anf_degree": sum(vals["max_anf_degree"]) / instances,
            "min_max_anf_degree": min(vals["max_anf_degree"]),
            "max_max_anf_degree": max(vals["max_anf_degree"]),
        })

    return {
        "title": "Exact small-instance dependency test for F_A^T",
        "classification": "exploratory exhaustive Boolean-structure diagnostic; not a quantum attack or security proof",
        "parameters": {"n": n, "ell": ell, "q": q, "k_bits": k,
                       "instances": instances, "max_T": max_t,
                       "seed_base": seed_base,
                       "A_shape": [n, k],
                       "A_distribution": "independent uniform entries in Z_q"},
        "definition": "F_A(x) = -A * G^{-1}(x) mod q; G^{-1} is coordinate-wise little-endian binary decomposition",
        "metrics": {
            "dependency": "output bit i depends on input bit j if flipping j changes i for at least one of all 2^k inputs",
            "density": "number of present dependencies divided by k^2",
            "anf_degree": "maximum algebraic-normal-form degree over GF(2), per output bit"
        },
        "summary": summary,
        "instances": per_instance,
        "limitations": [
            "Only k=8 toy instances are used by the default campaign.",
            "Exhaustive dependency and ANF measurements do not prove circuit-depth lower bounds.",
            "Classical Boolean dependencies do not rule out quantum circuit transformations.",
            "The experiment tests whether sparse local-dependency structure appears; it does not synthesize or optimize a quantum circuit."
        ]
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=4)
    parser.add_argument("--ell", type=int, default=2)
    parser.add_argument("--instances", type=int, default=20)
    parser.add_argument("--max-t", type=int, default=5)
    parser.add_argument("--seed-base", type=int, default=2600)
    parser.add_argument("--out", type=Path, default=Path("quantum_preprocessing_structure_results.json"))
    args = parser.parse_args()
    results = run_campaign(args.n, args.ell, args.instances, args.max_t, args.seed_base)
    args.out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(args.out), "parameters": results["parameters"],
                      "summary": results["summary"]}, indent=2))


if __name__ == "__main__":
    main()
