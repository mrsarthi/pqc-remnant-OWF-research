"""Section 63 hybrid low-rank normal-form + partial-elimination audit."""

from __future__ import annotations
import math
import numpy as np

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
        if rank(A)==m: return A

def codewords(H):
    n,k=H.shape; out=np.empty((1<<n,k),dtype=np.uint8)
    cur=np.zeros(k,dtype=np.uint8); prev=0; out[0]=cur
    for mask in range(1,1<<n):
        g=mask^(mask>>1); bit=(g^prev).bit_length()-1
        cur ^= H[bit]; out[mask]=cur; prev=g
    return out

def lowbasis(H,t,maxw):
    W=codewords(H); wt=W.sum(axis=1); chosen=[]; M=np.zeros((0,H.shape[1]),dtype=np.uint8); rr=0
    for idx in np.argsort(wt):
        if wt[idx]==0: continue
        if int(wt[idx])>maxw: break
        v=W[idx]; nr=rank(np.vstack([M,v]))
        if nr>rr:
            chosen.append(v.copy()); M=np.vstack([M,v]); rr=nr
            if len(chosen)==t: break
    return chosen

def polar(V,c): return (V.T@(c[:,None]*V))%2

def random_alt(d,r,rng):
    P=np.zeros((d,d),dtype=np.uint8)
    for i in range(0,r,2): P[i,i+1]=P[i+1,i]=1
    while True:
        T=fullrank(d,d,rng); Q=(T.T@P@T)%2
        if rank(Q)==r: return Q

def joint_rad(Ps): return nullspace(np.vstack(Ps))

def extend(R):
    d=R.shape[0]; cols=[R[:,j].copy() for j in range(R.shape[1])]
    cur=np.column_stack(cols) if cols else np.zeros((d,0),dtype=np.uint8); rr=rank(cur)
    for j in range(d):
        e=np.zeros(d,dtype=np.uint8); e[j]=1; new=np.column_stack([cur,e]); nr=rank(new)
        if nr>rr: cols.append(e); cur=new; rr=nr
        if rr==d: break
    T=np.column_stack(cols); r=R.shape[1]
    return T[:,r:],T[:,:r]

def adapt(Ps,ls,t):
    R=joint_rad(Ps[:t]); U,R=extend(R); u=U.shape[1]; rd=R.shape[1]
    P2=[(U.T@P@U)%2 for P in Ps]
    LU=[(U.T@l)%2 for l in ls]
    LR=[(R.T@l)%2 for l in ls]
    M=np.vstack(LR[:t]) if t else np.zeros((0,rd),dtype=np.uint8)
    er=rank(M); _,p=rref(M); elim=set(p[:er]); keepy=[j for j in range(rd) if j not in elim]
    outP=[]; outL=[]
    for P,lu,lr in zip(P2,LU,LR):
        idx=u+len(keepy); Q=np.zeros((idx,idx),dtype=np.uint8); Q[:u,:u]=P
        outP.append(Q); outL.append(np.concatenate([lu,lr[keepy]]) if keepy else lu.copy())
    return er,rd,u+len(keepy),outP,outL

def macaulay(Ps,ls,D):
    if not Ps: return 0,0,0
    d=Ps[0].shape[0]; mons=[m for m in range(1<<d) if m.bit_count()<=D]; ix={m:i for i,m in enumerate(mons)}
    rows=[]
    for P,l in zip(Ps,ls):
        base=[1<<i for i in range(d) if l[i]]
        base += [(1<<i)|(1<<j) for i in range(d) for j in range(i+1,d) if P[i,j]]
        for mm in mons:
            if mm.bit_count()>D-2: continue
            row=0
            for m in base: row ^= 1<<ix[m|mm]
            if row: rows.append(row)
    piv={}; rr=0
    for row in rows:
        x=row
        while x:
            p=x.bit_length()-1
            if p in piv: x^=piv[p]
            else: piv[p]=x; rr+=1; break
    return rr,len(rows),len(mons)

def instance(d,seed):
    rng=np.random.default_rng(seed); H=fullrank(d,2*d,rng); V=nullspace(H); W=codewords(H)
    B=lowbasis(H,min(d,8),max(4,d//2)); Ps=[polar(V,c) for c in B]
    while len(Ps)<d: Ps.append(polar(V,W[rng.integers(len(W))]))
    Ps=Ps[:d]; ranks=[rank(P) for P in Ps]
    ls=[rng.integers(0,2,d,dtype=np.uint8) for _ in range(d)]
    Qs=[random_alt(d,r,rng) for r in ranks]; qls=[rng.integers(0,2,d,dtype=np.uint8) for _ in range(d)]
    out=[]
    for t in (4,8):
        if t>d: continue
        a=adapt(Ps,ls,t); b=adapt(Qs,qls,t)
        ar=macaulay(a[3][t:],a[4][t:],4); br=macaulay(b[3][t:],b[4][t:],4)
        out.append((t,a[0],a[2],ar[2],ar[0],b[0],b[2],br[2],br[0]))
    return out

if __name__=="__main__":
    for d,reps in ((8,10),(10,10),(12,10),(14,10),(16,6),(18,6)):
        rows=[x for r in range(reps) for x in instance(d,100000+1000*d+r)]
        for t in (4,8):
            z=[x for x in rows if x[0]==t]
            if not z: continue
            m=lambda i: sum(x[i] for x in z)/len(z)
            print(d,t,"elim",m(1),m(5),"remaining",m(2),m(6),
                  "degree4_columns",m(3),m(7),
                  "log2_column_ratio",math.log2(m(7)/m(3)))
