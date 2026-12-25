#!/usr/bin/env python3
"""Exhaustive validation of exact product-group -> integer Subset Sum encoding."""
from itertools import product
from math import ceil, log2
import csv
import random

OUT = 'step4_group_subset_sum_reduction_validation.csv'

def pack_instance(A, t, q):
    k = len(A)
    n = len(t)
    h = ceil(log2(k + 1))
    beta = k * (q - 1) + q * ((1 << h) - 1) + 1
    weights = [sum(A[j][r] * (beta ** r) for r in range(n)) for j in range(k)]
    for r in range(n):
        for u in range(h):
            weights.append(q * (1 << u) * (beta ** r))
    target = sum((t[r] + k*q) * (beta ** r) for r in range(n))
    return weights, target, beta, h

def test_case(n, ell, seed, mode):
    rng = random.Random(seed)
    q = 1 << ell
    k = n * ell
    A = [[rng.randrange(q) for _ in range(n)] for _ in range(k)]
    planted = [rng.randrange(2) for _ in range(k)]
    if mode == 'planted':
        t = [sum(planted[j] * A[j][r] for j in range(k)) % q for r in range(n)]
    else:
        t = [rng.randrange(q) for _ in range(n)]
    group_solutions = set()
    for bits in product((0,1), repeat=k):
        sums = [sum(bits[j] * A[j][r] for j in range(k)) % q for r in range(n)]
        if sums == t:
            group_solutions.add(sum(bits[j] << j for j in range(k)))
    weights, target, beta, h = pack_instance(A, t, q)
    m = len(weights)
    scalar_solutions = set()
    for bits in product((0,1), repeat=m):
        total = sum(weights[j] for j in range(m) if bits[j])
        if total == target:
            original = sum(bits[j] << j for j in range(k))
            scalar_solutions.add(original)
    return group_solutions, scalar_solutions, (n,ell,k,m,beta,h,t)

def main():
    rows=[]
    for ell in (2,3,4):
        n=2
        for seed in range(12):
            for mode in ('planted','random'):
                gs, ss, meta = test_case(n, ell, 7000 + seed + 100*ell + (1000 if mode=='random' else 0), mode)
                if gs != ss:
                    raise SystemExit(f'MISMATCH: {meta}; group={len(gs)} integer={len(ss)}')
                rows.append({
                    'n':meta[0], 'ell':meta[1], 'k':meta[2], 'integer_items_m':meta[3],
                    'beta':meta[4], 'slack_bits_per_coordinate_h':meta[5],
                    'target_type':mode, 'number_of_solutions':len(gs),
                    'solution_sets_identical':1
                })
    with open(OUT,'w',newline='') as f:
        w=csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    print(f'PASS: {len(rows)} exhaustive instances; group solution sets equal integer subset-sum solution sets.')
    for ell in (2,3,4):
        sub=[r for r in rows if r['ell']==ell]
        print(f"ell={ell}: {len(sub)} instances, m={sub[0]['integer_items_m']}, all exact.")
    print(f'Wrote {OUT}')

if __name__ == '__main__': main()
