#!/usr/bin/env python3
"""Exact small-instance low-bit target distribution under repeated F_A.

The transition includes the required negative sign F_A(x)=-A G^{-1}(x).

For q=4 (ell=2), enumerate every state x in Z_4^n for n=4..8 and estimate
no distribution: this is exact counting over the full finite state space for
fixed sampled matrices. At each iteration t, record the distribution of the
low-bit syndrome of F_A^t(x) for uniform x. Compare collision probability to
uniform 2^-n. This does not prove the asymptotic behavior or independence of
several challenges, but tests the fixed-A target model directly.
"""
import csv, math, random, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from multi_target_mq_audit import random_full_rank_matrix

OUT=Path(__file__).resolve().parent
SEED=20261229
TRIALS=3


def F_packed(x,A0,A1,n,k):
    out=0
    for i in range(n):
        s0=(A0[i]&x).bit_count()
        s1=(A1[i]&x).bit_count()
        val=(-(s0+2*s1))&3
        out |= val << (2*i)
    return out


def lowbits(x,n):
    out=0
    for i in range(n):
        out |= ((x>>(2*i))&1)<<i
    return out


def audit_one(n,trial,rng):
    k=2*n
    A0,rr,piv,transform=random_full_rank_matrix(rng,n,k)
    A1=[rng.getrandbits(k) for _ in range(n)]
    N=1<<(2*n)
    states=list(range(N))
    rows=[]
    for t in range(1,5):
        states=[F_packed(x,A0,A1,n,k) for x in states]
        cnt=Counter(lowbits(x,n) for x in states)
        collision=sum(c*c for c in cnt.values())/(N*N)
        support=len(cnt)
        rows.append({
            'n':n,'k':k,'trial':trial,'T':t,
            'state_count':N,'lowbit_support':support,
            'collision_probability':collision,
            'uniform_collision_probability':1/(1<<n),
            'collision_ratio_to_uniform':collision*(1<<n),
            'max_lowbit_probability':max(cnt.values())/N,
            'uniform_max_probability':1/(1<<n),
        })
    return rows


def main():
    rng=random.Random(SEED)
    rows=[]
    for n in range(4,11):
        for trial in range(2 if n >= 9 else TRIALS):
            rows.extend(audit_one(n,trial,rng))
    with (OUT/'endpoint_lowbit_distribution_audit_extended.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)
    summary=[]
    for n in range(4,11):
        for t in range(1,5):
            group=[r for r in rows if r['n']==n and r['T']==t]
            summary.append({'n':n,'T':t,'trials':len(group),
                'mean_collision_ratio':sum(r['collision_ratio_to_uniform'] for r in group)/len(group),
                'min_collision_ratio':min(r['collision_ratio_to_uniform'] for r in group),
                'max_collision_ratio':max(r['collision_ratio_to_uniform'] for r in group),
                'mean_support_fraction':sum(r['lowbit_support']/(1<<n) for r in group)/len(group),
                'max_ratio_to_uniform_maxprob':max(r['max_lowbit_probability']/(1/(1<<n)) for r in group)})
    with (OUT/'endpoint_lowbit_distribution_summary_extended.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(summary[0].keys()));w.writeheader();w.writerows(summary)
    print(summary)

if __name__=='__main__':main()
