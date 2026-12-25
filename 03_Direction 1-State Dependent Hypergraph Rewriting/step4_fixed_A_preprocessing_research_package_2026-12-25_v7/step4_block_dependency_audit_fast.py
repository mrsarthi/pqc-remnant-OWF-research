#!/usr/bin/env python3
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
        yr=(acc & mask).astype(np.uint64)
        out |= yr << (r*ell)
    return out

def dep_stats(ft,k):
    N=len(ft); counts=np.zeros((k,k),dtype=np.uint8)
    # For each input coordinate, test every pair with its bit 0 against bit 1.
    base=np.arange(N,dtype=np.uint64)
    for i in range(k):
        flip=1<<i
        x=base[(base & flip)==0].astype(np.int64)
        dif=(ft[x] ^ ft[x|flip])
        # For each output bit, at least one pair differs.
        for o in range(k):
            counts[o,i]=np.any((dif>>o)&1)
    return counts

def iterates(f,max_t):
    cur=np.arange(len(f),dtype=np.int64)
    for _ in range(max_t):
        cur=f[cur]
        yield cur.copy()

def main():
    p=argparse.ArgumentParser();p.add_argument('--n',type=int,default=2);p.add_argument('--ell',type=int,default=8)
    p.add_argument('--matrices',type=int,default=8);p.add_argument('--max-t',type=int,default=5)
    p.add_argument('--seed',type=int,default=20261225);p.add_argument('--out',default='/mnt/data/step4_block_dependency_k16.csv');a=p.parse_args()
    n,ell=a.n,a.ell;k=n*ell;N=1<<k;q=1<<ell
    if k>20:raise SystemExit('k<=20')
    rng=random.Random(a.seed); rows=[]
    for c in range(a.matrices):
        A=[[rng.randrange(q) for _ in range(k)] for _ in range(n)]
        f=build_map(n,ell,A)
        for t,ft in enumerate(iterates(f,a.max_t),1):
            d=dep_stats(ft,k); density=float(d.mean())
            rows.append(dict(map_type='candidate',case=c,n=n,ell=ell,k=k,T=t,density=density,
                             full_out=int(np.all(d,axis=1).sum()),zero_out=int(np.logical_not(d.any(axis=1)).sum()),
                             full_in=int(np.all(d,axis=0).sum()),zero_in=int(np.logical_not(d.any(axis=0)).sum())))
        grng=random.Random(a.seed+1000003*(c+1))
        g=np.fromiter((grng.randrange(N) for _ in range(N)),dtype=np.int64,count=N);g[0]=0
        for t,gt in enumerate(iterates(g,a.max_t),1):
            d=dep_stats(gt,k); density=float(d.mean())
            rows.append(dict(map_type='random_fixed_zero',case=c,n=n,ell=ell,k=k,T=t,density=density,
                             full_out=int(np.all(d,axis=1).sum()),zero_out=int(np.logical_not(d.any(axis=1)).sum()),
                             full_in=int(np.all(d,axis=0).sum()),zero_in=int(np.logical_not(d.any(axis=0)).sum())))
    with open(a.out,'w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    for typ in ('candidate','random_fixed_zero'):
        print(typ)
        for t in range(1,a.max_t+1):
            rr=[r for r in rows if r['map_type']==typ and r['T']==t]
            print(f"T={t}: density={statistics.mean(r['density'] for r in rr):.5f} +/- {statistics.pstdev(r['density'] for r in rr):.5f}; fully-dependent output bits={statistics.mean(r['full_out'] for r in rr):.2f}/{k}")
    print('wrote',a.out)
if __name__=='__main__':main()
