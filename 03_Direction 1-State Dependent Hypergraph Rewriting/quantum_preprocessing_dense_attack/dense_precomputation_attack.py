#!/usr/bin/env python3
"""Exact toy audit of compact representations for iterates of the lattice map.

This is a classical structural diagnostic, not a quantum simulator or a
quantum-depth lower bound. It tests whether the truth tables of F_A^T admit
small representations in (i) algebraic normal form (ANF), and (ii) reduced
ordered binary decision diagrams (ROBDDs) under several variable orders.

F_A(x) = -A G^{-1}(x) mod q, q=2^ell, k=n*ell.
"""
from __future__ import annotations
import argparse, json, random, math
from pathlib import Path
from typing import List, Tuple, Dict


def bits_of_int(v: int, k: int) -> Tuple[int, ...]:
    return tuple((v >> i) & 1 for i in range(k))


def make_f_table(A: List[List[int]], n: int, ell: int) -> List[int]:
    q = 1 << ell
    k = n * ell
    out = []
    for idx in range(1 << k):
        # input integer bits are little-endian: bits[j*ell+r] is bit r of x_j
        y_bits = 0
        for i in range(n):
            total = 0
            for j in range(n):
                for r in range(ell):
                    bit = (idx >> (j * ell + r)) & 1
                    total += A[i][j * ell + r] * bit
            yi = (-total) % q
            for r in range(ell):
                y_bits |= ((yi >> r) & 1) << (i * ell + r)
        out.append(y_bits)
    return out


def compose_table(base: List[int], prev: List[int]) -> List[int]:
    return [base[v] for v in prev]


def anf_support_counts(table: List[int], k: int) -> Tuple[List[int], List[int]]:
    size = 1 << k
    counts, degrees = [], []
    for bit in range(k):
        coeff = [(v >> bit) & 1 for v in table]
        # Möbius transform over GF(2)
        for j in range(k):
            step = 1 << j
            for mask in range(size):
                if mask & step:
                    coeff[mask] ^= coeff[mask ^ step]
        support = [m for m, c in enumerate(coeff) if c]
        counts.append(len(support))
        degrees.append(max((m.bit_count() for m in support), default=0))
    return counts, degrees


def robdd_nodes_for_truth_table(values: List[int], bit: int, k: int,
                                 order: Tuple[int, ...]) -> int:
    """Count nonterminal ROBDD nodes for one Boolean output bit.

    order[0] is the first (most significant) decision variable.
    Isomorphic nodes are merged by (level, low_id, high_id).
    Terminal IDs are 0 and 1.
    """
    arr = [((values[encode_input(i, order, k)] >> bit) & 1)
           for i in range(1 << k)]
    unique: Dict[Tuple[int, int, int], int] = {}
    memo: Dict[Tuple[int, Tuple[int, ...]], int] = {}
    next_id = 2

    def rec(level: int, sub: Tuple[int, ...]) -> int:
        nonlocal next_id
        if all(v == sub[0] for v in sub):
            return sub[0]
        key_m = (level, sub)
        if key_m in memo:
            return memo[key_m]
        half = len(sub) // 2
        lo = rec(level + 1, sub[:half])
        hi = rec(level + 1, sub[half:])
        if lo == hi:
            result = lo
        else:
            key = (level, lo, hi)
            if key not in unique:
                unique[key] = next_id
                next_id += 1
            result = unique[key]
        memo[key_m] = result
        return result

    rec(0, tuple(arr))
    return len(unique)


def encode_input(index: int, order: Tuple[int, ...], k: int) -> int:
    """Map lexicographic decision-order index to little-endian input integer."""
    x = 0
    for pos, var in enumerate(order):
        b = (index >> (k - 1 - pos)) & 1
        x |= b << var
    return x


def make_orders(k: int, rng: random.Random, random_orders: int) -> List[Tuple[int, ...]]:
    orders = [tuple(range(k)), tuple(reversed(range(k)))]
    # Group by q-ary coordinate, low-to-high bit position, and interleave
    # equal bit positions across coordinates.
    n, ell = None, None
    # Random permutations help avoid relying on only natural/reverse order.
    for _ in range(random_orders):
        p = list(range(k))
        rng.shuffle(p)
        orders.append(tuple(p))
    # Remove duplicates, preserve order.
    out = []
    for p in orders:
        if p not in out:
            out.append(p)
    return out


