#!/usr/bin/env python3
"""Exact bit-dependency audit for iterates of F_A.

For each small k, builds the full transition table, then tests whether
output bit u of F_A^t depends on input bit v by exhaustive paired inputs.
This is a structural diagnostic only, not a circuit lower bound.
"""
from __future__ import annotations
import argparse, csv, random, statistics
from pathlib import Path


def make_map(n: int, ell: int, A: list[list[int]]) -> list[int]:
    q = 1 << ell
    k = n * ell
    N = 1 << k
    mask = q - 1
    f = [0] * N
    for x in range(N):
        b = [(x >> i) & 1 for i in range(k)]
        y = 0
        for r in range(n):
            acc = 0
            row = A[r]
            for j in range(k):
                if b[j]:
                    acc -= row[j]
            yr = acc & mask
            y |= yr << (r * ell)
        f[x] = y
    return f


def random_map(N: int, rng: random.Random, fixed_zero: bool = True) -> list[int]:
    f = [rng.randrange(N) for _ in range(N)]
    if fixed_zero:
        f[0] = 0
    return f


def dependency_matrix(f: list[int], k: int) -> list[list[bool]]:
    """dep[outbit][inbit] is exact Boolean influence over all inputs."""
    N = len(f)
    dep = [[False] * k for _ in range(k)]
    for i in range(k):
        flip = 1 << i
        # Check each pair exactly once (x has input bit i = 0).
        for x in range(N):
            if x & flip:
                continue
            a, b = f[x], f[x ^ flip]
            diff = a ^ b
            while diff:
                low = diff & -diff
                o = low.bit_length() - 1
                dep[o][i] = True
                diff ^= low
            if all(dep[o][i] for o in range(k)):
                break
    return dep


def compose_iterates(f: list[int], max_t: int) -> list[list[int]]:
    cur = list(range(len(f)))
    outs = []
    for _ in range(max_t):
        cur = [f[v] for v in cur]
        outs.append(cur)
    return outs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--n', type=int, default=2)
    ap.add_argument('--ell', type=int, default=5)
    ap.add_argument('--matrices', type=int, default=8)
    ap.add_argument('--max-t', type=int, default=5)
    ap.add_argument('--seed', type=int, default=20261225)
    ap.add_argument('--out', default='/mnt/data/step4_block_dependency_results.csv')
    args = ap.parse_args()
    n, ell = args.n, args.ell
    k = n * ell
    if k > 20:
        raise SystemExit('Exact full-domain audit capped at k<=20.')
    q, N = 1 << ell, 1 << k
    rng = random.Random(args.seed)
    rows = []
    for case in range(args.matrices):
        A = [[rng.randrange(q) for _ in range(k)] for _ in range(n)]
        f = make_map(n, ell, A)
        its = compose_iterates(f, args.max_t)
        for t, ft in enumerate(its, start=1):
            dep = dependency_matrix(ft, k)
            total = sum(sum(row) for row in dep)
            rows.append({
                'map_type':'candidate', 'case':case, 'n':n, 'ell':ell, 'k':k,
                'T':t, 'dependency_edges':total, 'possible_edges':k*k,
                'density':total/(k*k),
                'isolated_output_bits':sum(not any(r) for r in dep),
                'isolated_input_bits':sum(not any(dep[o][i] for o in range(k)) for i in range(k)),
                'fully_dependent_output_bits':sum(all(r) for r in dep),
            })
        # Matched random-map control, fixed at zero, on same domain.
        grng = random.Random(args.seed + 1000003 * (case + 1))
        g = random_map(N, grng, True)
        gits = compose_iterates(g, args.max_t)
        for t, gt in enumerate(gits, start=1):
            dep = dependency_matrix(gt, k)
            total = sum(sum(row) for row in dep)
            rows.append({
                'map_type':'random_fixed_zero', 'case':case, 'n':n, 'ell':ell, 'k':k,
                'T':t, 'dependency_edges':total, 'possible_edges':k*k,
                'density':total/(k*k),
                'isolated_output_bits':sum(not any(r) for r in dep),
                'isolated_input_bits':sum(not any(dep[o][i] for o in range(k)) for i in range(k)),
                'fully_dependent_output_bits':sum(all(r) for r in dep),
            })
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, 'w', newline='') as h:
        w=csv.DictWriter(h, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    print(f'Wrote {len(rows)} rows to {args.out}')
    for mt in ('candidate','random_fixed_zero'):
        print('\n', mt)
        for t in range(1,args.max_t+1):
            vals=[r['density'] for r in rows if r['map_type']==mt and r['T']==t]
            full=[r['fully_dependent_output_bits'] for r in rows if r['map_type']==mt and r['T']==t]
            print(f'T={t}: density mean={statistics.mean(vals):.4f}, sd={statistics.pstdev(vals):.4f}, '
                  f'fully-dependent-output mean={statistics.mean(full):.2f}/{k}')

if __name__=='__main__': main()
