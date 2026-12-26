#!/usr/bin/env python3
"""Test whether the y0-dependent linear MQ correction can be removed
by changing the linear section R -> R + V S.

For each random full-row-rank A0 (n x 2n), let K=ker(A0), V a basis,
and P_i the polar matrix of Q_i(b)=sum_{j<l in supp(row_i)} b_j b_l.
Define W = {u : V^T P_i u = 0 for all i}. A right-inverse section
R' with V^T P_i R'=0 for every i exists iff A0(W)=F2^n.
This is basis-independent and can be checked by linear algebra.
"""
import csv, json, random
from pathlib import Path
OUT=Path(__file__).resolve().parent


def rref(rows, k):
    a=list(rows); piv=[]; r=0
    for c in range(k):
        p=next((i for i in range(r,len(a)) if (a[i]>>c)&1),None)
        if p is None: continue
        a[r],a[p]=a[p],a[r]
        for i in range(len(a)):
            if i!=r and ((a[i]>>c)&1): a[i]^=a[r]
        piv.append(c); r+=1
        if r==len(a): break
    return a[:r],piv


def rank(rows,k): return len(rref(rows,k)[1])


def nullspace(rows,k):
    rr,piv=rref(rows,k); free=[j for j in range(k) if j not in set(piv)]
    out=[]
    for f in free:
        v=1<<f
        for i,p in enumerate(piv):
            if (rr[i]>>f)&1: v|=1<<p
        out.append(v)
    return out


def rand_full(rng,n,k):
    while True:
        A=[rng.getrandbits(k) for _ in range(n)]
        if rank(A,k)==n: return A


def dot(a,b): return (a&b).bit_count()&1


def p_times_v(rowmask,v,k):
    parity=(rowmask&v).bit_count()&1
    out=0
    if parity:
        # all support bits then xor v restricted to support
        out=rowmask ^ (rowmask & v)
    else:
        out=rowmask & v
    return out


def section_right_inverse(A, n, k):
    # RREF carries row transformation so solve each A x = e_i.
    rr,piv=rref(A,k)
    trans=[]
    # Build row transform separately by augmenting identity.
    rows=list(A); T=[1<<i for i in range(n)]; r=0
    for c in range(k):
        p=next((i for i in range(r,n) if (rows[i]>>c)&1),None)
        if p is None: continue
        rows[r],rows[p]=rows[p],rows[r]; T[r],T[p]=T[p],T[r]
        for i in range(n):
            if i!=r and ((rows[i]>>c)&1): rows[i]^=rows[r]; T[i]^=T[r]
        r+=1
        if r==n: break
    Rcols=[]
    for t in range(n):
        rhs=sum((((T[i]>>t)&1)<<i) for i in range(n))
        x=0
        for i,pcol in enumerate(piv):
            if (rhs>>i)&1: x|=1<<pcol
        Rcols.append(x)
    return Rcols


def main():
    rng=random.Random(20261225)
    rows=[]
    configs=[(4,100),(6,100),(8,80),(10,50),(12,30),(16,12),(24,10),(32,8),(48,4),(64,2)]
    for n,trials in configs:
        k=2*n; r=k-n; trial_rank=[]; w_dims=[]; image_ranks=[]; exists=0; connected=0; 
        for _ in range(trials):
            A=rand_full(rng,n,k)
            K=nullspace(A,k)
            assert len(K)==r
            constraints=[]
            for ai in A:
                for v in K:
                    constraints.append(p_times_v(ai,v,k))
            W=nullspace(constraints,k)
            # A0(W) image is spanned by these n-bit vectors.
            images=[]
            for w in W:
                im=sum((dot(ai,w)<<i) for i,ai in enumerate(A))
                images.append(im)
            imrank=rank(images,n)
            w_dims.append(len(W)); image_ranks.append(imrank)
            if len(W)==1: connected+=1
            if imrank==n: exists+=1
            Rcols=section_right_inverse(A,n,k)
            # canonical correction map: each row corresponds to (i, v_a), entries over y0 basis t.
            Lrows=[]
            for ai in A:
                for v in K:
                    row=0
                    for t,rt in enumerate(Rcols):
                        if dot(p_times_v(ai,v,k),rt): row|=1<<t
                    Lrows.append(row)
            trial_rank.append(rank(Lrows,n))
        rows.append({
            'n':n,'k':k,'trials':trials,'canonical_linear_correction_rank_mean':sum(trial_rank)/trials,
            'canonical_linear_correction_rank_min':min(trial_rank),
            'common_orthogonal_complement_dimension_mean':sum(w_dims)/trials,
            'connected_matroid_count_Wdim1':connected,
            'connected_matroid_fraction_Wdim1':connected/trials,
            'rank_A0_on_common_complement_mean':sum(image_ranks)/trials,
            'section_with_zero_y0_linear_correction_count':exists,
            'section_zero_correction_fraction':exists/trials,
            'rng_seed':20261225,
        })
    with (OUT/'section_choice_rank_audit.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    (OUT/'section_choice_rank_audit.json').write_text(json.dumps(rows,indent=2))
    print(json.dumps(rows,indent=2))

if __name__=='__main__':main()
