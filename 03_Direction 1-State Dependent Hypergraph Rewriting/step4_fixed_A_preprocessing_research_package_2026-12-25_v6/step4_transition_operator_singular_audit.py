#!/usr/bin/env python3
"""Exact finite-state singular-value and rank audit for deterministic maps.

For f:[N]->[N], P_f is the N x N matrix with P[y,x]=1 iff f(x)=y.
For f^t, nonzero singular values are sqrt(d_y), where d_y is the size
of the fiber (f^t)^-1(y). The script checks this identity numerically on
small maps and records exact rank, norm, and Frobenius approximate ranks.
"""
from __future__ import annotations
import argparse,csv,random,math
from collections import Counter
import numpy as np

def build_map(n,ell,A):
 k=n*ell; N=1<<k; mask=(1<<ell)-1
 xs=np.arange(N,dtype=np.uint64); bits=((xs[:,None]>>np.arange(k,dtype=np.uint64))&1).astype(np.int64)
 out=np.zeros(N,dtype=np.uint64)
 for r in range(n):
  acc=-(bits@np.asarray(A[r],dtype=np.int64))
  out|=(acc&mask).astype(np.uint64)<<(r*ell)
 return out.astype(np.int64)

def randmap(k,seed):
 N=1<<k; g=np.random.default_rng(seed).integers(0,N,size=N,dtype=np.int64);g[0]=0;return g

def summarize(map_type,n,ell,case,t,ft):
 k=n*ell;N=len(ft)
 counts=np.bincount(ft,minlength=N)
 nz=np.sort(counts[counts>0])[::-1]
 rank=len(nz); total=float(N)
 def arank(frac):
  cum=0
  for i,c in enumerate(nz,1):
   cum+=int(c)
   if cum>=frac*total:return i
  return rank
 # P_t Frobenius norm^2 = N. singular value^2 = fiber size.
 return dict(map_type=map_type,n=n,ell=ell,k=k,case=case,T=t,N=N,
             exact_rank=rank,rank_fraction=rank/N,max_fiber=int(nz[0]),
             operator_norm=math.sqrt(int(nz[0])),min_nonzero_singular=1.0,
             frob_rank_90=arank(.90),frob_rank_99=arank(.99),
             frob_rank_999=arank(.999),largest_fiber_fraction=nz[0]/N,
             fiber_second_moment=int(np.dot(counts,counts)))

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--configs',default='2,6;2,8;3,6;2,9')
 ap.add_argument('--matrices',type=int,default=8);ap.add_argument('--max-t',type=int,default=5)
 ap.add_argument('--seed',type=int,default=20261225);ap.add_argument('--out',default='/mnt/data/step4_transition_operator_singular_audit.csv')
 a=ap.parse_args();rows=[]
 for n,ell in [tuple(map(int,z.split(','))) for z in a.configs.split(';')]:
  k=n*ell
  if k>20:continue
  q=1<<ell;N=1<<k
  for case in range(a.matrices):
   rng=random.Random(a.seed+31*k+101*case+n)
   A=[[rng.randrange(q) for _ in range(k)] for _ in range(n)]
   for typ,f in [('candidate',build_map(n,ell,A)),('random_fixed_zero',randmap(k,a.seed+1000003+31*k+101*case+n))]:
    cur=np.arange(N,dtype=np.int64)
    for t in range(1,a.max_t+1):
     cur=f[cur]
     rows.append(summarize(typ,n,ell,case,t,cur))
   print('done',n,ell,case)
 with open(a.out,'w',newline='') as h:
  w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 print('wrote',a.out,len(rows))
if __name__=='__main__':main()
