#!/usr/bin/env python3
"""Measure common radicals of low-rank equation bases for ell=2 inversion MQ.

A0 is uniform full-rank n x 2n over F2; C=row(A0), V basis ker(A0).
For c in C, polar form P_c = V^T diag(c) V (alternating).
We find low-weight independent codewords and inspect common radicals of prefixes.
This is a structural preprocessing diagnostic, not an inversion algorithm.
"""
import csv, random
from pathlib import Path
import numpy as np

OUT=Path('/mnt/data/step4_mod4_lowrank_basis_radical_audit.csv')
SUM=Path('/mnt/data/step4_mod4_lowrank_basis_radical_summary.csv')

def rref_null(A):
    M=(np.asarray(A,dtype=np.uint8)&1).copy(); m,k=M.shape; piv=[]; r=0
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
        for i,pcol in enumerate(piv): V[pcol,j]=M[i,c]
    return V,len(piv)

def rank_rows(rows):
    piv={}
    for x in rows:
        while x:
            p=x.bit_length()-1
            if p in piv: x^=piv[p]
            else: piv[p]=x; break
    return len(piv)

def intvec(x,k): return np.array([(x>>i)&1 for i in range(k)],dtype=np.uint8)

def form_rows(c,V):
    d=V.shape[1]; rows=[0]*d
    # off-diagonal coefficients of V^T diag(c) V; diagonal is zero since c in row(A0), A0V=0.
    for a in range(d):
      for b in range(a+1,d):
        z=0
        for j in range(len(c)): z ^= int(c[j]&V[j,a]&V[j,b])
        if z: rows[a]|=1<<b; rows[b]|=1<<a
    return rows

def vecint(a):
    out=0
    for i,v in enumerate(a):
        if v: out |=1<<i
    return out

def lowweight_basis(A0,V,frac):
    n,k=A0.shape
    code_rows=[vecint(A0[i]) for i in range(n)]
    cand=[]
    for lam in range(1,1<<n):
        c=0; t=lam
        while t:
            lsb=t&-t; i=lsb.bit_length()-1; c ^= code_rows[i]; t ^= lsb
        w=c.bit_count()
        if w <= int(frac*k): cand.append((w,lam,c))
    cand.sort(key=lambda x:(x[0],x[1]))
    piv={}; basis=[]
    for w,lam,c in cand:
        x=lam
        while x:
            p=x.bit_length()-1
            if p in piv: x ^= piv[p]
            else:
                piv[p]=x; basis.append((w,lam,c)); break
        if len(basis)==n: break
    return basis,len(cand)

def random_basis(A0,rng):
    n,k=A0.shape; code_rows=[vecint(A0[i]) for i in range(n)]
    perms=list(range(n)); rng.shuffle(perms)
    # independent random GL(n,2) row combinations
    lambdas=[]; piv={}
    while len(lambdas)<n:
      lam=rng.randrange(1,1<<n); x=lam
      while x:
        p=x.bit_length()-1
        if p in piv: x^=piv[p]
        else: piv[p]=x; lambdas.append(lam); break
    out=[]
    for lam in lambdas:
      c=0;t=lam
      while t:
        z=t&-t;i=z.bit_length()-1;c^=code_rows[i];t^=z
      out.append((c.bit_count(),lam,c))
    return out

def main():
    rng=random.Random(202612261035)
    configs=[(8,40),(10,30),(12,20),(14,10),(16,5),(18,3)]
    rows=[]; sums=[]
    for n,reps in configs:
      k=2*n; frac=.30
      recs=[]
      for rep in range(reps):
        while True:
          A0=np.array([[rng.randrange(2) for _ in range(k)] for __ in range(n)],dtype=np.uint8)
          V,rr=rref_null(A0)
          if rr==n: break
        low,count=lowweight_basis(A0,V,frac)
        if len(low)<n: continue
        rnd=random_basis(A0,rng)
        for label,basis in [('low_weight_basis',low),('random_basis',rnd)]:
          Ps=[form_rows(intvec(c,k),V) for w,lam,c in basis]
          max_m=min(n,10)
          for m in range(1,max_m+1):
            rr=rank_rows([r for P in Ps[:m] for r in P])
            # stacked row rank gives codimension of common radical
            ranks=[rank_rows(P) for P in Ps[:m]]
            row={'n':n,'k':k,'rep':rep,'basis_type':label,'equations_m':m,
                 'common_radical_dimension':n-rr,'stacked_rank':rr,
                 'max_individual_polar_rank_prefix':max(ranks),
                 'mean_individual_polar_rank_prefix':sum(ranks)/len(ranks),
                 'max_codeword_weight_prefix':max(w for w,lam,c in basis[:m]),
                 'mean_codeword_weight_prefix':sum(w for w,lam,c in basis[:m])/m,
                 'lowweight_codewords_found':count,'lowweight_basis_exists':1}
            rows.append(row); recs.append(row)
        print('done',n,rep,'lowwords',count,'maxw',max(w for w,_,_ in low),'maxrank',max(rank_rows(form_rows(intvec(c,k),V)) for _,_,c in low),flush=True)
      for m in range(1,min(n,10)+1):
        for label in ['low_weight_basis','random_basis']:
          vals=[r for r in recs if r['equations_m']==m and r['basis_type']==label]
          if vals:
            sums.append({'n':n,'k':k,'equations_m':m,'basis_type':label,'matrices':len(vals),
              'mean_common_radical_dimension':sum(r['common_radical_dimension'] for r in vals)/len(vals),
              'median_common_radical_dimension':float(np.median([r['common_radical_dimension'] for r in vals])),
              'mean_max_individual_polar_rank':sum(r['max_individual_polar_rank_prefix'] for r in vals)/len(vals),
              'mean_max_codeword_weight':sum(r['max_codeword_weight_prefix'] for r in vals)/len(vals)})
    for p,data in [(OUT,rows),(SUM,sums)]:
      with p.open('w',newline='') as f:
       w=csv.DictWriter(f,fieldnames=list(data[0].keys()));w.writeheader();w.writerows(data)
    print('wrote',OUT, 'rows',len(rows));print('wrote',SUM,'rows',len(sums))
    for x in sums:
      if x['equations_m'] in [1,2,3,4,8,10]: print(x)
if __name__=='__main__':main()
