#!/usr/bin/env python3
"""Audit whether the LSB linear projection closes under iteration.

Exact ANF via the Boolean Möbius transform. We focus on bit 0 of each
coordinate, because one application is visibly linear in the input bits
modulo 2. The question is whether this low-bit subsystem stays linear
or quickly inherits nonlinear carry information from higher bits.
"""
from __future__ import annotations
import argparse,csv,random,statistics
from pathlib import Path
import numpy as np

def build_map(n,ell,A):
    k=n*ell; N=1<<k; q=1<<ell; mask=q-1
    xs=np.arange(N,dtype=np.uint64)
    bits=((xs[:,None]>>np.arange(k,dtype=np.uint64))&1).astype(np.int64)
    out=np.zeros(N,dtype=np.uint64)
    for r in range(n):
        acc=-(bits @ np.asarray(A[r],dtype=np.int64))
        out |= (acc & mask).astype(np.uint64) << (r*ell)
    return out

def anf_stats(values,k,bitpos):
    coeff=((values>>bitpos)&1).astype(np.uint8).copy()
    # Möbius transform from truth table to ANF coefficients.
    N=len(coeff)
    for i in range(k):
        step=1<<i
        for start in range(0,N,2*step):
            coeff[start+step:start+2*step] ^= coeff[start:start+step]
    nz=np.flatnonzero(coeff)
    if len(nz)==0: return 0,0.0,0
    deg=max(int(x).bit_count() for x in nz)
    return deg, len(nz)/N, len(nz)

def main():
    p=argparse.ArgumentParser();p.add_argument('--n',type=int,default=2);p.add_argument('--ell',type=int,default=8)
    p.add_argument('--matrices',type=int,default=8);p.add_argument('--max-t',type=int,default=4)
    p.add_argument('--seed',type=int,default=20261226);p.add_argument('--out',default='/mnt/data/step4_low_bit_linearization.csv');a=p.parse_args()
    n,ell=a.n,a.ell;k=n*ell;N=1<<k;q=1<<ell
    if k>16: raise SystemExit('cap k<=16 for exact ANF')
    rng=random.Random(a.seed); rows=[]
    for c in range(a.matrices):
        A=[[rng.randrange(q) for _ in range(k)] for _ in range(n)]
        f=build_map(n,ell,A); cur=np.arange(N,dtype=np.int64)
        for t in range(1,a.max_t+1):
            cur=f[cur]
            for r in range(n):
                deg,density,terms=anf_stats(cur,k,r*ell)
                rows.append(dict(case=c,n=n,ell=ell,k=k,T=t,coordinate=r,output_bit=0,
                                 anf_degree=deg,anf_density=density,anf_terms=terms))
    with open(a.out,'w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    for t in range(1,a.max_t+1):
        rr=[r for r in rows if r['T']==t]
        print(f"T={t}: LSB degree mean={statistics.mean(r['anf_degree'] for r in rr):.2f}/{k}; "
              f"linear fraction={sum(r['anf_degree']<=1 for r in rr)}/{len(rr)}; "
              f"ANF terms mean={statistics.mean(r['anf_terms'] for r in rr):.1f}/{N}")
    print('wrote',a.out)
if __name__=='__main__':main()
