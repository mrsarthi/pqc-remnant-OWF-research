"""Planted-root audit using the full quadratic equations.

Question: after matching the individual polar ranks, does the structured
first-stage system have unusually many solutions compared with a random
alternating-quadratic control?

A higher solution multiplicity could indicate that the low-rank structure
creates an inversion shortcut. A null/negative result is evidence against
that particular shortcut, not a security proof.

Toy dimensions only.
"""
import random, statistics, numpy as np

def rref(A):
    A=[list(map(int,row)) for row in A]; m=len(A); n=len(A[0]) if m else 0
    r=0; piv=[]
    for c in range(n):
        p=next((i for i in range(r,m) if A[i][c]),None)
        if p is None: continue
        A[r],A[p]=A[p],A[r]
        for i in range(m):
            if i!=r and A[i][c]:
                A[i]=[x^y for x,y in zip(A[i],A[r])]
        piv.append(c); r+=1
        if r==m: break
    return A,piv

def rank(A):
    return len(rref(A)[1])

def solve_affine(A,b):
    aug=[list(A[i])+[b[i]] for i in range(len(A))]
    R,p=rref(aug); n=len(A[0])
    if any(all(x==0 for x in row[:n]) and row[n] for row in R):
        raise ValueError("inconsistent")
    x=[0]*n
    for i,c in enumerate(p):
        if c<n: x[c]=R[i][n]
    free=[j for j in range(n) if j not in p]
    V=[]
    for f in free:
        v=[0]*n; v[f]=1
        for i,c in enumerate(p):
            if c<n: v[c]=R[i][f]
        V.append(v)
    return x,V

def make_A0(n,rng):
    while True:
        A=np.array([[rng.randrange(2) for _ in range(2*n)] for _ in range(n)],dtype=np.uint8)
        if rank(A.tolist())==n: return A

def F(A,b):
    return [(-sum(A[i][j]*b[j] for j in range(len(b))))%4 for i in range(len(A))]

def first_stage(A0,A,b):
    y=F(A,b); b0,V=solve_affine(A0.tolist(),[v&1 for v in y]); d=len(V)
    eqs=[]
    for row in range(len(A0)):
        vals=[]
        for z in range(1<<d):
            x=b0[:]
            for j,v in enumerate(V):
                if (z>>j)&1: x=[a^w for a,w in zip(x,v)]
            vals.append(((F(A,x)[row]>>1)&1)^((y[row]>>1)&1))
        a=vals[:]
        for i in range(d):
            bit=1<<i
            for m in range(1<<d):
                if m&bit: a[m]^=a[m^bit]
        eqs.append(a)
    return eqs,d

def extract(e,d):
    P=np.zeros((d,d),dtype=np.uint8)
    l=np.array([e[1<<i] for i in range(d)],dtype=np.uint8)
    for i in range(d):
        for j in range(i+1,d):
            P[i,j]=P[j,i]=e[(1<<i)|(1<<j)]
    return P,l,int(e[0])

def eval_eq(P,l,c,z,d):
    bits=[(z>>i)&1 for i in range(d)]
    v=(c+sum(int(l[i])*bits[i] for i in range(d)))&1
    for i in range(d):
        for j in range(i+1,d):
            if P[i,j] and bits[i] and bits[j]: v^=1
    return v

def structured_count(eqs,d):
    parts=[extract(e,d) for e in eqs]
    return sum(all(eval_eq(P,l,c,z,d)==0 for P,l,c in parts)
               for z in range(1<<d))

def random_alt_rank(d,r,rng):
    while True:
        Q=np.array([[rng.randrange(2) for _ in range(d)] for _ in range(d)],dtype=np.uint8)
        if rank(Q.tolist())==d: break
    J=np.zeros((d,d),dtype=np.uint8)
    for i in range(0,r,2): J[i,i+1]=J[i+1,i]=1
    return (Q.T@J@Q)%2

def planted_random_count(ranks,d,rng):
    z0=np.zeros(d,dtype=np.uint8)
    eqs=[]
    for r in ranks:
        P=random_alt_rank(d,r,rng)
        l=np.array([rng.randrange(2) for _ in range(d)],dtype=np.uint8)
        c=int(sum(int(P[i,j]) for i in range(d) for j in range(i+1,d)
                  if z0[i] and z0[j]) + np.dot(l,z0))&1
        eqs.append((P,l,c))
    return sum(all(eval_eq(P,l,c,z,d)==0 for P,l,c in eqs)
               for z in range(1<<d))

def run(samples=30,seed=54321):
    rng=random.Random(seed)
    for n in (4,5,6,7):
        S=[]; R=[]
        for _ in range(samples):
            A0=make_A0(n,rng)
            A=[[int(A0[i,j])+2*rng.randrange(2) for j in range(2*n)]
               for i in range(n)]
            b=[rng.randrange(2) for _ in range(2*n)]
            eqs,d=first_stage(A0,A,b)
            ranks=[rank(extract(e,d)[0].tolist()) for e in eqs]
            S.append(structured_count(eqs,d))
            R.append(planted_random_count(ranks,d,rng))
        print(n, statistics.mean(S), statistics.median(S),
              statistics.mean(R), statistics.median(R))

if __name__=="__main__":
    run()
