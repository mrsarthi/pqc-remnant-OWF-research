#!/usr/bin/env python3
"""Brute-force verification of the exact 2-adic conditional-support formula."""
from itertools import product
import numpy as np
from sympy import Matrix
from two_adic_orbit_filtration import hnf_basis, conditional_entropy_bits


def verify_case(k,ell,B,b):
    q=1<<ell
    H=hnf_basis(B,k,q)
    R,fixed=conditional_entropy_bits(B,b,k,ell,H)
    # Transcript outputs all zero: a lies in kernel(B^T).
    hist={}
    for a in product(range(q), repeat=k):
        if all(sum(a[j]*((v>>j)&1) for j in range(k))%q==0 for v in B):
            y=sum(a[j]*((b>>j)&1) for j in range(k))%q
            hist[y]=hist.get(y,0)+1
    support=set(hist)
    expected={z for z in range(q) if z%(1<<(ell-R))==0} if R<ell else set(range(q))
    # subgroup should be multiples of 2^(ell-R), with uniform multiplicity.
    assert support==expected,(k,ell,B,b,R,hist,expected)
    assert len(set(hist.values()))==1,(k,ell,B,b,R,hist)
    assert len(support)==(1<<R),(k,ell,B,b,R,hist)
    return {'k':k,'ell':ell,'R':R,'fixed_low_bits':fixed,'support_size':len(support),
            'fiber_size_per_output':next(iter(hist.values()))}


def main():
    rng=np.random.default_rng(20261224)
    tests=[]
    # exhaustive all small random matrices B,b for q=4, k<=4, 1..3 columns
    for k,ell in [(2,2),(3,2),(4,2),(2,3)]:
        for _ in range(80):
            m=int(rng.integers(0,min(k,3)+1))
            B=[int(rng.integers(0,1<<k)) for _ in range(m)]
            b=int(rng.integers(0,1<<k))
            tests.append(verify_case(k,ell,B,b))
    print(f"PASS: {len(tests)} brute-force transcript cases")
    print("R histogram:", {str(r):sum(t['R']==r for t in tests) for r in range(4)})
    print("all subgroup sizes and uniformity checks passed")

if __name__=='__main__': main()
