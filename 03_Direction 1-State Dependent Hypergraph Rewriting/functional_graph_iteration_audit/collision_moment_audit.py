#!/usr/bin/env python3
"""Measure second/third preimage-collision moments of F_A vs random maps.

For a map f on N states, C_r = sum_y binom(indegree(y), r) counts unordered
r-tuples of distinct inputs with the same output.

The report derives exact expectations for C2 and C3 under uniform A.
Requires numpy and numba.
"""
from __future__ import annotations
import argparse, json, math, time
from pathlib import Path
import numpy as np
from numba import njit

@njit(cache=True)
def build_lattice_map(n, ell, A):
    k = n * ell
    N = 1 << k
    q = 1 << ell
    f = np.empty(N, dtype=np.int32)
    for x in range(N):
        ycode = 0
        for r in range(n):
            acc = 0
            for i in range(n):
                base = i * ell
                for bit in range(ell):
                    if (x >> (base + bit)) & 1:
                        acc -= A[r, base + bit]
            acc &= q - 1
            ycode |= acc << (r * ell)
        f[x] = ycode
    return f


def collision_moments(f):
    N = len(f)
    indeg = np.bincount(f, minlength=N).astype(np.int64, copy=False)
    c2 = int(np.sum(indeg * (indeg - 1) // 2, dtype=np.int64))
    c3 = int(np.sum(indeg * (indeg - 1) * (indeg - 2) // 6, dtype=np.int64))
    c4 = int(np.sum(indeg * (indeg - 1) * (indeg - 2) * (indeg - 3) // 24, dtype=np.int64))
    hist = np.bincount(np.minimum(indeg, 10), minlength=11)
    return c2, c3, c4, [int(x) for x in hist]


def exact_expectations(k, n):
    N = 1 << k
    G_good = (4**k - 3 * 3**k + 3 * 2**k - 1) // 6
    ec2 = (N - 1) / 2
    random_c3 = math.comb(N, 3) / (N * N)
    # For every triple of distinct input bit-vectors, the probability that
    # all three outputs coincide is exactly 1/N^2. Independent triples have
    # this immediately. For a dependent triple w=u xor v, write p=u&v and
    # F(w)=F(u)+F(v)-2F(p); solving the diagonal condition also gives q^-2
    # per output row, including the cases p in span{u,v}.
    return {
        "N": N,
        "good_dependent_triples": G_good,
        "expected_C2": ec2,
        "random_mapping_expected_C3": random_c3,
        "lattice_expected_C3": random_c3,
        "C3_enhancement_vs_random": 1.0,
        "expected_C4_random_mapping": math.comb(N, 4) / (N ** 3),
        "expected_C3_note": "Exactly matches a uniform random mapping, despite non-3-wise-independent output tuples.",
    }


def enumerate_small_exhaustive_pair_triple():
    # n=2, ell=2, k=4: all 4^(2*4)=65,536 matrices.
    n, ell, k, q = 2, 2, 4, 4
    M = q ** (n * k)
    codes = np.arange(M, dtype=np.int64)
    digits = np.empty((M, n*k), dtype=np.int8)
    z = codes.copy()
    for j in range(n*k):
        digits[:, j] = z % q
        z //= q
    mats = digits.reshape(M, n, k).astype(np.int64)

    pair_cases = {
        "disjoint": (np.array([1,0,0,0],dtype=np.int64), np.array([0,1,0,0],dtype=np.int64)),
        "nested": (np.array([1,1,0,0],dtype=np.int64), np.array([1,0,0,0],dtype=np.int64)),
        "overlap_incomparable": (np.array([1,1,0,0],dtype=np.int64), np.array([1,0,1,0],dtype=np.int64)),
    }
    pair_results = {}
    for name, (u,v) in pair_cases.items():
        yu = (-np.einsum('mij,j->mi', mats, u)) % q
        yv = (-np.einsum('mij,j->mi', mats, v)) % q
        code_u = yu[:,0] + q*yu[:,1]
        code_v = yv[:,0] + q*yv[:,1]
        bins = np.bincount(code_u * (q*q) + code_v, minlength=(q*q)**2)
        pair_results[name] = {
            "min_joint_output_count": int(bins.min()),
            "max_joint_output_count": int(bins.max()),
            "unique_joint_outputs": int(np.count_nonzero(bins)),
            "expected_count_per_joint_output": int(M // ((q*q)**2)),
            "uniform_joint_distribution": bool(np.all(bins == M // ((q*q)**2))),
        }

    u = np.array([1,1,0,0], dtype=np.int64)
    v = np.array([1,0,1,0], dtype=np.int64)
    w = u ^ v
    yu = (-np.einsum('mij,j->mi', mats, u)) % q
    yv = (-np.einsum('mij,j->mi', mats, v)) % q
    yw = (-np.einsum('mij,j->mi', mats, w)) % q
    parity_ok = np.all(((yu + yv - yw) % 2) == 0)
    triple_codes = ((yu[:,0] + q*yu[:,1]) * (q*q*q*q)
                    + (yv[:,0] + q*yv[:,1]) * (q*q)
                    + (yw[:,0] + q*yw[:,1]))
    triple_hist = np.bincount(triple_codes)
    positive_triple_hist = triple_hist[triple_hist > 0]
    triple_equal_count = int(np.count_nonzero(np.all((yu == yv) & (yv == yw), axis=1)))
    return {
        "n": n, "ell": ell, "k": k, "A_matrices_exhausted": M,
        "pairwise_independence_cases": pair_results,
        "xor_triple_parity_relation_holds_for_every_A": bool(parity_ok),
        "xor_triple_distinct_output_tuples": int(np.count_nonzero(triple_hist)),
        "xor_triple_total_possible_tuples_if_independent": int((q*q)**3),
        "xor_triple_max_frequency": int(positive_triple_hist.max()),
        "xor_triple_min_positive_frequency": int(positive_triple_hist.min()),
        "xor_triple_all_three_outputs_equal_count": triple_equal_count,
        "xor_triple_all_equal_expected_count": int(M // ((q*q)**2)),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--outdir', default='collision_moment_results')
    ap.add_argument('--matrix-reps', type=int, default=12)
    ap.add_argument('--random-reps', type=int, default=40)
    ap.add_argument('--seed', type=int, default=20261226)
    args = ap.parse_args()
    out = Path(args.outdir); out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(args.seed)

    # At k=20, vary n while holding the state-space size fixed.
    cases = [(2,10),(4,5),(5,4),(10,2)]
    rows=[]
    for n,ell in cases:
        k=n*ell; N=1<<k; q=1<<ell
        exp=exact_expectations(k,n)
        print(f'\ncase n={n}, ell={ell}, k={k}, N={N:,}; predicted C3 ratio={exp["C3_enhancement_vs_random"]:.6f}', flush=True)
        for j in range(args.random_reps):
            f=rng.integers(0,N,size=N,dtype=np.int32)
            c2,c3,c4,h=collision_moments(f)
            rows.append({"kind":"random_mapping","n":n,"ell":ell,"k":k,"rep":j,"C2":c2,"C3":c3,"C4":c4,"indegree_hist_0_to_10plus":h})
        for j in range(args.matrix_reps):
            A=rng.integers(0,q,size=(n,k),dtype=np.int64)
            f=build_lattice_map(n,ell,A)
            c2,c3,c4,h=collision_moments(f)
            rows.append({"kind":"lattice_map","n":n,"ell":ell,"k":k,"rep":j,"C2":c2,"C3":c3,"C4":c4,"indegree_hist_0_to_10plus":h})
            del f,A
        group_stats={}
        for kind in ['random_mapping','lattice_map']:
            g=[r for r in rows if r['n']==n and r['ell']==ell and r['kind']==kind]
            group_stats[kind]={
                "instances":len(g),
                "C2_mean":float(np.mean([r['C2'] for r in g])),
                "C2_sd":float(np.std([r['C2'] for r in g],ddof=1)) if len(g)>1 else 0,
                "C3_mean":float(np.mean([r['C3'] for r in g])),
                "C3_sd":float(np.std([r['C3'] for r in g],ddof=1)) if len(g)>1 else 0,
                "C3_over_random_theory":float(np.mean([r['C3'] for r in g])/exp['random_mapping_expected_C3']),
                "C4_mean":float(np.mean([r['C4'] for r in g])),
                "C4_sd":float(np.std([r['C4'] for r in g],ddof=1)) if len(g)>1 else 0,
                "C4_over_random_theory":float(np.mean([r['C4'] for r in g])/exp['expected_C4_random_mapping']),
            }
        print(json.dumps({"n":n,"ell":ell,"expectation":exp,"observed":group_stats},indent=2),flush=True)

    exhaustive=enumerate_small_exhaustive_pair_triple()
    result={"metadata":{"seed":args.seed,"matrix_reps":args.matrix_reps,"random_reps":args.random_reps},
            "exhaustive_small_check":exhaustive,"exact_expectations_by_case":{f'{n},{ell}':exact_expectations(n*ell,n) for n,ell in cases},
            "instances":rows}
    with open(out/'collision_moment_results.json','w') as f: json.dump(result,f,indent=2)
    with open(out/'collision_moment_report.md','w') as f:
        f.write('# Higher-order collision-moment audit\n\n')
        f.write(json.dumps(exhaustive,indent=2)+'\n\n')
        f.write('See the accompanying research report for the derivations, interpretations, and limitations.\n')
    print('Saved',out/'collision_moment_results.json')

if __name__=='__main__':
    main()