def summarize(vals: List[int]) -> dict:
    s = sorted(vals)
    return {
        "mean": sum(vals) / len(vals),
        "median": s[len(s)//2] if len(s) % 2 else (s[len(s)//2-1] + s[len(s)//2]) / 2,
        "min": s[0], "max": s[-1]
    }


def run_one_setting(n: int, ell: int, instances: int, max_t: int,
                    seed_base: int, random_orders: int) -> dict:
    q = 1 << ell
    k = n * ell
    if k > 12:
        raise ValueError("Exhaustive truth-table campaign capped at k<=12")
    per_t = {t: {"anf_counts_per_output": [], "anf_degrees_per_output": [],
                 "bdd_nodes_per_output_order_min": [], "bdd_nodes_per_output_order_median": [],
                 "bdd_total_nodes_best_order": [], "bdd_total_nodes_natural_order": []}
             for t in range(1, max_t + 1)}
    instance_records = []
    for inst in range(instances):
        seed = seed_base + inst
        rng = random.Random(seed)
        A = [[rng.randrange(q) for _ in range(k)] for _ in range(n)]
        base = make_f_table(A, n, ell)
        current = list(range(1 << k))
        orders = make_orders(k, rng, random_orders)
        measurements = []
        for t in range(1, max_t + 1):
            current = compose_table(base, current)
            anf_counts, anf_degrees = anf_support_counts(current, k)
            bdd_by_order = []
            for order in orders:
                nodes = [robdd_nodes_for_truth_table(current, b, k, order) for b in range(k)]
                bdd_by_order.append({"total": sum(nodes), "per_output": nodes, "order": list(order)})
            best = min(bdd_by_order, key=lambda v: v["total"])
            natural = next(v for v in bdd_by_order if v["order"] == list(range(k)))
            rec = {
                "T": t,
                "anf_monomials_per_output": anf_counts,
                "total_anf_monomials": sum(anf_counts),
                "anf_support_fraction_of_dense_truth_table": sum(anf_counts)/(k*(1 << k)),
                "max_anf_degree_per_output": anf_degrees,
                "max_anf_degree": max(anf_degrees),
                "robdd_total_nodes_natural_order": natural["total"],
                "robdd_total_nodes_best_tested_order": best["total"],
                "robdd_best_tested_order": best["order"],
                "robdd_nodes_best_per_output": best["per_output"],
                "tested_variable_orders": len(orders),
            }
            measurements.append(rec)
            per_t[t]["anf_counts_per_output"].append(sum(anf_counts))
            per_t[t]["anf_degrees_per_output"].append(max(anf_degrees))
            per_t[t]["bdd_nodes_per_output_order_min"].append(best["total"])
            per_t[t]["bdd_nodes_per_output_order_median"].append(sorted(v["total"] for v in bdd_by_order)[len(bdd_by_order)//2])
            per_t[t]["bdd_total_nodes_best_order"].append(best["total"])
            per_t[t]["bdd_total_nodes_natural_order"].append(natural["total"])
        instance_records.append({"instance": inst, "seed": seed, "A": A, "measurements": measurements})

    summary = []
    for t in range(1, max_t + 1):
        v = per_t[t]
        summary.append({
            "T": t,
            "total_anf_monomials": summarize(v["anf_counts_per_output"]),
            "max_anf_degree": summarize(v["anf_degrees_per_output"]),
            "robdd_total_nodes_natural_order": summarize(v["bdd_total_nodes_natural_order"]),
            "robdd_total_nodes_best_tested_order": summarize(v["bdd_total_nodes_best_order"]),
            "dense_truth_table_output_bits": k * (1 << k),
            "anf_support_fraction_mean": (sum(v["anf_counts_per_output"]) / instances) / (k * (1 << k)),
        })
    return {
        "parameters": {"n": n, "ell": ell, "q": q, "state_bits_k": k,
                       "instances": instances, "max_T": max_t,
                       "seed_base": seed_base, "variable_orders_per_instance": 2 + random_orders,
                       "A_distribution": "independent uniform entries in Z_q"},
        "definition": "F_A(x)=-A*G^{-1}(x) mod q with coordinate-wise little-endian binary decomposition",
        "classification": "exact exhaustive toy representation-size diagnostics; not a quantum circuit optimizer, attack, or lower bound",
        "summary": summary,
        "instances": instance_records,
        "interpretation_limits": [
            "ANF support counts the direct XOR-of-monomials representation; it is not the minimum Boolean circuit size.",
            "ROBDD node counts depend on variable order; only a small subset of orders is tested, not the globally optimal order.",
            "A compact classical representation does not automatically produce a low-depth quantum circuit.",
            "Large ANF/ROBDD representations do not rule out other arithmetic, quantum, or nonuniform circuit representations.",
            "The experiment does not model QRAM, coherent table lookup, arbitrary ancilla, or hardware connectivity."
        ]
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--n', type=int, default=4)
    p.add_argument('--ell', type=int, default=2)
    p.add_argument('--instances', type=int, default=20)
    p.add_argument('--max-t', type=int, default=5)
    p.add_argument('--seed-base', type=int, default=271224)
    p.add_argument('--random-orders', type=int, default=6)
    p.add_argument('--out', type=Path, default=Path('dense_precomputation_results.json'))
    a = p.parse_args()
    result = run_one_setting(a.n, a.ell, a.instances, a.max_t, a.seed_base, a.random_orders)
    a.out.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({"output": str(a.out), "parameters": result["parameters"], "summary": result["summary"]}, indent=2))

if __name__ == '__main__':
    main()
