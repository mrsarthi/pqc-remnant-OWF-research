#!/usr/bin/env python3
"""Exhaustive/sampled verifier for the section-independent rank lower bound.

For A (n x k), K=ker(A), V a basis, P_i the polar matrices, and
W={u: V^T P_i u=0 for every i}, every linear right inverse R of A
induces L_R:y -> (V^T P_i R y)_i.  We verify
    rank(L_R) >= n - rank(A(W))
for all right inverses in the tested instances.
"""
import csv, itertools, random
from pathlib import Path
from section_choice_rank_audit import (
    rand_full, nullspace, rank, section_right_inverse, p_times_v, dot
)
OUT=Path(__file__).resolve().parent


def mat_vec(rows, x):
    return sum(dot(row,x)<<i for i,row in enumerate(rows))


def build_L(A, K, Rcols, n, k):
    # Rows indexed by (matrix row i, kernel basis vector v), columns by target bit.
    out=[]
    for ai in A:
        for v in K:
            p=p_times_v(ai,v,k)
            out.append(sum(dot(p, Rcols[t])<<t for t in range(n)))
    return out


def section_from_S(Rcols, V, Scols, n, k):
    # R'_t = R_t + V*S_t. V is a list of kernel basis vectors.
    r=len(V); result=[]
    for t in range(n):
        x=Rcols[t]
        coeff=Scols[t]
        for a,v in enumerate(V):
            if (coeff>>a)&1: x ^= v
        result.append(x)
    return result


def enumerate_full_rank(n,k):
    # k small only; rows encoded as k-bit masks.
    for A in itertools.product(range(1<<k), repeat=n):
        if rank(A,k)==n:
            yield list(A)


def run_case(n,k, matrices, exhaustive_sections=True, rng_seed=20261225):
    rng=random.Random(rng_seed+n*100+k)
    result={'n':n,'k':k,'matrices_checked':0,'sections_checked':0,
            'min_observed_rank_slack':None,'zero_section_found':0}
    r=k-n
    for A in matrices:
        K=nullspace(A,k)
        W=nullspace([p_times_v(ai,v,k) for ai in A for v in K],k)
        AW=[mat_vec(A,w) for w in W]
        aw_rank=rank(AW,n)
        lower=n-aw_rank
        R=section_right_inverse(A,n,k)
        if exhaustive_sections:
            choices=range(1<<(r*n))
        else:
            choices=[rng.getrandbits(r*n) for _ in range(80)]
            choices.append(0)
        for packed in choices:
            Scols=[(packed>>(t*r))&((1<<r)-1) for t in range(n)]
            Rp=section_from_S(R,K,Scols,n,k)
            L=build_L(A,K,Rp,n,k)
            lr=rank(L,n)
            slack=lr-lower
            result['min_observed_rank_slack'] = slack if result['min_observed_rank_slack'] is None else min(result['min_observed_rank_slack'],slack)
            if lr<lower:
                raise AssertionError((n,k,A,aw_rank,lr,lower))
            if lr==0:
                result['zero_section_found']+=1
            result['sections_checked']+=1
        result['matrices_checked']+=1
    return result


def main():
    cases=[]
    # Exhaust all full-rank n=1, k=2 and n=2, k=4 matrices and all sections.
    for n,k in [(1,2),(2,4)]:
        cases.append(run_case(n,k,enumerate_full_rank(n,k),True))
    # n=3,k=6: sample full-rank matrices and all 2^(9) sections each.
    rng=random.Random(20261225)
    mats=[rand_full(rng,3,6) for _ in range(40)]
    cases.append(run_case(3,6,mats,True))
    with (OUT/'section_affine_rank_exhaustive_check.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(cases[0].keys()));w.writeheader();w.writerows(cases)
    print(cases)

if __name__=='__main__':main()
