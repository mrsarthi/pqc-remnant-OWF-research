#!/usr/bin/env python3
"""Audit Walsh-basis sparsity and hypercube-shift displacement rank.

For each small exact map f, build the iterates f^T.
Walsh basis: calculate H P_{f^T} H, where H is normalized Walsh-Hadamard.
Rows are spectra of the Boolean characters (-1)^{u dot f^T(x)}.
Record nonzero fraction per row and global matrix density.

Displacement: for each input-bit flip permutation S_i, compute over GF(2)
rank(P S_i + S_i P), where P[y,x]=1[y=f^T(x)]. This is a chosen
hypercube-translation displacement-rank diagnostic, not a general lower bound.
"""
from __future__ import annotations
import argparse,csv,random,statistics
import numpy as np

def build_map(n,ell,A):
 k=n*ell;N=1<<k;mask=(1<<ell)-1;xs=np.arange(N,dtype=np.uint64);out=np.zeros(N,dtype=np.uint64)
 for r in range(n):
  acc=np.zeros(N,dtype=np.int64)
  for j,a in enumerate(A[r]):
   if a:acc-=(((xs>>j)&1).astype(np.int64)*int(a))
  out|=(acc&mask).astype(np.uint64)<<(r*ell)
 return out.astype(np.int64)

def random_map(k,seed):
 N=1<<k;rng=np.random.default_rng(seed);g=rng.integers(0,N,size=N,dtype=np.int64);g[0]=0;return g

def gf2_rank_rows(rows):
 basis={}
 for x in rows:
  v=int(x)
  while v:
   p=v.bit_length()-1
   if p in basis:v^=basis[p]
   else:basis[p]=v;break
 return len(basis)

def commutator_rank(ft,bit):
 N=len(ft);mask=1<<bit;rows=[0]*N
 xs=np.arange(N,dtype=np.int64)
 y1=ft[xs^mask];y2=ft^mask
 for x,(a,b) in enumerate(zip(y1,y2)):
  if a!=b:
   z=1<<x;rows[int(a)]^=z;rows[int(b)]^=z
 return gf2_rank_rows(rows)

def walsh_stats(ft,k):
 N=len(ft);parity=np.zeros(N,dtype=np.uint8)
 for x in range(1,N):parity[x]=parity[x>>1]^(x&1)
 arr=np.empty((N,N),dtype=np.int32)
 for u in range(N):
  arr[u,:]=1-2*parity[np.bitwise_and(ft,u)]
 step=1
 for _ in range(k):
  v=arr.reshape(N,N//(2*step),2,step)
  a=v[:,:,0,:].copy();b=v[:,:,1,:].copy()
  v[:,:,0,:]=a+b;v[:,:,1,:]=a-b
  step*=2
 row_nz=np.count_nonzero(arr,axis=1)
 return dict(total_nonzero=int(np.count_nonzero(arr)),density=float(np.count_nonzero(arr)/(N*N)),
             row_nz_mean=float(row_nz.mean()),row_nz_median=float(np.median(row_nz)),
             row_nz_p90=float(np.quantile(row_nz,.9)),row_nz_max=int(row_nz.max()),
             rows_le_1pct=int(np.count_nonzero(row_nz<=.01*N)),rows_le_10pct=int(np.count_nonzero(row_nz<=.1*N)))

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--configs',default='2,5;2,6')
 ap.add_argument('--matrices',type=int,default=3);ap.add_argument('--max-t',type=int,default=3)
 ap.add_argument('--seed',type=int,default=20261225);ap.add_argument('--out',default='/mnt/data/step4_walsh_and_displacement_rank_audit.csv')
 a=ap.parse_args();rows=[]
 for n,ell in [tuple(map(int,z.split(','))) for z in a.configs.split(';')]:
  k=n*ell
  if k>12:continue
  q=1<<ell;N=1<<k
  for case in range(a.matrices):
   rng=random.Random(a.seed+91*k+case*101+n)
   A=[[rng.randrange(q) for _ in range(k)] for _ in range(n)]
   maps=[('candidate',build_map(n,ell,A)),('random_fixed_zero',random_map(k,a.seed+777777+91*k+case*101+n))]
   for typ,f in maps:
    cur=np.arange(N,dtype=np.int64)
    for t in range(1,a.max_t+1):
     cur=f[cur]
     ws=walsh_stats(cur,k)
     comm=[commutator_rank(cur,i) for i in range(k)]
     rows.append(dict(map_type=typ,n=n,ell=ell,k=k,case=case,T=t,
       walsh_density=ws['density'],walsh_row_nz_mean=ws['row_nz_mean'],walsh_row_nz_median=ws['row_nz_median'],
       walsh_row_nz_p90=ws['row_nz_p90'],walsh_row_nz_max=ws['row_nz_max'],
       walsh_rows_le_1pct=ws['rows_le_1pct'],walsh_rows_le_10pct=ws['rows_le_10pct'],
       comm_rank_mean=float(statistics.mean(comm)),comm_rank_min=min(comm),comm_rank_max=max(comm),
       comm_rank_fraction_mean=float(statistics.mean(comm)/N)))
     print(typ,'k',k,'case',case,'T',t,'Walsh density',round(ws['density'],4),'commutator mean rank',round(statistics.mean(comm),1),'/',N)
 with open(a.out,'w',newline='') as h:
  w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 print('wrote',a.out,len(rows))
if __name__=='__main__':main()
