#!/usr/bin/env python3
"""Exhaustive audit of correlated puncturing identities for d0 and d1.

No external packages required. Matrices are represented by n row masks of k bits.
This is a finite-size correctness/correlation audit, not a cryptanalytic attack.
"""
from __future__ import annotations
import csv, itertools, math
from collections import Counter
from pathlib import Path

OUT = Path(__file__).resolve().parent

def parity(x: int) -> int:
    return x.bit_count() & 1

def rank_rows(rows, ncols):
    pivots = {}
    for x in rows:
        y = x
        while y:
            p = y.bit_length() - 1
            if p in pivots:
                y ^= pivots[p]
            else:
                pivots[p] = y
                break
    return len(pivots)

def mat_vec(rows, x):
    return sum(parity(r & x) << i for i, r in enumerate(rows))

def remove_bit(x, j, k):
    lo = x & ((1 << j) - 1)
    hi = (x >> (j + 1)) << j
    return lo | hi

def wt(x):
    return x.bit_count()

def analyze_matrix(rows, n, k):
    one = (1 << k) - 1
    kernel = [x for x in range(1, 1 << k) if mat_vec(rows, x) == 0]
    coset = [one ^ x for x in kernel]  # all e with A e = A 1
    d0 = min(map(wt, kernel))
    d1 = min(map(wt, coset))
    mu0, mu1 = [], []
    for j in range(k):
        candidates0 = [wt(remove_bit(c, j, k)) for c in kernel if (c >> j) & 1]
        candidates1 = [wt(remove_bit(e, j, k)) for e in coset if not ((e >> j) & 1)]
        mu0.append(min(candidates0) if candidates0 else None)
        mu1.append(min(candidates1) if candidates1 else None)
    # identities: d0 = 1 + min_j mu0_j; d1 = min_j mu1_j
    calc0 = 1 + min(x for x in mu0 if x is not None)
    calc1 = min(x for x in mu1 if x is not None)
    assert calc0 == d0, (rows, d0, mu0)
    assert calc1 == d1, (rows, d1, mu1)
    hit0 = sum(x == d0 - 1 for x in mu0)
    hit1 = sum(x == d1 for x in mu1)
    # Every minimum codeword yields at least d0 hit coordinates;
    # every minimum coset representative yields at least k-d1 hit coordinates.
    assert hit0 >= d0, (d0, hit0)
    assert hit1 >= k - d1, (d1, hit1)
    return d0, d1, mu0, mu1, hit0, hit1, len(kernel)

def enumerate_case(n, k):
    total = 0
    rows_out = []
    dist_d0, dist_d1 = Counter(), Counter()
    hit0_dist, hit1_dist = Counter(), Counter()
    coord_hit0 = [0] * k
    coord_hit1 = [0] * k
    pair_hit0 = Counter()
    pair_hit1 = Counter()
    all_mats = itertools.product(range(1 << k), repeat=n)
    for rows in all_mats:
        if rank_rows(rows, k) != n:
            continue
        total += 1
        d0,d1,mu0,mu1,h0,h1,kdim=analyze_matrix(rows,n,k)
        dist_d0[d0] += 1; dist_d1[d1] += 1
        hit0_dist[h0] += 1; hit1_dist[h1] += 1
        hitvec0 = [int(x == d0-1) for x in mu0]
        hitvec1 = [int(x == d1) for x in mu1]
        for j in range(k):
            coord_hit0[j] += hitvec0[j]
            coord_hit1[j] += hitvec1[j]
        for j in range(k):
            for l in range(j+1,k):
                pair_hit0[(j,l)] += hitvec0[j]*hitvec0[l]
                pair_hit1[(j,l)] += hitvec1[j]*hitvec1[l]
        rows_out.append({
            'n':n,'k':k,'rows_hex':';'.join(f'{r:0{(k+3)//4}x}' for r in rows),
            'd0':d0,'d1':d1,'kernel_size':1<<kdim,
            'd0_hit_coordinates':h0,'d1_hit_coordinates':h1,
            'd0_hit_mask':''.join(map(str,hitvec0)),
            'd1_hit_mask':''.join(map(str,hitvec1)),
            'mu0_by_coordinate':';'.join('inf' if x is None else str(x) for x in mu0),
            'mu1_by_coordinate':';'.join('inf' if x is None else str(x) for x in mu1),
        })
    path=OUT/f'puncturing_instances_n{n}_k{k}.csv'
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows_out[0])); w.writeheader(); w.writerows(rows_out)
    summary={
        'n':n,'k':k,'full_rank_matrices':total,
        'd0_distribution':dict(sorted(dist_d0.items())),
        'd1_distribution':dict(sorted(dist_d1.items())),
        'd0_hit_count_distribution':dict(sorted(hit0_dist.items())),
        'd1_hit_count_distribution':dict(sorted(hit1_dist.items())),
        'd0_coordinate_hit_rate': [x/total for x in coord_hit0],
        'd1_coordinate_hit_rate': [x/total for x in coord_hit1],
        'd0_pair_hit_rate': {f'{j}-{l}':v/total for (j,l),v in pair_hit0.items()},
        'd1_pair_hit_rate': {f'{j}-{l}':v/total for (j,l),v in pair_hit1.items()},
    }
    return total, summary

