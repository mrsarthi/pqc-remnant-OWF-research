#!/usr/bin/env python3
"""Exact linear-algebra break for the degenerate ell=1 parameter case.

When ell=1, q=2 and k=n. Exact binary decomposition is the identity,
so F_A(x) = A x over GF(2). Therefore F_A^T(x)=A^T x and can be computed
by matrix exponentiation in O(k^3 log T) bit operations (or better with fast
matrix multiplication), rather than T sequential map evaluations.
"""
import argparse
import numpy as np


def gf2_matmul(A, B):
    return ((A.astype(np.int64) @ B.astype(np.int64)) & 1).astype(np.uint8)


def gf2_matvec(A, x):
    return ((A.astype(np.int64) @ x.astype(np.int64)) & 1).astype(np.uint8)


def gf2_power(A, exponent):
    k = A.shape[0]
    result = np.eye(k, dtype=np.uint8)
    base = A.copy()
    e = int(exponent)
    multiplications = 0
    while e:
        if e & 1:
            result = gf2_matmul(result, base)
            multiplications += 1
        e >>= 1
        if e:
            base = gf2_matmul(base, base)
            multiplications += 1
    return result, multiplications


def direct_iterate(A, x, T):
    y = x.copy()
    for _ in range(T):
        y = gf2_matvec(A, y)
    return y


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--k', type=int, default=16)
    ap.add_argument('--seed', type=int, default=20261228)
    ap.add_argument('--large-T', type=int, default=10**12)
    args = ap.parse_args()
    rng = np.random.default_rng(args.seed)
    A = rng.integers(0,2,size=(args.k,args.k),dtype=np.uint8)
    x = rng.integers(0,2,size=args.k,dtype=np.uint8)
    small_checks=[]
    for T in [0,1,2,3,5,8,17,31,64,127]:
        P,mults=gf2_power(A,T)
        fast=gf2_matvec(P,x)
        slow=direct_iterate(A,x,T)
        small_checks.append({'T':T,'matrix_multiplications':mults,'matches_direct_iteration':bool(np.array_equal(fast,slow))})
    P,mults=gf2_power(A,args.large_T)
    result={
        'ell':1,'q':2,'k':args.k,
        'identity':'F_A(x)=A x over GF(2)',
        'large_T':args.large_T,
        'matrix_multiplications_for_power':mults,
        'log2_T':int(args.large_T).bit_length(),
        'checks':small_checks,
        'large_exponent_result_bits':int(P.size),
        'classification':'PROVEN algebraic parameter-specific shortcut; ell=1 is not a sequential candidate.'
    }
    import json
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    main()
