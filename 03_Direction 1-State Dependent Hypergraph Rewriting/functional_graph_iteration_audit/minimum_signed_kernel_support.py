#!/usr/bin/env python3
"""Monte Carlo minimum support of {-1,0,1} kernel relations for random A mod 2^ell.

Searches exact signed classes v in {-1,0,1}^k/{+/-1}, ordered by support.
The first found relation is the minimum signed support for that matrix.
"""
from __future__ import annotations
import argparse, json, math, time
from pathlib import Path
import numpy as np
from numba import njit

@njit(cache=True)
def find_min_support(A, k, ell, max_weight):
    n=A.shape[0]; q=1<<ell; limit=1<<k
    for w in range(1,max_weight+1):
        sign_count=1<<(w-1)
        mask=(1<<w)-1
        while mask<limit:
            idx=np.empty(w,dtype=np.int64); p=0
            for j in range(k):
                if (mask>>j)&1:
                    idx[p]=j; p+=1
            for s in range(sign_count):
                hit=True
                for r in range(n):
                    acc=A[r,idx[0]]
                    for j in range(1,w):
                        sign=1 if ((s>>(j-1))&1)==0 else -1
                        acc += sign*A[r,idx[j]]
                    if acc%q != 0:
                        hit=False; break
                if hit: return w
            # Gosper's hack: next k-bit integer with same popcount.
            low=mask & -mask
            ripple=mask+low
            mask=(((ripple ^ mask)>>2)//low) | ripple
    return 0


def poisson_cdf(k,maxw):
    N=1<<k; lam=0.0; rows=[]
    for w in range(1,maxw+1):
        lw=math.comb(k,w)*(2**(w-1))/N
        lam += lw
        rows.append({'w':w,'expected_relations_exact':lw,'cumulative_lambda':lam,
                     'poisson_P_min_le_w':1-math.exp(-lam)})
    return rows


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--cases',default='4,4,60,5;3,6,60,6;4,5,60,7;2,11,40,8;2,10,40,7')
    ap.add_argument('--seed',type=int,default=20261229)
    ap.add_argument('--out',default='minimum_signed_kernel_support_results.json')
    args=ap.parse_args(); rng=np.random.default_rng(args.seed)
    all_cases=[]; t0=time.time()
    for spec in args.cases.split(';'):
        n,ell,reps,maxw=map(int,spec.split(',')); k=n*ell; q=1<<ell
        mins=[]; elapsed=[]
        for rep in range(reps):
            A=rng.integers(0,q,size=(n,k),dtype=np.int64)
            t=time.perf_counter(); w=find_min_support(A,k,ell,maxw); elapsed.append(time.perf_counter()-t)
            mins.append(w)
        hist={str(w):mins.count(w) for w in sorted(set(mins))}
        if 0 in mins: hist['not_found_within_max_weight']=mins.count(0)
        all_cases.append({'n':n,'ell':ell,'k':k,'q':q,'N':1<<k,'reps':reps,'max_weight_searched':maxw,
                          'observed_min_support_histogram':hist,
                          'observed_mean_min_support_found':float(np.mean([w for w in mins if w>0])) if any(w>0 for w in mins) else None,
                          'observed_mean_relative_support_found':float(np.mean([w/k for w in mins if w>0])) if any(w>0 for w in mins) else None,
                          'poisson_first_moment_heuristic':poisson_cdf(k,maxw),
                          'mean_search_seconds':float(np.mean(elapsed)),'raw_min_supports':mins})
        print(json.dumps(all_cases[-1],indent=2),flush=True)
    result={'metadata':{'date':'2026-12-24','seed':args.seed,
                        'method':'exact search over signed kernel vectors in increasing Hamming support; random uniform A',
                        'warning':'Poisson CDF is a heuristic based on first moments; it is not used as proof. The asymptotic theorem is derived separately.'},
            'cases':all_cases,'runtime_seconds':time.time()-t0}
    Path(args.out).write_text(json.dumps(result,indent=2))

if __name__=='__main__':main()
