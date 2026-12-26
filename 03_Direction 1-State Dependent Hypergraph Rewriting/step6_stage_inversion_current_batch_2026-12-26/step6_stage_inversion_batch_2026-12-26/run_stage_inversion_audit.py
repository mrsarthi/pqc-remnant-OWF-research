import itertools, math, random, collections, csv, os
from statistics import mean, median

OUT='/mnt/data/step6_stage_inversion_batch_2026-12-26'


def rref(A):
    A=[row[:] for row in A]
    m=len(A); n=len(A[0]) if m else 0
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

def nullspace(A):
    if not A: return []
    R,piv=rref(A); n=len(A[0]); free=[j for j in range(n) if j not in piv]
    B=[]
    for f in free:
        v=[0]*n; v[f]=1
        for i,c in enumerate(piv): v[c]=R[i][f]
        B.append(v)
    return B

def solve_affine(A,b):
    aug=[A[i][:]+[b[i]] for i in range(len(A))]
    R,piv=rref(aug); n=len(A[0])
    for row in R:
        if not any(row[:n]) and row[n]: return None,None
    x0=[0]*n
    for i,c in enumerate(piv): x0[c]=R[i][n]
    free=[j for j in range(n) if j not in piv]
    B=[]
    for f in free:
        v=[0]*n; v[f]=1
        for i,c in enumerate(piv): v[c]=R[i][f]
        B.append(v)
    return x0,B

def rank(A): return len(rref(A)[1]) if A else 0

def random_fullrank(n,k,rng):
    while True:
        A=[[rng.randrange(2) for _ in range(k)] for _ in range(n)]
        if rank(A)==n: return A

def make_A(n,ell,rng):
    k=n*ell
    A0=random_fullrank(n,k,rng)
    return [[A0[i][j] + 2*rng.randrange(1<<(ell-1)) for j in range(k)] for i in range(n)]

def F(A,b,ell):
    q=1<<ell
    return tuple((-sum(A[i][j]*b[j] for j in range(len(b))))%q for i in range(len(A)))

def target_param(A,btarget,n,ell):
    k=n*ell
    y=F(A,btarget,ell)
    A0=[[A[i][j]&1 for j in range(k)] for i in range(n)]
    y0=[v&1 for v in y]
    b0,V=solve_affine(A0,y0)
    assert len(V)==k-n
    return y,b0,V

def anf(values,d):
    a=list(values)
    for i in range(d):
        for mask in range(1<<d):
            if mask&(1<<i): a[mask]^=a[mask^(1<<i)]
    return a

def polar(anfv,d):
    Q=[[0]*d for _ in range(d)]
    for i in range(d):
        for j in range(i+1,d):
            c=anfv[(1<<i)|(1<<j)]
            Q[i][j]=Q[j][i]=c
    return Q

def first_stage_equs(A,btarget,n,ell):
    y,b0,V=target_param(A,btarget,n,ell); d=len(V)
    eqs=[]
    for row in range(n):
        vals=[]
        for zmask in range(1<<d):
            b=b0[:]
            for j,v in enumerate(V):
                if (zmask>>j)&1: b=[x^w for x,w in zip(b,v)]
            out=F(A,b,ell)[row]
            vals.append(((out>>1)&1)^((y[row]>>1)&1))
        aa=anf(vals,d)
        deg=max((m.bit_count() for m,c in enumerate(aa) if c),default=0)
        eqs.append((aa,deg,polar(aa,d)))
    return eqs,d

def stage_counts(A,btarget,n,ell):
    y,b0,V=target_param(A,btarget,n,ell); d=len(V)
    all_out=[]
    for zmask in range(1<<d):
        b=b0[:]
        for j,v in enumerate(V):
            if (zmask>>j)&1: b=[x^w for x,w in zip(b,v)]
        all_out.append(F(A,b,ell))
    target=y
    counts=[]
    for bits in range(1,ell):
        mask=(1<<(bits+1))-1
        c=sum(all(all_out[z][i]&mask==target[i]&mask for i in range(n)) for z in range(1<<d))
        counts.append(c)
    return counts

def common_radical_dim(Qs):
    if not Qs: return None
    M=[]
    for Q in Qs: M.extend(Q)
    return len(Qs[0])-rank(M)

