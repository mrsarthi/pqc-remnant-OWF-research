#!/usr/bin/env python3
"""Full 2^16 specialization audits for three independent n=20 MQ seeds.

The first seed is included in strong_semireg_exhaustive_small.csv; this script
repeats the same finite diagnostic for two independent seeds. This remains
finite evidence only and does not establish asymptotic strong semi-regularity.
"""
import csv, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from multi_target_mq_audit import (
    random_full_rank_matrix, kernel_basis, direct_output, vec_to_bits,
    target_polynomials, evaluate_poly, particular_solution,
)
from strong_semireg_exhaustive_small import N, K, analyze_family

OUT = Path(__file__).resolve().parent
SEEDS = [20261226]


def make_candidate_control(seed):
    rng = random.Random(seed)
    A0, rr, piv, transform = random_full_rank_matrix(rng, N, K)
    A1 = [rng.getrandbits(K) for _ in range(N)]
    V = kernel_basis(rr, piv, K)
    bstar = rng.getrandbits(K)
    target = direct_output(A0, A1, bstar, N, K)
    y0, y1 = vec_to_bits(target)
    _, candidate = target_polynomials(A0, A1, rr, piv, transform, V, y0, y1, N, K)
    b0 = particular_solution(rr, piv, transform, y0)
    diff = bstar ^ b0
    free_cols = [j for j in range(K) if j not in set(piv)]
    zstar = sum(1 << a for a, col in enumerate(free_cols) if (diff >> col) & 1)
    assert all(evaluate_poly(candidate[i], zstar) == 0 for i in range(N))

    control = []
    z_control = rng.getrandbits(N)
    for _ in range(N):
        p = {}
        for a in range(N):
            if rng.getrandbits(1):
                p[1 << a] = 1
        for a in range(N):
            for b in range(a + 1, N):
                if rng.getrandbits(1):
                    p[(1 << a) | (1 << b)] = 1
        value = 0
        for monomial, coeff in p.items():
            if (z_control & monomial) == monomial:
                value ^= coeff
        if value:
            p[0] = 1
        control.append(p)
    return candidate, control


def main():
    results=[]
    for seed in SEEDS:
        candidate, control = make_candidate_control(seed)
        a=analyze_family(f'structured_candidate_seed_{seed}', candidate)
        b=analyze_family(f'random_planted_control_seed_{seed}', control)
        a['rng_seed']=seed; b['rng_seed']=seed
        results.extend([a,b])
        print(a, flush=True)
        print(b, flush=True)
    out=OUT/'strong_semireg_exhaustive_replicates.csv'
    with out.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(results[0].keys())); w.writeheader(); w.writerows(results)

if __name__=='__main__':main()
