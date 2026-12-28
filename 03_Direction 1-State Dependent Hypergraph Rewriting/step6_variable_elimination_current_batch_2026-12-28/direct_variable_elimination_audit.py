"""Direct variable-elimination attack audit for the first-stage quadratic system.

Core attack:
  1. Build the union graph of quadratic monomials x_i x_j across all equations.
  2. Find an exact minimum vertex cover S of this graph.
  3. Enumerate all 2^|S| assignments to S.
  4. After fixing S, no quadratic term remains among the free variables,
     so the whole system is affine-linear in the remaining variables.
  5. Solve that linear system over F2.

Thus 2^tau * poly(d) is an exact inversion/root-enumeration algorithm,
where tau is the minimum vertex-cover size of the quadratic-support graph.

This is a direct variable-elimination attack, not merely an equation-ordering
proxy. Toy dimensions only.
"""
import random, statistics, json, pathlib
import numpy as np

def rref(A):
    A=[list(map(int,row)) for row in A]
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

def rank(A):
    return len(rref(A)[1])

def nullspace(A):
    if not A:
        return np.zeros((0,0),dtype=np.uint8)
    R,p=rref(A); n=len(A[0])
    free=[j for j in range(n) if j not in p]
    V=[]
    for f in free:
        v=[0]*n; v[f]=1
        for i,c in enumerate(p):
            v[c]=R[i][f]
        V.append(v)
    return np.array(V,dtype=np.uint8).T if V else np.zeros((n,0),dtype=np.uint8)

def solve_affine(A,b):
    aug=[list(A[i])+[b[i]] for i in range(len(A))]
    R,p=rref(aug); n=len(A[0])
    if any(all(x==0 for x in row[:n]) and row[n] for row in R):
        return None, []
    x=[0]*n
    for i,c in enumerate(p):
        if c<n: x[c]=R[i][n]
    free=[j for j in range(n) if j not in p]
    V=[]
    for f in free:
        v=[0]*n; v[f]=1
        for i,c in enumerate(p): v[c]=R[i][f]
        V.append(v)
    return x,V

def make_A0(n,rng):
    while True:
        A=np.array([[rng.randrange(2) for _ in range(2*n)] for _ in range(n)],dtype=np.uint8)
        if rank(A.tolist())==n: return A

def F(A,b):
    return [(-sum(A[i][j]*b[j] for j in range(len(b))))%4 for i in range(len(A))]

def first_stage(A0,A,b):
    y=F(A,b)
    b0,V=solve_affine(A0.tolist(),[v&1 for v in y])
    d=len(V)
    eqs=[]
    for row in range(len(A0)):
        vals=[]
        for z in range(1<<d):
            x=b0[:]
            for j,v in enumerate(V):
                if (z>>j)&1:
                    x=[a^w for a,w in zip(x,v)]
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

def random_invertible(d,rng):
    Q=np.eye(d,dtype=np.uint8)
    for _ in range(4*d):
        i,j=rng.sample(range(d),2)
        Q[i] ^= Q[j]
    for _ in range(d):
        i,j=rng.sample(range(d),2)
        Q[[i,j]]=Q[[j,i]]
    return Q

def random_alt_rank(d,r,rng):
    Q=random_invertible(d,rng)
    J=np.zeros((d,d),dtype=np.uint8)
    for i in range(0,r,2):
        J[i,i+1]=J[i+1,i]=1
    return (Q.T@J@Q)%2

def planted_random_system(ranks,d,rng):
    out=[]
    for r in ranks:
        P=random_alt_rank(d,r,rng)
        l=np.array([rng.randrange(2) for _ in range(d)],dtype=np.uint8)
        out.append((P,l,0))  # z=0 is a planted root
    return out

def support_graph(system):
    d=system[0][0].shape[0]
    edges=set()
    for P,_,_ in system:
        for i in range(d):
            for j in range(i+1,d):
                if P[i,j]: edges.add((i,j))
    return edges

