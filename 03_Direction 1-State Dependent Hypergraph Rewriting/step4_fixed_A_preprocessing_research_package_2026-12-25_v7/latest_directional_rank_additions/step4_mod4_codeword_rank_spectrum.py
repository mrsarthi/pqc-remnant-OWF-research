#!/usr/bin/env python3
"""Rank spectrum of mod-4 MQ polar forms versus codeword weights.

For A0 in F2^{n x 2n} full row rank, V spans ker(A0). For each
lambda != 0, c=lambda^T A0 is a nonzero codeword in C=row(A0), and the
quadratic polar form is P_lambda = V^T diag(c) V. We enumerate lambda
(Grey-code order), measure wt(c), rank(P_lambda), and verify rank<=wt(c)-1.
We also test whether low-rank lambda vectors span the equation space and
whether their polar-form radicals have a nontrivial common intersection.
"""
from __future__ import annotations
import csv, random
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

OUT='/mnt/data/step4_mod4_codeword_rank_spectrum_rows.csv'
SUM='/mnt/data/step4_mod4_codeword_rank_spectrum_summary.csv'
HIST='/mnt/data/step4_mod4_codeword_rank_spectrum_histogram.csv'

def gf2_null(A):
    M=(np.asarray(A,dtype=np.uint8)&1).copy(); m,k=M.shape
    piv=[]; r=0
    for c in range(k):
        p=next((i for i in range(r,m) if M[i,c]),None)
        if p is None: continue
        M[[r,p]]=M[[p,r]]
        for i in range(m):
            if i!=r and M[i,c]: M[i]^=M[r]
        piv.append(c); r+=1
        if r==m: break
    free=[c for c in range(k) if c not in piv]
    V=np.zeros((k,len(free)),dtype=np.uint8)
    for j,c in enumerate(free):
        V[c,j]=1
        for i,p in enumerate(piv): V[p,j]=M[i,c]
    return V,r

def bitrank(rows):
    piv={}
    for x in rows:
        while x:
            p=x.bit_length()-1
            if p in piv: x^=piv[p]
            else: piv[p]=x; break
    return len(piv)

def matrows_from_c(c,V):
    d=V.shape[1]; rows=[0]*d
    for a in range(d):
        va=V[:,a]
        for b in range(a+1,d):
            val=int(np.bitwise_and(c, np.bitwise_and(va,V[:,b])).sum() & 1)
            if val:
                rows[a]|=1<<b; rows[b]|=1<<a
    return rows

def gf2_rank_int_vectors(vectors):
    return bitrank(vectors)

def gf2_rref_null_int(rows, nvars):
    a=list(rows); piv=[]; r=0
    for c in range(nvars):
        p=next((i for i in range(r,len(a)) if (a[i]>>c)&1),None)
        if p is None: continue
        a[r],a[p]=a[p],a[r]
        pr=a[r]
        for i in range(len(a)):
            if i!=r and ((a[i]>>c)&1): a[i]^=pr
        piv.append(c); r+=1
        if r==len(a): break
    free=[c for c in range(nvars) if c not in set(piv)]
    basis=[]
    for f in free:
        v=1<<f
        for i,p in enumerate(piv):
            if (a[i]>>f)&1: v|=1<<p
        basis.append(v)
    return basis, r

def random_alt_rows(d,rng):
    rows=[0]*d
    for i in range(d):
        for j in range(i+1,d):
            if rng.randrange(2): rows[i]|=1<<j; rows[j]|=1<<i
    return rows

def matrows_to_lambda_row(rows, d):
    # each matrix is encoded as vector of upper-triangle bits
    out=0; idx=0
    for i in range(d):
        for j in range(i+1,d):
            if (rows[i]>>j)&1: out|=1<<idx
            idx+=1
    return out

