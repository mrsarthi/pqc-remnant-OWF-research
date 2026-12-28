#!/usr/bin/env python3
"""Exact augmented-state any-preimage attack for the L1 x L2 hybrid toy model."""
from collections import defaultdict
import numpy as np

def rank(A):
    M=A.copy().astype(np.uint8); m,n=M.shape; r=0
    for c in range(n):
        p=next((i for i in range(r,m) if M[i,c]),None)
        if p is None: continue
        M[[r,p]]=M[[p,r]]
        for i in range(m):
            if i!=r and M[i,c]: M[i]^=M[r]
        r+=1
        if r==m: break
    return r

def fullrank(m,n,rng):
    while True:
        A=rng.integers(0,2,(m,n),dtype=np.uint8)
        if rank(A)==m: return A

def H(A,x,n,ell):
    z=(A.dot(np.asarray(x,dtype=int)))%(1<<ell)
    return tuple(bit for v in z for bit in ((int(v)>>j)&1 for j in range(ell)))

def run(k=10,ell=2,b=1,T=8,seed=20261228):
    n=k//ell; rng=np.random.default_rng(seed)
    A0=fullrank(n,k,rng)
    Bs=[rng.integers(0,2,(n,k),dtype=np.uint8) for _ in range(b)]
    def Aof(s):
        A=A0.copy()
        for j in range(b):
            if (s>>j)&1: A^=Bs[j]
        return A
    x0=int(rng.integers(0,1<<k)); s=0
    deltas=[int(rng.integers(0,1<<b)) for _ in range(T)]
    x=x0
    for d in deltas:
        s^=d
        z=H(Aof(s),[(x>>i)&1 for i in range(k)],n,ell)
        x=sum(v<<i for i,v in enumerate(z))
    target=x
    pred={}
    for ns in range(1<<b):
        mp=defaultdict(list); A=Aof(ns)
        for px in range(1<<k):
            z=H(A,[(px>>i)&1 for i in range(k)],n,ell)
            nx=sum(v<<i for i,v in enumerate(z)); mp[nx].append(px)
        pred[ns]=mp
    cur={(target,ns) for ns in range(1<<b)}; counts=[]
    for _ in range(T):
        nxt=set()
        for nx,ns in cur:
            for ps in range(1<<b):
                for px in pred[ns].get(nx,()):
                    nxt.add((px,ps))
        cur=nxt; counts.append(len(cur))
    return {"k":k,"b":b,"T":T,"augmented_space":1<<(k+b),
            "backward_counts":counts,"challenge_recovered":(x0,0) in cur}

if __name__=="__main__":
    for b in (1,2,3):
        for T in (2,4,8,12):
            print(run(b=b,T=T,seed=20261228+b*100+T))
