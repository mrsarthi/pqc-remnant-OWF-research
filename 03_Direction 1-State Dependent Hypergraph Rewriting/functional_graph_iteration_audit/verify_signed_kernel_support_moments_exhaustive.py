#!/usr/bin/env python3
"""Exhaustively verify support-stratified signed-kernel moments on tiny ensembles."""
from __future__ import annotations
from itertools import combinations, product
from collections import Counter
from fractions import Fraction
import json, math
from pathlib import Path
import numpy as np


def signed_classes(k,w):
    for cols in combinations(range(k),w):
        for bits in range(1<<(w-1)):
            v=[0]*k; v[cols[0]]=1
            for j in range(1,w): v[cols[j]]=1 if ((bits>>(j-1))&1)==0 else -1
            yield tuple(v)


def expected_mean_var(n,ell,k,w):
    N=1<<k; C=math.comb(k,w); m=1<<(w-1); p=Fraction(1,N)
    mean=Fraction(C*m,N)
    var=C*m*p*(1-p)+C*m*(m-1)*Fraction(2**n-1,N**2)
    return mean,var


def run(n,ell):
    k=n*ell; q=1<<ell; total=q**(n*k)
    vectors={w:list(signed_classes(k,w)) for w in range(1,k+1)}
    z_values=[]; mins=Counter()
    for code in range(total):
        A=[[0]*k for _ in range(n)]
        z=code
        for r in range(n):
            for j in range(k):
                A[r][j]=z%q; z//=q
        counts=[]
        for w in range(1,k+1):
            cnt=0
            for v in vectors[w]:
                if all(sum(A[r][j]*v[j] for j in range(k))%q==0 for r in range(n)):
                    cnt+=1
            counts.append(cnt)
        z_values.append(counts)
        mw=next((i+1 for i,c in enumerate(counts) if c),None)
        mins[str(mw)]=mins.get(str(mw),0)+1
    arr=np.array(z_values,dtype=np.float64)
    rows=[]
    for w in range(1,k+1):
        mean,var=expected_mean_var(n,ell,k,w)
        obs_mean=Fraction(int(arr[:,w-1].sum()),total)
        # population variance exactly via integer sums
        vals=[int(r[w-1]) for r in z_values]
        obs_var=Fraction(sum(x*x for x in vals),total)-obs_mean*obs_mean
        rows.append({'w':w,'classes':len(vectors[w]),'observed_mean':str(obs_mean),'theory_mean':str(mean),
                     'observed_variance':str(obs_var),'theory_variance':str(var),
                     'mean_matches':obs_mean==mean,'variance_matches':obs_var==var})
    covs=[]
    for w in range(k):
        for u in range(w+1,k):
            m1=Fraction(int(arr[:,w].sum()),total); m2=Fraction(int(arr[:,u].sum()),total)
            prod=Fraction(sum(int(r[w])*int(r[u]) for r in z_values),total)
            cov=prod-m1*m2
            covs.append({'w':w+1,'u':u+1,'covariance':str(cov),'zero':cov==0})
    return {'n':n,'ell':ell,'k':k,'q':q,'N':1<<k,'matrices_exhausted':total,
            'support_moments':rows,'cross_support_covariances':covs,
            'minimum_support_histogram':mins,
            'all_means_and_variances_match':all(x['mean_matches'] and x['variance_matches'] for x in rows),
            'all_cross_support_covariances_zero':all(x['zero'] for x in covs)}


def main():
    results=[run(1,3),run(2,2)]
    out={'metadata':{'method':'complete enumeration of every A over each tiny parameter ensemble',
                     'purpose':'verify exact support-stratified signed-kernel mean/variance and zero cross-support covariance'},
         'results':results}
    Path('signed_kernel_support_exhaustive_verification.json').write_text(json.dumps(out,indent=2))
    print(json.dumps(out,indent=2))

if __name__=='__main__':main()
