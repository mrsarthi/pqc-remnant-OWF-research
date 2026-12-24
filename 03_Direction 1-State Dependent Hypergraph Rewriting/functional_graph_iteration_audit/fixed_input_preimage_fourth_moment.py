#!/usr/bin/env python3
"""Exact fourth factorial moment of fixed-input alternate-preimage count.

For K_b = #{c != b: F_A(c)=F_A(b)}, enumerate ordered quadruples of distinct
nonempty subsets. Each coordinate contributes one of 16 row patterns in F_2^4.
For each exact pattern support R, count sequences by inclusion-exclusion and
compute the generated subgroup size in (Z/2^ell)^4 via Smith normal form.
"""
from __future__ import annotations
from fractions import Fraction
from itertools import combinations
from math import comb,gcd
import argparse,json,time
from pathlib import Path
import sympy as sp
from sympy.matrices.normalforms import smith_normal_form
from sympy.polys.domains import ZZ


def cols_valid(R,r):
    for i in range(r):
        if not any((p>>i)&1 for p in R): return False
    for i,j in combinations(range(r),2):
        if not any(((p>>i)&1)!=((p>>j)&1) for p in R): return False
    return True


def image_size(R,r,q):
    M=sp.Matrix([[(p>>i)&1 for p in R] for i in range(r)])
    D=smith_normal_form(M,domain=ZZ)
    z=1
    for i in range(min(D.rows,D.cols)):
        d=abs(int(D[i,i]))
        if d: z*=q//gcd(q,d)
    return z


def exact_fourth(n,ell,progress=False):
    r=4;k=n*ell;q=1<<ell;N=1<<k
    patterns=list(range(1,1<<r))
    total=Fraction(0); contributions=[]; valid=0; start=time.time()
    for mask in range(1,1<<len(patterns)):
        R=[p for j,p in enumerate(patterns) if (mask>>j)&1]
        if not cols_valid(R,r): continue
        m=len(R)
        cnt=sum((-1)**(m-j)*comb(m,j)*(j+1)**k for j in range(m+1))
        if not cnt: continue
        valid+=1
        H=image_size(R,r,q)
        pr=Fraction(1,H**n)
        term=cnt*pr
        total+=term
        if H<q**r:
            contributions.append({'patterns':[format(p,'04b') for p in R], 'sequence_count':cnt,
                                  'image_size_per_row':H,'probability':str(pr),'contribution':str(term)})
        if progress and valid%500==0: print('valid',valid,'elapsed',round(time.time()-start,1),flush=True)
    base=Fraction((N-1)*(N-2)*(N-3)*(N-4),N**4)
    return {'n':n,'ell':ell,'k':k,'q':q,'N':N,'valid_pattern_sets':valid,
            'E_K4_factorial':str(total),'random_mapping_E_K4_factorial':str(base),
            'ratio_vs_random_mapping':float(total/base) if base else None,
            'E_K4_float':float(total),'random_mapping_E_K4_float':float(base),
            'non_surjective_pattern_classes':contributions,'seconds':time.time()-start}


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--cases',default='2,2;2,3;2,4;4,4;2,10;4,5')
    ap.add_argument('--out',default='fixed_input_preimage_fourth_moment.json');ap.add_argument('--progress',action='store_true');a=ap.parse_args()
    out={'method':'exact inclusion-exclusion over 15 nonzero patterns plus Smith normal form in (Z/2^ell)^4','cases':[]}
    for s in a.cases.split(';'):
        n,ell=map(int,s.split(','));x=exact_fourth(n,ell,a.progress);out['cases'].append(x)
        print((n,ell),'k',x['k'],'valid',x['valid_pattern_sets'],'ratio',x['ratio_vs_random_mapping'],'seconds',round(x['seconds'],2),flush=True)
    Path(a.out).write_text(json.dumps(out,indent=2));print('Wrote',a.out)
if __name__=='__main__':main()
