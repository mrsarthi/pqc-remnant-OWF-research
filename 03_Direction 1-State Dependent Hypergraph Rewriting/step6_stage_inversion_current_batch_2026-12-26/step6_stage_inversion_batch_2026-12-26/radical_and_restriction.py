import itertools,csv,random,collections,os
from statistics import mean,median
OUT='/mnt/data/step6_stage_inversion_batch_2026-12-26'

def rref(A):
    A=[row[:] for row in A]; m=len(A); n=len(A[0]) if m else 0; r=0; piv=[]
    for c in range(n):
        p=next((i for i in range(r,m) if A[i][c]),None)
        if p is None: continue
        A[r],A[p]=A[p],A[r]
        for i in range(m):
            if i!=r and A[i][c]: A[i]=[x^y for x,y in zip(A[i],A[r])]
        piv.append(c); r+=1
        if r==m: break
    return A,piv

def rank(A): return len(rref(A)[1]) if A else 0

def nullspace(A):
    if not A:return []
    R,p=rref(A); n=len(A[0]); free=[j for j in range(n) if j not in p]; B=[]
    for f in free:
        v=[0]*n;v[f]=1
        for i,c in enumerate(p): v[c]=R[i][f]
        B.append(v)
    return B

def solve_affine(A,b):
    aug=[A[i][:]+[b[i]] for i in range(len(A))];R,p=rref(aug);n=len(A[0])
    x=[0]*n
    for i,c in enumerate(p):x[c]=R[i][n]
    free=[j for j in range(n) if j not in p];B=[]
    for f in free:
        v=[0]*n;v[f]=1
        for i,c in enumerate(p):v[c]=R[i][f]
        B.append(v)
    return x,B

def make_A(n,ell,rng):
    k=n*ell
    while True:
        A0=[[rng.randrange(2) for _ in range(k)] for __ in range(n)]
        if rank(A0)==n:break
    return [[A0[i][j]+2*rng.randrange(1<<(ell-1)) for j in range(k)] for i in range(n)]

def F(A,b,ell):
    q=1<<ell
    return tuple((-sum(A[i][j]*b[j] for j in range(len(b))))%q for i in range(len(A)))

def first_stage_Q(A,btarget,n,ell):
    k=n*ell; y=F(A,btarget,ell); A0=[[A[i][j]&1 for j in range(k)] for i in range(n)]
    b0,V=solve_affine(A0,[v&1 for v in y]); d=len(V); Qs=[]
    for row in range(n):
        vals=[0]*(1<<d)
        for zm in range(1<<d):
            b=b0[:]
            for j,v in enumerate(V):
                if zm>>j&1:b=[x^w for x,w in zip(b,v)]
            vals[zm]=((F(A,b,ell)[row]>>1)&1)^((y[row]>>1)&1)
        a=vals[:]
        for i in range(d):
            bit=1<<i
            for m in range(1<<d):
                if m&bit:a[m]^=a[m^bit]
        Q=[[0]*d for _ in range(d)]
        for i in range(d):
            for j in range(i+1,d):Q[i][j]=Q[j][i]=a[(1<<i)|(1<<j)]
        Qs.append(Q)
    return Qs

def common_rad(Qs):
    M=[]
    for Q in Qs:M+=Q
    return len(Qs[0])-rank(M)

def rand_Qsys(d,m,rng):
    out=[]
    for _ in range(m):
        Q=[[0]*d for __ in range(d)]
        for i in range(d):
            for j in range(i+1,d):
                c=rng.randrange(2);Q[i][j]=Q[j][i]=c
        out.append(Q)
    return out

rng=random.Random(20261226)
rows=[]
for ell,n,N in [(2,3,25),(2,4,20),(2,5,15),(2,6,8),(3,2,25),(3,3,20),(3,4,15),(3,5,10),(3,6,5),(4,2,20),(4,3,15),(4,4,6)]:
    d=n*(ell-1); structured=[]; randoms=[]
    for _ in range(N):
        A=make_A(n,ell,rng); b=tuple(rng.randrange(2) for _ in range(n*ell)); structured.append(common_rad(first_stage_Q(A,b,n,ell)))
        randoms.append(common_rad(rand_Qsys(d,n,rng)))
    rows.append([ell,n,d,N,'structured',mean(structured),min(structured),max(structured)])
    rows.append([ell,n,d,N,'random',mean(randoms),min(randoms),max(randoms)])
with open(os.path.join(OUT,'first_stage_common_radical_vs_random.csv'),'w',newline='') as f:
    w=csv.writer(f);w.writerow(['ell','n','d','samples','family','mean_common_radical','min','max']);w.writerows(rows)

# Restriction root counts: compute directly from ANF via truth table for very small systems only.
def anf(vals,d):
    a=vals[:]
    for i in range(d):
        bit=1<<i
        for m in range(1<<d):
            if m&bit:a[m]^=a[m^bit]
    return a

def eval_anf(a,zmask):
    val=0;m=zmask
    # simple subset sum for d<=8
    for s,c in enumerate(a):
        if c and (s & ~m)==0: val^=1
    return val

def first_stage_anf(A,btarget,n,ell):
    k=n*ell; y=F(A,btarget,ell); A0=[[A[i][j]&1 for j in range(k)] for i in range(n)]
    b0,V=solve_affine(A0,[v&1 for v in y]);d=len(V); eqs=[]
    if d>8: raise ValueError
    for row in range(n):
        vals=[]
        for zm in range(1<<d):
            b=b0[:]
            for j,v in enumerate(V):
                if zm>>j&1:b=[x^w for x,w in zip(b,v)]
            vals.append(((F(A,b,ell)[row]>>1)&1)^((y[row]>>1)&1))
        eqs.append(anf(vals,d))
    return eqs,d

def root_counts(eqs,d,n):
    t=d-n; counts=[]
    for fixed in range(1<<t):
        c=0
        for free in range(1<<n):
            z=fixed | (free<<t)
            if all(eval_anf(a,z)==0 for a in eqs):c+=1
        counts.append(c)
    return counts

restr=[]
for ell,n,N in [(3,3,20),(3,4,10)]:
    d=n*(ell-1)
    for fam in ['structured','random']:
        allc=[]
        for _ in range(N):
            if fam=='structured':
                A=make_A(n,ell,rng); b=tuple(rng.randrange(2) for _ in range(n*ell)); eqs,d=first_stage_anf(A,b,n,ell)
            else:
                eqs=[]
                for _e in range(n):
                    a=[0]*(1<<d)
                    for i in range(d):a[1<<i]=rng.randrange(2)
                    a[0]=rng.randrange(2)
                    for i in range(d):
                        for j in range(i+1,d):a[(1<<i)|(1<<j)]=rng.randrange(2)
                    eqs.append(a)
            allc+=root_counts(eqs,d,n)
        restr.append([ell,n,d,fam,N,mean(allc),median(allc),dict(sorted(collections.Counter(allc).items()))])
with open(os.path.join(OUT,'square_restriction_root_counts.csv'),'w',newline='') as f:
    w=csv.writer(f);w.writerow(['ell','n','d','family','systems','mean_roots','median_roots','histogram']);w.writerows(restr)
print('done')
