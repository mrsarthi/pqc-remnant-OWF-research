#!/usr/bin/env python3
"""Exhaustive finite-ensemble verification of fixed-input preimage moments."""
from itertools import product
from fractions import Fraction
from math import prod
import argparse,json
from pathlib import Path


def closed(n,ell):
    k=n*ell;q=1<<ell;N=1<<k
    m1=Fraction(N-1,N)
    m2=Fraction((N-1)*(N-2),N**2)
    Q=3**k-2*2**k+1
    R=4**k-3*3**k+3*2**k-1
    m3=Fraction((N-1)*(N-2)*(N-3),N**3)+Fraction(3*Q*(N-1),N**3)+Fraction(R*(2**n-1),N**3)
    return m1,m2,m3


def brute(n,ell):
    k=n*ell;q=1<<ell;N=1<<k
    total_m1=total_m2=total_m3=total_m4=0
    matrices=0
    # A is an n x k matrix; enumerate each entry in Z_q.
    for flat in product(range(q),repeat=n*k):
        matrices+=1
        cols=[flat[r*k:(r+1)*k] for r in range(n)]
        K=0
        # Fixed b=0. Every other c corresponds to a nonempty subset S.
        for mask in range(1,N):
            out_zero=True
            for r in range(n):
                s=0
                mm=mask; j=0
                while mm:
                    if mm&1: s += cols[r][j]
                    j+=1; mm>>=1
                if s%q: out_zero=False; break
            if out_zero: K+=1
        total_m1+=K
        total_m2+=K*(K-1)
        total_m3+=K*(K-1)*(K-2)
        total_m4+=K*(K-1)*(K-2)*(K-3)
    return {'matrices':matrices,'mean1':str(Fraction(total_m1,matrices)),
            'mean2':str(Fraction(total_m2,matrices)),
            'mean3':str(Fraction(total_m3,matrices)),
            'mean4':str(Fraction(total_m4,matrices)),
            'mean1_float':total_m1/matrices,'mean2_float':total_m2/matrices,'mean3_float':total_m3/matrices,'mean4_float':total_m4/matrices}


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--cases',default='1,3;2,2')
    ap.add_argument('--out',default='verify_fixed_input_preimage_moments_exhaustive.json');args=ap.parse_args()
    out={'method':'enumerate every A and all nonempty subsets c for fixed input b=0','cases':[]}
    for s in args.cases.split(';'):
        n,ell=map(int,s.split(',')); ex=brute(n,ell); th=closed(n,ell)
        ok=[Fraction(ex[f'mean{i}'])==th[i-1] for i in (1,2,3)]
        case={'n':n,'ell':ell,'k':n*ell,'theory':{'mean1':str(th[0]),'mean2_factorial':str(th[1]),'mean3_factorial':str(th[2])},'exhaustive':ex,'all_moments_match':all(ok)}
        out['cases'].append(case);print((n,ell),ex['matrices'],ok,ex['mean3_float'],float(th[2]),flush=True)
    Path(args.out).write_text(json.dumps(out,indent=2));print('Wrote',args.out)
if __name__=='__main__':main()
