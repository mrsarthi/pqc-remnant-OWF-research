#!/usr/bin/env python3
"""Exact t=1 adaptive-orbit first moment for the next state's alternate-preimage count.

For fixed nonzero b0, let b1=G^{-1}(F_A(b0)) and
K_{b1}=#{c != b1 : F_A(c)=F_A(b1)}.
This exhaustively enumerates all A for small settings and checks the derived
closed form for E_A[K_{b1} | b0].
"""
from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np


def pack_outputs(A: np.ndarray, n: int, ell: int) -> np.ndarray:
    q=1<<ell; k=n*ell; N=1<<k
    M=np.arange(N,dtype=np.uint32)
    out=np.zeros((A.shape[0],N),dtype=np.uint32)
    for r in range(n):
        row=np.zeros((A.shape[0],N),dtype=np.uint32)
        for j in range(k):
            bit=((M>>j)&1).astype(np.uint32)
            row=(row + A[:,r*k+j,None].astype(np.uint32)*bit[None,:]) % q
        row=(-row) & (q-1)  # negate this coordinate modulo q before packing
        out |= row << (r*ell)
    return out


def predicted_mean(n:int,ell:int,b0:int)->float:
    k=n*ell; N=1<<k
    B=[j for j in range(k) if (b0>>j)&1]
    L={r*ell for r in range(n)}
    h=len(B); h0=len(set(B)&L)
    correction=(2.0**(-(h-h0)) + (2.0**(-h) if h0==0 else 0.0))/N
    return 1.0-correction


def run(n:int,ell:int,b0_values:list[int]):
    q=1<<ell; k=n*ell; N=1<<k
    total_matrices=q**(n*k)
    vals=np.arange(total_matrices,dtype=np.uint64)
    A=np.empty((total_matrices,n*k),dtype=np.uint16 if q>256 else np.uint8)
    for p in range(n*k):
        A[:,p]=(vals//(q**p))%q
    F=pack_outputs(A,n,ell)
    M=np.arange(N,dtype=np.int64)
    result=[]
    for b0 in b0_values:
        b1=F[:,b0].astype(np.int64)
        target=F[np.arange(total_matrices),b1]
        K=np.zeros(total_matrices,dtype=np.int32)
        for c in range(N):
            K += (F[:,c]==target)
        K -= 1  # remove the known current input b1 itself
        empirical=float(K.mean())
        pred=predicted_mean(n,ell,b0)
        by_b1={}
        for value in np.unique(b1):
            mask=(b1==value)
            by_b1[str(int(value))]={'count':int(mask.sum()),'mean_K':float(K[mask].mean())}
        result.append({'b0':b0,'weight':int(b0.bit_count()),'b0_lsb_weight':sum((b0>>(r*ell))&1 for r in range(n)),
                       'matrices':total_matrices,'empirical_mean_K':empirical,
                       'predicted_mean_K':pred,'absolute_error':abs(empirical-pred),
                       'K_histogram':{str(int(v)):int(c) for v,c in zip(*np.unique(K,return_counts=True))},
                       'conditional_means_by_b1':by_b1})
    return {'n':n,'ell':ell,'k':k,'q':q,'N':N,'total_matrices':total_matrices,
            'method':'exhaustive enumeration of every A; b1 is computed from F_A(b0); count all alternate inputs to F_A(b1)',
            'results':result}


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--cases',default='1,3,all;2,2,all')
    ap.add_argument('--out',default='adaptive_orbit_first_fiber_moment_results.json')
    a=ap.parse_args(); allout=[]
    for item in a.cases.split(';'):
        n_s,ell_s,b_s=item.split(',')
        n=int(n_s); ell=int(ell_s); k=n*ell
        bvals=list(range(1,1<<k)) if b_s=='all' else [int(b_s)]
        out=run(n,ell,bvals); allout.extend(out['results'])
        err=max(x['absolute_error'] for x in out['results'])
        print((n,ell,len(bvals)),'starts; max absolute error',err,flush=True)
    final={'method':'exhaustive all matrices and all nonzero fixed starts b0 for each listed setting', 'cases':allout}
    Path(a.out).write_text(json.dumps(final,indent=2))
    print('wrote',a.out)
if __name__=='__main__': main()
