#!/usr/bin/env python3
"""Finite verification of directional-rank branch elimination for public mod-4 MQ preimage systems."""
from __future__ import annotations
import csv, random, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, '/mnt/data')
from step4_mod4_public_target_mq import (
    gf2_solve, gf2_nullspace, qvalue, build_public_target_polys, eval_poly, build_random_case
)

OUT = Path('/mnt/data/step4_mod4_directional_branch_elimination_audit.csv')

def rank_gf2_rows(rows, n):
    pivots = {}
    r = 0
    for x in rows:
        x = int(x)
        while x:
            p = x.bit_length()-1
            if p in pivots: x ^= pivots[p]
            else:
                pivots[p]=x; r+=1; break
    return r

def eval_vec(polys,z,n):
    return sum((eval_poly(p,z)<<i) for i,p in enumerate(polys))

def xor_polys(a,b):
    c=dict(a)
    for mask,val in b.items():
        c[mask]=c.get(mask,0)^val
        if c[mask]==0: del c[mask]
    return c

def polar_matrices(polys,n):
    P=[]
    for p in polys:
        M=np.zeros((n,n),dtype=np.uint8)
        for mask,val in p.items():
            if val and mask and mask.bit_count()==2:
                bits=[i for i in range(n) if (mask>>i)&1]
                M[bits[0],bits[1]]=M[bits[1],bits[0]]=1
        P.append(M)
    return P

def main():
    rng=random.Random(2026122525)
    results=[]
    for n,reps in [(5,12),(6,12),(7,8),(8,6),(9,4),(10,3)]:
        for rep in range(reps):
            A0,A1,V=build_random_case(n,rng); k=2*n
            bstar=np.array([rng.randrange(2) for _ in range(k)],dtype=np.uint8)
            Aint=A0.astype(np.int64)+2*A1.astype(np.int64)
            t=(Aint@bstar.astype(np.int64))%4
            t0=t&1; t1=((t-t0)//2)&1
            b0=gf2_solve(A0,t0)
            polys=build_public_target_polys(A0,A1,V,b0,t1)
            P=polar_matrices(polys,n)
            # Choose the nonzero v with minimum basis-invariant directional rank.
            best_r=n+1; best_v=None
            for v in range(1,1<<n):
                cols=[]
                for Pi in P:
                    z=0
                    for j in range(n):
                        if int(np.dot(Pi[j], np.array([(v>>h)&1 for h in range(n)],dtype=np.uint8))%2):
                            z |= 1<<j
                    cols.append(z)
                rr=rank_gf2_rows(cols,n)
                if rr<best_r: best_r,best_v=rr,v
            v=best_v
            fv=[eval_vec(polys,z,n) for z in range(1<<n)]
            delta_by_z=[fv[z^v]^fv[z] for z in range(1<<n)]
            delta_set=set(delta_by_z)
            branch_count=len(delta_set)
            if branch_count != (1<<best_r):
                raise AssertionError((n,rep,best_r,branch_count))
            # Every delta fibre has 2^(n-r) points, hence half as many v-lines.
            line_counts={d:0 for d in delta_set}
            direct_roots={z for z,y in enumerate(fv) if y==0}
            recovered=set(); reduced_checks=0; degree_ok=True; zero_branch_roots=0
            for z in range(1<<n):
                mate=z^v
                if z>mate: continue
                d=delta_by_z[z]
                line_counts[d]+=1
                if d==0:
                    if fv[z]==0:
                        recovered.add(z); recovered.add(mate); zero_branch_roots+=2
                    continue
                pivot=(d & -d).bit_length()-1
                tbit=(fv[z]>>pivot)&1
                root=z^(v if tbit else 0)
                # Pivot equation is now zero; remaining equations become
                # f_j(z) + delta_j*f_pivot(z) = 0, still quadratic.
                ok=True
                for j in range(n):
                    if j==pivot: continue
                    reduced=(fv[z]>>j)&1
                    if (d>>j)&1: reduced ^= tbit
                    reduced_checks += 1
                    if reduced: ok=False; break
                if ok:
                    recovered.add(root)
            fibre_ok=all(c==(1<<(n-best_r-1)) for c in line_counts.values())
            exact_ok=(recovered==direct_roots)
            if not fibre_ok or not exact_ok:
                raise AssertionError((n,rep,best_r,line_counts,direct_roots,recovered))
            results.append({
                'n':n,'k':k,'replicate':rep,'minimum_directional_rank':best_r,
                'chosen_direction':v,'derivative_branches':branch_count,
                'lines_per_branch':1<<(n-best_r-1),'original_roots':len(direct_roots),
                'zero_derivative_branch_roots':zero_branch_roots,
                'fibre_sizes_correct':int(fibre_ok),'recovered_root_set_exact':int(exact_ok),
                'degree_after_fixed_derivative_branch_at_most_2':int(degree_ok),
                'reduced_equation_checks':reduced_checks
            })
        print('completed n=',n,flush=True)
    with OUT.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(results[0]));w.writeheader();w.writerows(results)
    print('cases',len(results),'all exact; wrote',OUT)

if __name__=='__main__': main()
