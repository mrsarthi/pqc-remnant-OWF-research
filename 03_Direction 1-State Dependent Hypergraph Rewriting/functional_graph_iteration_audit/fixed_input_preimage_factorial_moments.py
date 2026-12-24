#!/usr/bin/env python3
"""Exact first three factorial moments of the number of alternate preimages.

For fixed b in {0,1}^k, K_b = #{c != b : F_A(c)=F_A(b)}.
Write c=b xor 1_S. Then the event is a signed subset sum over a random
sequence in G=(Z/2^ell)^n. This script computes E[(K_b)_3] exactly by
classifying the eight possible coordinate patterns of three subsets.
"""
from __future__ import annotations
from fractions import Fraction
from itertools import combinations
from math import comb, gcd
import argparse, json
from pathlib import Path
import sympy as sp
from sympy.matrices.normalforms import smith_normal_form
from sympy.polys.domains import ZZ

NONZERO_PATTERNS=list(range(1,8))


def image_size_for_pattern_set(R, q):
    if not R: return 1
    M=sp.Matrix([[ (p>>i)&1 for p in R] for i in range(3)])
    D=smith_normal_form(M,domain=ZZ)
    sz=1
    for i in range(min(D.rows,D.cols)):
        d=abs(int(D[i,i]))
        if d:
            sz *= q//gcd(q,d)
    return sz


def columns_valid(R):
    # Each of the three subsets must be nonempty.
    for i in range(3):
        if not any((p>>i)&1 for p in R): return False
    # Each pair of subsets must differ somewhere.
    for i,j in combinations(range(3),2):
        if not any(((p>>i)&1)!=((p>>j)&1) for p in R): return False
    return True


def exact_moments(n,ell):
    k=n*ell; q=1<<ell; N=1<<k
    # First factorial moment: each nonempty S has probability 1/N.
    m1=Fraction(N-1,N)
    # Second factorial moment: all distinct subset indicators pairwise independent.
    m2=Fraction((N-1)*(N-2),N*N)
    m3=Fraction(0,1)
    contributions=[]
    for mask in range(1,1<<7):
        R=[p for j,p in enumerate(NONZERO_PATTERNS) if (mask>>j)&1]
        if not columns_valid(R): continue
        r=len(R)
        # Number of ordered k-coordinate pattern sequences using exactly all p in R,
        # with 000 allowed: inclusion-exclusion over missing patterns.
        count=sum((-1)**(r-j)*comb(r,j)*(j+1)**k for j in range(r+1))
        if count==0: continue
        H=image_size_for_pattern_set(R,q)
        prob=Fraction(1,H**n)
        term=count*prob
        m3 += term
        contributions.append({'patterns':[format(p,'03b') for p in R], 'sequence_count':count,
                              'image_size_per_row':H,'joint_probability':str(prob),
                              'contribution':str(term)})
    rand3=Fraction((N-1)*(N-2)*(N-3),N**3)
    return {'n':n,'ell':ell,'k':k,'q':q,'N':N,
            'E_K':str(m1),'E_K2_factorial':str(m2),'E_K3_factorial':str(m3),
            'random_mapping_E_K3_factorial':str(rand3),
            'third_factorial_moment_ratio_vs_random_mapping':float(m3/rand3) if rand3 else None,
            'third_factorial_moment_float':float(m3),'random_mapping_third_factorial_float':float(rand3),
            'pattern_class_count':len(contributions),'contributions':contributions}


def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--cases',default='2,2;2,3;2,4;2,5;3,2;4,2;2,8;4,4;2,10;4,5')
    ap.add_argument('--out',default='fixed_input_preimage_factorial_moments.json'); args=ap.parse_args()
    out={'method':'exact pattern-class enumeration using Smith normal forms over Z_(2^ell)','cases':[]}
    for s in args.cases.split(';'):
        n,ell=map(int,s.split(',')); r=exact_moments(n,ell); out['cases'].append(r)
        print((n,ell),'k',r['k'],'ratio',r['third_factorial_moment_ratio_vs_random_mapping'],'E3',r['third_factorial_moment_float'],flush=True)
    Path(args.out).write_text(json.dumps(out,indent=2)); print('Wrote',args.out)
if __name__=='__main__': main()
