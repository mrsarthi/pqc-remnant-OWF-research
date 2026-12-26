#!/usr/bin/env python3
"""Union-bound probability that a random full-rank n x 2n binary matrix
has a disconnected column matroid, using exact finite rank/subspace counts.

For a fixed coordinate subset S, decomposition occurs exactly when the two
column spans of A_S and A_{S^c} are complementary. The formula below sums
rank distributions and the probability that the two uniformly random
subspaces are complementary, then unions over all nontrivial S.
"""
import csv, math
from pathlib import Path
OUT=Path(__file__).resolve().parent


def rank_probability(n,m,r):
    if r<0 or r>min(n,m): return 0.0
    ln=-(n*m-r*(n+m-r))*math.log(2.0)
    for i in range(r):
        ln += math.log1p(-2.0**(i-n)) + math.log1p(-2.0**(i-m)) - math.log1p(-2.0**(i-r))
    return math.exp(ln)


def complement_probability(n,r):
    # Number of complements to a fixed r-subspace divided by the Gaussian binomial.
    ln=0.0
    for i in range(r):
        ln += math.log1p(-2.0**(i-r)) - math.log1p(-2.0**(i-n))
    return math.exp(ln)


def fixed_partition_probability(n,s):
    lo=max(0,s-n); hi=min(n,s)
    return sum(
        rank_probability(n,s,r)
        * rank_probability(n,2*n-s,n-r)
        * complement_probability(n,r)
        for r in range(lo,hi+1)
    )


def full_row_rank_probability(n):
    p=1.0
    for i in range(n): p *= 1.0-2.0**(i-2*n)
    return p


def main():
    rows=[]
    for n in [4,6,8,10,12,16,20,24,32,48,64]:
        ub_uncond=0.0
        for s in range(1,2*n):
            ub_uncond += math.comb(2*n,s)*fixed_partition_probability(n,s)
        pfull=full_row_rank_probability(n)
        ub=min(1.0,ub_uncond/pfull)
        rows.append({
            'n':n,'k':2*n,'full_row_rank_probability':pfull,
            'disconnected_union_bound_conditioned_full_rank':ub,
            'log2_union_bound':math.log2(ub) if ub>0 else float('-inf'),
            'bound_is_nontrivial':ub<1.0,
            'notes':'Union bound over nontrivial coordinate partitions; S and complement are double-counted.'
        })
    with (OUT/'disconnected_matroid_probability_bound.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)
    print('\n'.join(str(r) for r in rows))

if __name__=='__main__': main()
