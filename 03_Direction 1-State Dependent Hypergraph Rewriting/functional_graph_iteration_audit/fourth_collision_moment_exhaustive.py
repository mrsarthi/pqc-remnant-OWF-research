#!/usr/bin/env python3
"""Exhaustive fourth preimage-collision moment for n=2, ell=2, k=4."""
from itertools import product, combinations
from collections import Counter
from math import comb
from fractions import Fraction
from pathlib import Path
import json

n=2; ell=2; k=4; q=4; N=16

def comb4(x): return x*(x-1)*(x-2)*(x-3)//24 if x>=4 else 0

def matrix_from_code(code):
    A=[[0]*k for _ in range(n)]
    for r in range(n):
        for j in range(k):
            A[r][j]=code%q; code//=q
    return A

def apply(A,x):
    out=0
    for r in range(n):
        acc=0
        for j in range(k):
            if (x>>j)&1: acc-=A[r][j]
        out |= (acc%q) << (r*ell)
    return out

def main():
    total=q**(n*k)
    sum_c4=0
    hist_c4=Counter(); image_hist=Counter()
    for code in range(total):
        A=matrix_from_code(code)
        indeg=[0]*N
        for x in range(N): indeg[apply(A,x)]+=1
        c4=sum(comb4(d) for d in indeg)
        sum_c4+=c4; hist_c4[c4]+=1; image_hist[sum(d>0 for d in indeg)]+=1
    mean=Fraction(sum_c4,total)
    random_mean=Fraction(comb(N,4),N**3)
    out={'n':n,'ell':ell,'k':k,'q':q,'N':N,'matrices':total,
         'mean_C4_exact':str(mean),'mean_C4_float':float(mean),
         'uniform_random_mapping_mean_exact':str(random_mean),
         'uniform_random_mapping_mean_float':float(random_mean),
         'ratio_to_random':float(mean/random_mean),
         'C4_histogram':{str(k):v for k,v in sorted(hist_c4.items())},
         'image_size_histogram':{str(k):v for k,v in sorted(image_hist.items())}}
    Path('fourth_collision_moment_exhaustive.json').write_text(json.dumps(out,indent=2))
    print(json.dumps(out,indent=2))

if __name__=='__main__': main()
