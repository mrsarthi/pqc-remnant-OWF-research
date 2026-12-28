#!/usr/bin/env python3
"""Section 65 corrected randomized low-weight-basis hybrid audit."""
import math, numpy as np

def rref(A):
    A=A.copy().astype(np.uint8); m,n=A.shape; piv=[]; r=0
    for c in range(n):
        z=np.flatnonzero(A[r:,c])
        if len(z)==0: continue
        p=r+int(z[0]); A[[r,p]]=A[[p,r]]
        for i in range(m):
            if i!=r and A[i,c]: A[i]^=A[r]
        piv.append(c); r+=1
        if r==m: break
    return A,piv

def rank(A): return len(rref(A)[1])

def nullspace(A):
    R,p=rref(A); n=A.shape[1]; free=[j for j in range(n) if j not in p]
    cols=[]
    for f in free:
        v=np.zeros(n,dtype=np.uint8); v[f]=1
        for i,c in enumerate(p): v[c]=R[i,f]
        cols.append(v)
    return np.column_stack(cols) if cols else np.zeros((n,0),dtype=np.uint8)

def fullrank(m,n,rng):
    while True:
        A=rng.integers(0,2,(m,n),dtype=np.uint8)
        if rank(A)==m:return A

def codewords(H):
    n,k=H.shape; out=np.empty((1<<n,k),dtype=np.uint8)
    cur=np.zeros(k,dtype=np.uint8); prev=0; out[0]=cur
    for mask in range(1,1<<n):
        g=mask^(mask>>1); bit=(g^prev).bit_length()-1
        cur^=H[bit]; out[mask]=cur; prev=g
    return out

def polar(V,c): return (V.T@(c[:,None]*V))%2

def random_alt(d,r,rng):
    P=np.zeros((d,d),dtype=np.uint8); r-=r%2
    for i in range(0,r,2): P[i,i+1]=P[i+1,i]=1
    while True:
        T=fullrank(d,d,rng); Q=(T.T@P@T)%2
        if rank(Q)==r:return Q

def complement(R):
    d=R.shape[0]; cur=R.copy(); rr=rank(cur); cols=[]
    for j in range(d):
        e=np.eye(d,dtype=np.uint8)[:,j]; new=np.column_stack([cur,e]); nr=rank(new)
        if nr>rr: cols.append(e);cur=new;rr=nr
        if rr==d:break
    return np.column_stack(cols) if cols else np.zeros((d,0),dtype=np.uint8)

def discover(H,t,maxw,rng):
    W=codewords(H); wt=W.sum(1); ids=np.flatnonzero((wt>0)&(wt<=maxw)).tolist(); rng.shuffle(ids)
    out=[]; M=np.zeros((0,H.shape[1]),dtype=np.uint8); rr=0
    for idx in ids:
        v=W[idx]; nr=rank(np.vstack([M,v]))
        if nr>rr:
            out.append(v.copy()); M=np.vstack([M,v]); rr=nr
            if len(out)==t:return out

def sub_quad(P,l,expr,keep):
    km={v:i for i,v in enumerate(keep)}; E={}
    for v in range(len(l)): E[v]=expr[v] if v in expr else (0,1<<km[v])
    out={}
    def add(m):
        m=int(m); out[m]=out.get(m,0)^1
        if not out[m]:del out[m]
    for i,b in enumerate(l):
        if b:
            c,m=E[i]
            if c:add(0)
            add(m)
    d=len(l)
    for i in range(d):
        for j in range(i+1,d):
            if not P[i,j]:continue
            ci,mi=E[i]; cj,mj=E[j]
            if ci&cj:add(0)
            if ci:add(mj)
            if cj:add(mi)
            if mi&mj:add(mi&mj)
            a=mi&~mj
            while a:
                bi=a&-a;a-=bi;x=mj
                while x:
                    bj=x&-x;x-=bj;add(bi|bj)
    return out

def reduce_system(Ps,ls,t):
    R=nullspace(np.vstack(Ps[:t])); U=complement(R); B=np.column_stack([U,R])
    u=U.shape[1]; rd=R.shape[1]
    P2=[(B.T@P@B)%2 for P in Ps]; l2=[(B.T@l)%2 for l in ls]
    L=np.vstack([l[u:] for l in l2[:t]]) if rd else np.zeros((t,0),dtype=np.uint8)
    RL,piv=rref(L); free=[j for j in range(rd) if j not in piv]; fpos={f:i for i,f in enumerate(free)}
    expr={}
    for i,p in enumerate(piv):
        mask=0
        for j in range(u):
            if l2[i,j]:mask|=1<<j
        for f in free:
            if RL[i,f]:mask|=1<<(u+fpos[f])
        expr[u+p]=(0,mask)
    keep=list(range(u))+[u+f for f in free]
    red=[sub_quad(P,l,expr,keep) for P,l in zip(P2[t:],l2[t:])]
    return len(piv),len(keep),red

def macaulay(polys,D,m):
    mons=[x for x in range(1<<m) if x.bit_count()<=D]; ix={x:i for i,x in enumerate(mons)}
    piv={}; rr=0
    for poly in polys:
        for mm in mons:
            if mm.bit_count()>D-2:continue
            row=0
            for term in poly:
                z=int(term)|int(mm)
                if z.bit_count()<=D:row^=1<<ix[z]
            while row:
                p=row.bit_length()-1
                if p in piv:row^=piv[p]
                else:piv[p]=row;rr+=1;break
    return rr,len(mons)

def run(d,seed,t=4):
    rng=np.random.default_rng(seed); H=fullrank(d,2*d,rng); V=nullspace(H); W=codewords(H)
    B=discover(H,t,max(4,d//2),rng)
    forms=B+[W[rng.integers(1,len(W))] for _ in range(d-t)]
    Ps=[polar(V,c) for c in forms]; ranks=[rank(P) for P in Ps]
    ls=[rng.integers(0,2,d,dtype=np.uint8) for _ in range(d)]
    Qs=[random_alt(d,r,rng) for r in ranks]; qls=[rng.integers(0,2,d,dtype=np.uint8) for _ in range(d)]
    a=reduce_system(Ps,ls,t); b=reduce_system(Qs,qls,t)
    return a[0],b[0],a[1],b[1],[macaulay(a[2],D,a[1]) for D in (4,5)],[macaulay(b[2],D,b[1]) for D in (4,5)]

if __name__=="__main__":
    for d,reps in {8:6,10:6,12:6,14:5,16:4,18:3}.items():
        vals=[run(d,970000+d*100+s) for s in range(reps)]
        print(d,reps,
              sum(x[0] for x in vals)/reps,sum(x[1] for x in vals)/reps,
              [(sum(x[4][i][0] for x in vals)/reps,
                sum(x[5][i][0] for x in vals)/reps) for i in range(2)])