def audit_random_syndrome_bijection(n,k):
    # For fixed j, map (H, a_j) -> (H, s=A*1=H*1+a_j).
    # For each fixed H, a_j -> s is a bijection on F_2^n.
    counts = Counter()
    m=k-1
    for Hrows in itertools.product(range(1<<m), repeat=n):
        hsum = mat_vec(Hrows, (1<<m)-1)
        for a in range(1<<n):
            s = hsum ^ a
            counts[(Hrows,s)] += 1
    expected = 1
    assert len(counts)==(1<<(n*m))* (1<<n)
    assert set(counts.values())=={expected}
    return len(counts), max(counts.values())

def main():
    reports=[]
    for n,k in [(1,3),(2,4),(3,6)]:
        total, s=enumerate_case(n,k); reports.append((total,s))
    # Unconditioned exact pair-distribution check for the d1 punctured target.
    pair_count, multiplicity = audit_random_syndrome_bijection(2,4)
    with (OUT/'joint_puncturing_summary.csv').open('w',newline='') as f:
        w=csv.writer(f); w.writerow(['case','n','k','full_rank_matrices','distribution_or_metric','value'])
        for total,s in reports:
            for label in ['d0_distribution','d1_distribution','d0_hit_count_distribution','d1_hit_count_distribution']:
                for val,count in s[label].items():
                    w.writerow([f"n{s['n']}_k{s['k']}",s['n'],s['k'],total,label,f'{val}:{count}'])
            w.writerow([f"n{s['n']}_k{s['k']}",s['n'],s['k'],total,'d0_coordinate_hit_rate',s['d0_coordinate_hit_rate']])
            w.writerow([f"n{s['n']}_k{s['k']}",s['n'],s['k'],total,'d1_coordinate_hit_rate',s['d1_coordinate_hit_rate']])
        w.writerow(['unconditioned_d1_pair_bijection',2,4,pair_count,'max_pair_multiplicity',multiplicity])
    import json
    (OUT/'joint_puncturing_full_summary.json').write_text(json.dumps({
        'enumerations':[s for _,s in reports],
        'unconditioned_d1_pair_bijection':{'number_of_pairs':pair_count,'max_multiplicity':multiplicity}
    },indent=2)+'\n')
    print('PASS: all d0/d1 puncturing identities and hit-count lower bounds')
    print('PASS: unconditioned (H_j, A1) pair is exactly uniform by bijection')
    for total,s in reports:
        print(f"n={s['n']} k={s['k']}: {total} full-rank matrices; d0 hits {s['d0_hit_count_distribution']}; d1 hits {s['d1_hit_count_distribution']}")
    print(f'Uniform pair support size for n=2,k=4: {pair_count}; max multiplicity={multiplicity}')

if __name__=='__main__': main()
