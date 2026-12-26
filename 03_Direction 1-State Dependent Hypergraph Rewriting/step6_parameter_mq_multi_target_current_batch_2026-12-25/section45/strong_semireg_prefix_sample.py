#!/usr/bin/env python3
"""Finite exploratory sample of the gamma~0.2 strong-semi-regularity condition.

For n=20 square Boolean MQ systems, fix 16 variables and leave 4. The
Hilbert-series witness-degree heuristic from Faugere et al. gives degree 2
for this finite ratio. We sample prefixes and check whether 1 belongs to the
row span of the degree-2 Boolean Macaulay matrix. This is NOT a proof of the
asymptotic 0.17-strong condition.
"""
import csv, random, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from multi_target_mq_audit import random_full_rank_matrix, kernel_basis, direct_output, vec_to_bits, target_polynomials, evaluate_poly

OUT=Path(__file__).resolve().parent
N=20; K=40; FIX=16; FREE=4; SAMPLES=10000; SEED=20261225


def rank(rows, ncols):
    basis=[0]*ncols
    for row in rows:
        while row:
            p=row.bit_length()-1
            if basis[p]: row ^= basis[p]
            else:
                basis[p]=row; break
    return sum(x!=0 for x in basis), bool(basis[0])


def specialize(polys, prefix):
    rows=[]
    for p in polys:
        coeff={}
        for m,c in p.items():
            fixed=m & ((1<<FIX)-1)
            if (fixed & prefix) != fixed: continue
            residual=m >> FIX
            coeff[residual]=coeff.get(residual,0)^c
        row=coeff.get(0,0) # constant at bit 0
        for a in range(FREE):
            if coeff.get(1<<a,0): row |= 1<<(1+a)
        idx=0
        for a in range(FREE):
            for b in range(a+1,FREE):
                if coeff.get((1<<a)|(1<<b),0): row |= 1<<(5+idx)
                idx+=1
        rows.append(row)
    return rows


def random_control(rng):
    polys=[]
    zstar=rng.getrandbits(N)
    for i in range(N):
        p={}
        for a in range(N):
            if rng.getrandbits(1): p[1<<a]=1
        for a in range(N):
            for b in range(a+1,N):
                if rng.getrandbits(1): p[(1<<a)|(1<<b)]=1
        # Plant zstar by adjusting the constant term.
        val=0
        for m,c in p.items():
            if (m & zstar)==m: val ^= c
        if val: p[0]=1
        polys.append(p)
    return polys,zstar


def sample_one(label, polys, zstar, rng):
    bad=0; cert=0; sampled=[rng.getrandbits(FIX) for _ in range(SAMPLES)]
    planted_prefix=zstar & ((1<<FIX)-1)
    if planted_prefix not in sampled: sampled[0]=planted_prefix
    for prefix in sampled:
        rows=specialize(polys,prefix)
        _,has_constant=rank(rows,1+FREE+FREE*(FREE-1)//2)
        if has_constant: cert+=1
        else: bad+=1
    return {'family':label,'n':N,'fixed_variables':FIX,'free_variables':FREE,
            'gamma':FREE/N,'sampled_prefixes':SAMPLES,
            'degree2_certificate_count':cert,'no_degree2_certificate_count':bad,
            'no_certificate_fraction':bad/SAMPLES,
            'planted_prefix_sampled':True,'rng_seed':SEED}


def main():
    rng=random.Random(SEED)
    # Structured candidate-derived system.
    A0,rr,piv,transform=random_full_rank_matrix(rng,N,K)
    A1=[rng.getrandbits(K) for _ in range(N)]
    V=kernel_basis(rr,piv,K)
    bstar=rng.getrandbits(K)
    y=direct_output(A0,A1,bstar,N,K)
    y0,y1=vec_to_bits(y)
    _,candidate=target_polynomials(A0,A1,rr,piv,transform,V,y0,y1,N,K)
    zstar=0
    # Recover coordinates of bstar-b0 in V basis (V basis is from RREF and free coords are direct).
    from multi_target_mq_audit import particular_solution
    b0=particular_solution(rr,piv,transform,y0)
    diff=bstar^b0
    free_cols=[j for j in range(K) if j not in set(piv)]
    for a,col in enumerate(free_cols):
        if (diff>>col)&1: zstar |= 1<<a
    assert all(evaluate_poly(candidate[i],zstar)==0 for i in range(N))
    cand=sample_one('structured_A0_A1_reduced',candidate,zstar,rng)

    control,zs=random_control(rng)
    ctrl=sample_one('uniform_random_planted_MQ_control',control,zs,rng)
    rows=[cand,ctrl]
    with (OUT/'strong_semireg_prefix_sample.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)
    print(rows)

if __name__=='__main__':main()