def square_restriction_counts(eqs,d,m,rng):
    t=d-m; out=[]
    for fixed in itertools.product([0,1],repeat=t):
        c=0
        for free in itertools.product([0,1],repeat=m):
            z=[0]*d
            z[:t]=fixed; z[t:]=free
            ok=True
            for aa,_,_ in eqs:
                mask=sum(v<<i for i,v in enumerate(z))
                val=sum(aa[s] for s in range(1<<d) if (s&~mask)==0)&1
                if val: ok=False; break
            c+=int(ok)
        out.append(c)
    return out

rng=random.Random(20261226)
# 1) cumulative stage counts
stage_rows=[]
for n,ell,N in [(2,3,60),(3,3,30),(2,4,40),(3,4,15),(2,5,15)]:
    for s in range(N):
        A=make_A(n,ell,rng); b=tuple(rng.randrange(2) for _ in range(n*ell))
        cs=stage_counts(A,b,n,ell)
        for idx,c in enumerate(cs,1):
            stage_rows.append([n,ell,n*ell,idx,2**(n*(ell-idx-1)),c])
with open(os.path.join(OUT,'stage_candidate_counts.csv'),'w',newline='') as f:
    w=csv.writer(f); w.writerow(['n','ell','k','cumulative_low_bit_width','expected_candidates','observed_candidates']); w.writerows(stage_rows)

# 2) common radical screen for first higher-bit quadratic layer
rad_rows=[]
for ell in [2,3,4]:
    for n in range(2,8):
        d=n*(ell-1)
        if d>14: continue
        N=30 if d<=10 else 10
        vals=[]; qrank=[]
        for s in range(N):
            A=make_A(n,ell,rng); b=tuple(rng.randrange(2) for _ in range(n*ell))
            eqs,d=first_stage_equs(A,b,n,ell)
            vals.append(common_radical_dim([e[2] for e in eqs]))
            qrank.append([rank(e[2]) for e in eqs])
        rad_rows.append([ell,n,d,N,mean(vals),min(vals),max(vals),mean([sum(x) for x in qrank])/N])
with open(os.path.join(OUT,'first_stage_common_radical.csv'),'w',newline='') as f:
    w=csv.writer(f); w.writerow(['ell','n','d_residual','samples','mean_common_radical','min','max','mean_sum_polar_ranks']); w.writerows(rad_rows)

# 3) square restriction root counts, structured vs random controls
def random_quad_system(d,m,rng):
    eqs=[]
    for _ in range(m):
        aa=[0]*(1<<d)
        for i in range(d): aa[1<<i]=rng.randrange(2)
        aa[0]=rng.randrange(2)
        for i in range(d):
            for j in range(i+1,d):
                aa[(1<<i)|(1<<j)]=rng.randrange(2)
        eqs.append((aa,2,polar(aa,d)))
    return eqs

rest=[]
for ell,n,N in [(3,3,25),(3,4,12),(4,3,12)]:
    d=n*(ell-1)
    for typ in ['structured','random']:
        allc=[]
        for s in range(N):
            if typ=='structured':
                A=make_A(n,ell,rng); b=tuple(rng.randrange(2) for _ in range(n*ell))
                eqs,_=first_stage_equs(A,b,n,ell)
                eqs2=eqs
            else:
                eqs2=random_quad_system(d,n,rng)
            allc.extend(square_restriction_counts(eqs2,d,n,rng))
        ctr=collections.Counter(allc)
        rest.append([ell,n,d,typ,N,mean(allc),median(allc),dict(sorted(ctr.items()))])
with open(os.path.join(OUT,'square_restriction_counts.csv'),'w',newline='') as f:
    w=csv.writer(f); w.writerow(['ell','n','d','family','systems','mean_roots','median_roots','root_count_histogram']); w.writerows(rest)

# 4) conservative staged attack exponent screen
rows=[]
for ell in range(2,9):
    # per n coefficient, residual dimension d=n(ell-1)
    direct=(ell-1)/2
    staged_class=0.462 + (ell-2) if ell>=2 else None
    staged_coherent=0.462 + (ell-2)/2
    rows.append([ell,(ell-1),direct,staged_class,staged_coherent,direct-staged_coherent])
with open(os.path.join(OUT,'staged_attack_exponent_screen.csv'),'w',newline='') as f:
    w=csv.writer(f); w.writerow(['ell','residual_variables_per_n','direct_grover_exponent_per_n','classical_stage_sampling_exponent_per_n','speculative_coherent_stage_exponent_per_n','speculative_gain_per_n']); w.writerows(rows)

# report stats summary
print('created', OUT)
print('stage rows',len(stage_rows),'rad rows',len(rad_rows),'restriction rows',len(rest))
