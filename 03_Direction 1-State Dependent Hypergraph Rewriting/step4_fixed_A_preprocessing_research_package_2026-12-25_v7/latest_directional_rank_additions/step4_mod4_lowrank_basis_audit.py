#!/usr/bin/env python3
"""Check whether low-weight row codewords yield a full low-rank MQ equation basis.

For A0 in F2^{n x 2n}, V spans ker A0. Quadratic polar matrices are
P_i = V^T diag(A0[i,:]) V and P_lambda=sum lambda_i P_i.
We select low-weight codewords c=lambda^T A0, greedily obtain a basis of
lambda-space, and measure ranks of the corresponding P_lambda. We also
compute the common radical of all P_i (the variables appearing only linearly
in every equation, if any).
"""
import csv, random
import numpy as np
from pathlib import Path
OUT='/mnt/data/step4_mod4_lowrank_basis_audit.csv'

def nullspace(A):
    M=(np.asarray(A,dtype=np.uint8)&1).copy();m,k=M.shape;piv=[];r=0
    for c in range(k):
        p=next((i for i in range(r,m) if M[i,c]),None)
        if p is None:continue
        M[[r,p]]=M[[p,r]]
        for i in range(m):
            if i!=r and M[i,c]:M[i]^=M[r]
        piv.append(c);r+=1
        if r==m:break
    free=[c for c in range(k) if c not in piv]
    V=np.zeros((k,len(free)),dtype=np.uint8)
    for j,c in enumerate(free):
        V[c,j]=1
        for i,p in enumerate(piv):V[p,j]=M[i,c]
    return V,r

def rank_rows(rows):
    piv={}
    for x in rows:
        while x:
            p=x.bit_length()-1
            if p in piv:x^=piv[p]
            else:piv[p]=x;break
    return len(piv),piv

def matrix_rows(c,V):
    n=V.shape[1];rows=[0]*n
    for a in range(n):
        for b in range(a+1,n):
            bit=0
            for j in range(len(c)):
                bit ^= int(c[j]&V[j,a]&V[j,b])
            if bit:rows[a]|=1<<b;rows[b]|=1<<a
    return rows

def int_to_vec(x,n):return np.array([(x>>i)&1 for i in range(n)],dtype=np.uint8)
def main():
    rng=random.Random(202612251237)
    configs=[(8,20),(10,15),(12,10),(14,5),(16,3),(18,1)]
    out=[]
    for n,reps in configs:
      k=2*n
      for rep in range(reps):
        while True:
          A0=np.array([[rng.randrange(2) for _ in range(k)] for __ in range(n)],dtype=np.uint8)
          V,rr=nullspace(A0)
          if rr==n:break
        rowints=[]
        Pi=[]
        for i in range(n):
          ci=sum(int(A0[i,j])<<j for j in range(k));rowints.append(ci)
          Pi.append(matrix_rows(A0[i],V))
        # common radical = kernel of all P_i
        stacked=[row for P in Pi for row in P]
        cr,piv=rank_rows(stacked)
        common_radical=n-cr
        # enumerate all lambda, retain low-weight sets, and find greedy basis
        lambdas=[]
        prev=0; curc=0; bestw=k+1; bestr=n+1
        for t in range(1,1<<n):
          lam=t^(t>>1); diff=lam^prev; idx=(diff&-diff).bit_length()-1
          curc^=rowints[idx]
          w=curc.bit_count()
          lambdas.append((w,lam))
          prev=lam
          if w<bestw:bestw=w
        for frac in [0.30,0.35,0.40]:
          threshold=int(frac*k)
          selected=sorted((w,l) for w,l in lambdas if w<=threshold)
          basis=[]; lpiv={}
          for w,lam in selected:
            x=lam
            while x:
              p=x.bit_length()-1
              if p in lpiv:x^=lpiv[p]
              else:
                lpiv[p]=x;basis.append((w,lam));break
            if len(basis)==n:break
          if len(basis)==n:
            branks=[]; bweights=[]
            for w,lam in basis:
              c=0
              for i in range(n):
                if (lam>>i)&1:c^=rowints[i]
              P=matrix_rows(int_to_vec(c,k),V)
              branks.append(rank_rows(P)[0]);bweights.append(w)
            maxrank=max(branks); meanrank=sum(branks)/n
          else:
            branks=[];bweights=[];maxrank=None;meanrank=None
          out.append({'n':n,'k':k,'rep':rep,'weight_fraction':frac,'weight_threshold':threshold,
             'num_low_weight_codewords':len(selected),'low_weight_lambda_span_rank':len(basis),
             'full_basis_found':int(len(basis)==n),'basis_max_polar_rank':maxrank,
             'basis_mean_polar_rank':meanrank,'basis_max_codeword_weight':max(bweights) if bweights else None,
             'basis_mean_codeword_weight':sum(bweights)/len(bweights) if bweights else None,
             'common_radical_dimension_all_equations':common_radical,
             'minimum_codeword_weight':bestw})
        print('done',n,rep,'dmin',bestw,'radical',common_radical,flush=True)
    with open(OUT,'w',newline='') as f:
      w=csv.DictWriter(f,fieldnames=list(out[0].keys()));w.writeheader();w.writerows(out)
    print('wrote',OUT,'rows',len(out))
if __name__=='__main__':main()
