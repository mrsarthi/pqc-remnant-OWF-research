#!/usr/bin/env python3
"""Exhaustively verify C2 mean/variance and C4 mean for two complete tiny ensembles."""
from __future__ import annotations
from itertools import product
from fractions import Fraction
from math import comb
import json
from pathlib import Path
from collision_moment_theorems import exact_parameters


def run(n,ell):
    k=n*ell; q=1<<ell; N=1<<k; total=q**(n*k)
    sum_c2=0; sum_c2_sq=0; sum_c4=0
    for coeffs in product(range(q),repeat=n*k):
        A=[coeffs[r*k:(r+1)*k] for r in range(n)]
        indeg=[0]*N
        for x in range(N):
            out=0
            for r in range(n):
                acc=0
                for j in range(k):
                    if (x>>j)&1: acc-=A[r][j]
                out|=(acc%q)<<(r*ell)
            indeg[out]+=1
        c2=sum(d*(d-1)//2 for d in indeg)
        c4=sum(d*(d-1)*(d-2)*(d-3)//24 for d in indeg if d>=4)
        sum_c2+=c2; sum_c2_sq+=c2*c2; sum_c4+=c4
    mean=Fraction(sum_c2,total)
    var=Fraction(sum_c2_sq,total)-mean**2
    mean4=Fraction(sum_c4,total)
    pred=exact_parameters(n,ell)
    assert mean==Fraction(pred['mean_C2_exact'])
    assert var==Fraction(pred['Var_C2_exact'])
    assert mean4==Fraction(pred['EC4_exact'])
    return {'n':n,'ell':ell,'k':k,'N':N,'matrices':total,
            'mean_C2_exhaustive':str(mean),'Var_C2_exhaustive':str(var),
            'mean_C4_exhaustive':str(mean4),'all_exact_formula_checks_passed':True}


def main():
    rows=[run(1,3),run(2,2)]
    out={'verification':'complete enumeration of every A for both settings','results':rows}
    Path('collision_moment_exhaustive_verification.json').write_text(json.dumps(out,indent=2))
    print(json.dumps(out,indent=2))

if __name__=='__main__':main()