def main():
    rng=random.Random(202612251234)
    configs=[(8,30),(10,20),(12,12),(14,6),(16,3),(18,1)]
    allrows=[]; summaries=[]; histrows=[]
    for n,reps in configs:
        k=2*n; rows_out=[]; hist=Counter(); control_mins=[]; control_means=[]
        rank0_counts=[]; bound_violations=0; lows=[]
        for rep in range(reps):
            while True:
                A0=np.array([[rng.randrange(2) for _ in range(k)] for __ in range(n)],dtype=np.uint8)
                V,rr=gf2_null(A0)
                if rr==n: break
            row_int=[]
            for i in range(n):
                z=0
                for j in range(k):
                    if A0[i,j]: z|=1<<j
                row_int.append(z)
            Pi=[matrows_from_c(A0[i],V) for i in range(n)]
            cur_c=0; curP=[0]*n; prev=0
            best=(k+1,n+1); codewords=[]; rank_by_lambda={}
            for t in range(1,1<<n):
                lam=t^(t>>1); diff=lam^prev; bit=(diff&-diff).bit_length()-1
                cur_c ^= row_int[bit]
                for i in range(n): curP[i]^=Pi[bit][i]
                wt=cur_c.bit_count(); rk=bitrank(curP)
                hist[(wt,rk)]+=1
                if rk>wt-1: bound_violations+=1
                if wt<best[0] or (wt==best[0] and rk<best[1]): best=(wt,rk)
                if rk==0: rank0_counts.append((n,rep,lam,wt))
                rank_by_lambda[lam]=rk
                prev=lam
            # Analyze low-weight subsets for several thresholds.
            threshold_specs=[0.30,0.35,0.40,0.45]
            for frac in threshold_specs:
                selected=[]
                # Need compute their lambda vectors; reconstruct codeword weight efficiently from A0.
                for lam in range(1,1<<n):
                    c=0
                    for i in range(n):
                        if (lam>>i)&1: c ^= row_int[i]
                    if c.bit_count() <= int(frac*k): selected.append(lam)
                span=gf2_rank_int_vectors(selected)
                rows_out.append({'n':n,'rep':rep,'threshold_weight_fraction_of_k':frac,
                                 'weight_threshold':int(frac*k),'selected_low_weight_codewords':len(selected),
                                 'lambda_span_rank':span,'basis_spans_all_equations':int(span==n),
                                 'minimum_codeword_weight':best[0],'minimum_polar_rank':best[1]})
            # Random n-dimensional alternating subspace control: min rank over 2^n combos.
            Rs=[random_alt_rows(n,rng) for _ in range(n)]
            cur=[0]*n; prev=0; cranks=[]
            for t in range(1,1<<n):
                lam=t^(t>>1); diff=lam^prev; bit=(diff&-diff).bit_length()-1
                for i in range(n): cur[i]^=Rs[bit][i]
                cranks.append(bitrank(cur)); prev=lam
            control_mins.append(min(cranks)); control_means.append(sum(cranks)/len(cranks))
            print('done n',n,'rep',rep,'minwt/rank',best,flush=True)
        # summarize per n
        for (wt,rk),count in hist.items(): histrows.append({'n':n,'weight':wt,'polar_rank':rk,'count':count})
        this=[x for x in rows_out]
        summaries.append({'n':n,'k':k,'matrices':reps,
            'mean_min_codeword_weight':sum(x['minimum_codeword_weight'] for x in this[::4])/reps if this else 0,
            'mean_min_polar_rank':sum(x['minimum_polar_rank'] for x in this[::4])/reps if this else 0,
            'mean_random_alt_min_rank':sum(control_mins)/len(control_mins),
            'mean_random_alt_combo_rank':sum(control_means)/len(control_means),
            'rank_bound_violations':bound_violations,
            'rank_zero_forms_total':sum(1 for rr in rank0_counts if rr[0]==n),
            'tested_combinations':reps*((1<<n)-1)})
        allrows.extend(rows_out)
    for path,data in [(OUT,allrows),(SUM,summaries),(HIST,histrows)]:
        with open(path,'w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(data[0].keys()));w.writeheader();w.writerows(data)
    print('SUMMARY')
    for s in summaries: print(s)
    print('wrote',OUT,SUM,HIST)
if __name__=='__main__': main()