def min_vertex_cover(edges,d):
    # Exact branch-and-bound maximum-independent-set computation.
    adj=[0]*d
    for i,j in edges:
        adj[i]|=1<<j; adj[j]|=1<<i
    best=0
    def rec(rem,chosen):
        nonlocal best
        if chosen+rem.bit_count()<=best: return
        if rem==0:
            best=max(best,chosen); return
        v=(rem & -rem).bit_length()-1
        rec(rem & ~(1<<v) & ~adj[v],chosen+1)
        rec(rem & ~(1<<v),chosen)
    rec((1<<d)-1,0)
    return d-best

def eliminate_cost(system):
    d=system[0][0].shape[0]
    tau=min_vertex_cover(support_graph(system),d)
    return tau, 1<<tau, len(support_graph(system))

def eval_equation(P,l,c,x):
    v=c
    d=len(x)
    for i in range(d): v ^= int(l[i])&x[i]
    for i in range(d):
        if x[i]:
            for j in range(i+1,d):
                if P[i,j] and x[j]: v^=1
    return v

def exact_vertex_cover_solver(system):
    d=system[0][0].shape[0]
    edges=support_graph(system)
    tau=min_vertex_cover(edges,d)

    # Find one minimum cover by brute force only at toy dimensions.
    cover=None
    for mask in range(1<<d):
        if mask.bit_count()!=tau: continue
        if all(((mask>>i)&1) or ((mask>>j)&1) for i,j in edges):
            cover=[i for i in range(d) if (mask>>i)&1]
            break
    C=set(cover); R=[i for i in range(d) if i not in C]
    roots=0
    for cmask in range(1<<tau):
        fixed={cover[t]: (cmask>>t)&1 for t in range(tau)}
        A=[]; b=[]
        for P,l,c in system:
            # After fixing C, every term involving two free variables is absent.
            const=c
            lin={}
            for i in range(d):
                if i in C:
                    const ^= int(l[i])&fixed[i]
            for i in range(d):
                for j in range(i+1,d):
                    if not P[i,j]: continue
                    if i in C and j in C:
                        const ^= fixed[i]&fixed[j]
                    elif i in C and j in R:
                        lin[j]=lin.get(j,0)^fixed[i]
                    elif i in R and j in C:
                        lin[i]=lin.get(i,0)^fixed[j]
            row=[lin.get(j,0)^int(l[j]) for j in R]
            A.append(row); b.append(const)
        sol,_=solve_affine(A,b)
        if sol is not None:
            roots += 1 << (len(R)-rank(A))
    return tau,cover,roots

def run(samples=20,seed=20261228):
    rng=random.Random(seed)
    results=[]
    for n in range(4,11):
        structured=[]; control=[]
        for _ in range(samples):
            A0=make_A0(n,rng)
            A=[[int(A0[i,j])+2*rng.randrange(2) for j in range(2*n)] for i in range(n)]
            b=[rng.randrange(2) for _ in range(2*n)]
            eqs,d=first_stage(A0,A,b)
            sys=[extract(e,d) for e in eqs]
            ranks=[rank(P.tolist()) for P,_,_ in sys]
            tau,cost,edges=eliminate_cost(sys)
            stau,cover,roots=exact_vertex_cover_solver(sys)
            structured.append((tau,cost,edges,roots,tuple(ranks)))
            ctrl=planted_random_system(ranks,d,rng)
            ctau,ccost,cedges=eliminate_cost(ctrl)
            ctau2,_,croots=exact_vertex_cover_solver(ctrl)
            control.append((ctau,ccost,cedges,croots,tuple(ranks)))
        results.append({
            "n":n,
            "structured_mean_tau":statistics.mean(x[0] for x in structured),
            "structured_median_tau":statistics.median(x[0] for x in structured),
            "control_mean_tau":statistics.mean(x[0] for x in control),
            "control_median_tau":statistics.median(x[0] for x in control),
            "mean_tau_gain_bits":statistics.mean(x[0] for x in control)-statistics.mean(x[0] for x in structured),
            "structured_mean_edges":statistics.mean(x[2] for x in structured),
            "control_mean_edges":statistics.mean(x[2] for x in control),
            "structured_roots_mean":statistics.mean(x[3] for x in structured),
            "control_roots_mean":statistics.mean(x[3] for x in control),
        })
        print(results[-1])
    return results

if __name__=="__main__":
    out=run()
    pathlib.Path(__file__).with_name("RESULTS.json").write_text(json.dumps(out,indent=2))
