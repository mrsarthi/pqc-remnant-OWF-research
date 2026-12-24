#!/usr/bin/env python3
"""Exact cross-block interaction test for F_A^T.

For each output coordinate, test mixed finite differences over pairs of
input bits. If any pair (i,j) has a nonzero mixed difference somewhere,
then the map cannot be expressed as a sum of independent functions over
any partition that places i and j in different blocks:

  g(x+e_i+e_j)-g(x+e_i)-g(x+e_j)+g(x) != 0 (mod q).

The test is exhaustive over the remaining k-2 input bits for each pair.
This is a diagnostic against additive Four-Russians/block-sum compression,
not a general lower bound against quantum preprocessing.
"""
from __future__ import annotations
import argparse, json, random
from pathlib import Path
from typing import List, Tuple


def int_to_coords(v: int, n: int, ell: int) -> Tuple[int, ...]:
    mask = (1 << ell) - 1
    return tuple((v >> (j * ell)) & mask for j in range(n))


def make_f_table(A: List[List[int]], n: int, ell: int) -> List[int]:
    q = 1 << ell
    k = n * ell
    out = []
    for idx in range(1 << k):
        y_bits = 0
        for i in range(n):
            total = 0
            for j in range(n):
                for r in range(ell):
                    total += A[i][j * ell + r] * ((idx >> (j * ell + r)) & 1)
            yi = (-total) % q
            for r in range(ell):
                y_bits |= ((yi >> r) & 1) << (i * ell + r)
        out.append(y_bits)
    return out


def compose(base: List[int], current: List[int]) -> List[int]:
    return [base[v] for v in current]


def mixed_interaction_edges(table: List[int], n: int, ell: int) -> List[Tuple[int, int]]:
    k = n * ell
    q = 1 << ell
    coords = [int_to_coords(v, n, ell) for v in table]
    edges = []
    for i in range(k):
        for j in range(i + 1, k):
            mi, mj = 1 << i, 1 << j
            found = False
            for x in range(1 << k):
                if (x & mi) or (x & mj):
                    continue
                y00 = coords[x]
                y10 = coords[x | mi]
                y01 = coords[x | mj]
                y11 = coords[x | mi | mj]
                if any((y11[r] - y10[r] - y01[r] + y00[r]) % q
                       for r in range(n)):
                    found = True
                    break
            if found:
                edges.append((i, j))
    return edges


def run_setting(n: int, ell: int, instances: int, max_t: int, seed_base: int) -> dict:
    q, k = 1 << ell, n * ell
    per_t = {t: [] for t in range(1, max_t + 1)}
    rows = []
    for inst in range(instances):
        seed = seed_base + inst
        rng = random.Random(seed)
        A = [[rng.randrange(q) for _ in range(k)] for _ in range(n)]
        base = make_f_table(A, n, ell)
        current = list(range(1 << k))
        per_instance = []
        for t in range(1, max_t + 1):
            current = compose(base, current)
            edges = mixed_interaction_edges(current, n, ell)
            possible = k * (k - 1) // 2
            density = len(edges) / possible if possible else 0.0
            row = {"T": t, "mixed_interaction_edges": len(edges),
                   "possible_pairs": possible, "interaction_density": density,
                   "complete_interaction_graph": len(edges) == possible,
                   "edges": [list(e) for e in edges]}
            per_instance.append(row)
            per_t[t].append(row)
        rows.append({"instance": inst, "seed": seed, "A": A, "measurements": per_instance})
    summary = []
    possible = k * (k - 1) // 2
    for t in range(1, max_t + 1):
        ds = [r["interaction_density"] for r in per_t[t]]
        summary.append({"T": t, "mean_interaction_density": sum(ds)/len(ds),
                        "min_interaction_density": min(ds),
                        "max_interaction_density": max(ds),
                        "instances_with_complete_interaction_graph": sum(r["complete_interaction_graph"] for r in per_t[t]),
                        "instances": instances, "possible_pairs": possible})
    return {"parameters": {"n": n, "ell": ell, "q": q, "k_bits": k,
                            "instances": instances, "max_T": max_t,
                            "seed_base": seed_base},
            "definition": "F_A(x)=-A*G^-1(x) mod q; mixed derivative over GF(2) input flips and Z_q output coordinates",
            "classification": "exhaustive exact cross-interaction diagnostic; not a quantum circuit lower bound",
            "summary": summary, "instances": rows,
            "interpretation_limits": [
                "Complete pairwise interaction rules out a decomposition into independent additive blocks for this variable partition.",
                "It does not rule out general lookup circuits, non-additive block precomputation, quantum advice, or arithmetic circuits.",
                "The tested dimensions are tiny and do not establish asymptotic scaling."
            ]}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--n', type=int, default=4)
    p.add_argument('--ell', type=int, default=2)
    p.add_argument('--instances', type=int, default=20)
    p.add_argument('--max-t', type=int, default=5)
    p.add_argument('--seed-base', type=int, default=281224)
    p.add_argument('--out', type=Path, default=Path('block_interaction_results.json'))
    a=p.parse_args()
    out=run_setting(a.n,a.ell,a.instances,a.max_t,a.seed_base)
    a.out.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({"output":str(a.out),"parameters":out["parameters"],"summary":out["summary"]},indent=2))
if __name__=='__main__': main()
