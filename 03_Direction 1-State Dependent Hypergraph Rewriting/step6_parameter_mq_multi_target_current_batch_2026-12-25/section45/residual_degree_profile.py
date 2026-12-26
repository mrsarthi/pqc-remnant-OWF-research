#!/usr/bin/env python3
"""Exact ANF degree audit of the residual inverse equations for q=2^ell.

For small n, construct random A (uniform entries mod q) with full-row-rank
A0=A mod2, choose a planted b*, solve the low-bit equation A0 b = y0,
parameterize b=b0+V z, then enumerate all z and Möbius-transform each
remaining output-bit truth table to obtain its exact ANF degree.
"""
import csv, random
from pathlib import Path
OUT=Path(__file__).resolve().parent

def gf2_rref(rows,ncols):
    a=rows[:]; n=len(a); piv=[]; r=0
    for c in range(ncols):
        p=next((i for i in range(r,n) if (a[i]>>c)&1),None)
        if p is None: continue
        a[r],a[p]=a[p],a[r]
        for i in range(n):
            if i!=r and ((a[i]>>c)&1): a[i]^=a[r]
        piv.append(c); r+=1
        if r==n: break
    return a,piv

def solve_particular(rref,piv,rhs,ncols):
    x=0
    for i,c in enumerate(piv):
        if (rhs>>i)&1: x|=1<<c
    return x

def kernel_basis(rref,piv,ncols):
    free=[c for c in range(ncols) if c not in set(piv)]
    basis=[]
    for f in free:
        v=1<<f
        for i,p in enumerate(piv):
            if (rref[i]>>f)&1: v|=1<<p
        basis.append(v)
    return basis

def mobius_anf(vals,d):
    a=vals[:]
    for bit in range(d):
        step=1<<bit
        for mask in range(1<<d):
            if mask&step: a[mask]^=a[mask^step]
    return [i for i,v in enumerate(a) if v]

def trial(n,ell,seed):
    rng=random.Random(seed); k=n*ell; q=1<<ell
    A=[[rng.randrange(q) for _ in range(k)] for _ in range(n)]
    A0=[sum(((A[i][j]&1)<<j) for j in range(k)) for i in range(n)]
    rref,piv=gf2_rref(A0,k)
    tries=0
    while len(piv)<n:
        tries+=1
        A=[[rng.randrange(q) for _ in range(k)] for _ in range(n)]
        A0=[sum(((A[i][j]&1)<<j) for j in range(k)) for i in range(n)]
        rref,piv=gf2_rref(A0,k)
    V=kernel_basis(rref,piv,k); d=len(V)
    bstar=rng.getrandbits(k)
    y=[(-sum(A[i][j]*((bstar>>j)&1) for j in range(k)))%q for i in range(n)]
    y0=sum(((y[i]&1)<<i) for i in range(n))
    b0=solve_particular(rref,piv,y0,k)
    rows=[]
    max_by_bit={r:0 for r in range(1,ell)}
    counts_by_bit={r:[] for r in range(1,ell)}
    # precompute all residual b vectors
    for r in range(1,ell):
        for i in range(n):
            vals=[]
            for z in range(1<<d):
                b=b0
                zz=z
                while zz:
                    bit=zz&-zz; idx=bit.bit_length()-1; b^=V[idx]; zz^=bit
                out=(-sum(A[i][j]*((b>>j)&1) for j in range(k)))%q
                vals.append((out>>r)&1)
            mons=mobius_anf(vals,d)
            degree=max((m.bit_count() for m in mons),default=0)
            max_by_bit[r]=max(max_by_bit[r],degree)
            counts_by_bit[r].append(degree)
    return {'n':n,'ell':ell,'k':k,'residual_variables':d,'seed':seed,
            'max_degree_by_bit':';'.join(f'{r}:{max_by_bit[r]}' for r in range(1,ell)),
            'max_degree_observed':max(max_by_bit.values(),default=0),
            'theoretical_degree_bound':min(d,1<<(ell-1)) if ell>=2 else 1,
            'row_degrees_by_bit':';'.join(f'{r}:{','.join(map(str,counts_by_bit[r]))}' for r in range(1,ell))}

def main():
    configs=[]
    for ell in range(2,7):
        n=3 if ell>=3 else 4
        seeds=[20261250+i for i in range(5)]
        for seed in seeds: configs.append((n,ell,seed))
    rows=[trial(*cfg) for cfg in configs]
    with (OUT/'residual_degree_profile.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print('\n'.join(str(r) for r in rows))
if __name__=='__main__':main()
