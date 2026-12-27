"""Section 57 repeated Stern rank-accumulation audit.

Toy-only experiment for zero-syndrome low-weight codeword discovery.
The script measures independent-rank accumulation, dependent discoveries,
information-set rejection, and combinatorial pair-test counts.

No target-scale extrapolation is performed.
"""
import itertools, random, collections, statistics

def rank_basis(xs, n):
    b=[0]*n; r=0
    for x in xs:
        y=x
        while y:
            p=y.bit_length()-1
            if b[p]: y ^= b[p]
            else:
                b[p]=y; r+=1; break
    return r

def add_to_basis(b, x):
    y=x
    while y:
        p=y.bit_length()-1
        if b[p]: y ^= b[p]
        else: b[p]=y; return True
    return False

def invmat(rows,n):
    a=[rows[i] | (1<<(n+i)) for i in range(n)]
    for c in range(n):
        p=next((i for i in range(c,n) if (a[i]>>c)&1),None)
        if p is None: return None
        a[c],a[p]=a[p],a[c]
        for i in range(n):
            if i!=c and ((a[i]>>c)&1): a[i]^=a[c]
    return [x>>n for x in a]

def mv(rows,x):
    y=0
    for i,r in enumerate(rows):
        y |= ((r&x).bit_count()&1)<<i
    return y

def sub(rows,cols):
    return [sum(((r>>c)&1)<<j for j,c in enumerate(cols)) for r in rows]

def random_full_rank_H(n,rng):
    while True:
        rows=[rng.getrandbits(2*n) for _ in range(n)]
        if rank_basis(rows,2*n)==n: return rows

def stern_round(rows,w,p,rng):
    n=len(rows); N=2*n
    perm=list(range(N)); rng.shuffle(perm)
    I,J=perm[:n],perm[n:]
    inv=invmat(sub(rows,I),n)
    if inv is None: return None,0
    cs=[mv(rows,1<<c) for c in range(N)]
    h=n//2
    L=collections.defaultdict(list); R=collections.defaultdict(list)
    for C,cols in ((L,J[:h]),(R,J[h:])):
        for comb in itertools.combinations(range(h),p):
            s=0; m=0
            for j in comb:
                s ^= cs[cols[j]]; m |= 1<<cols[j]
            C[s].append(m)
    hits=set()
    for s1,ms1 in L.items():
        for s2,ms2 in R.items():
            xi=mv(inv,s1^s2)
            if xi.bit_count()!=w-2*p: continue
            im=sum((1<<c) for j,c in enumerate(I) if (xi>>j)&1)
            for a in ms1:
                for b in ms2: hits.add(im|a|b)
    return hits, len(L)*len(R)

def campaign(n,schedule,cycles,seed):
    rng=random.Random(seed); rows=random_full_rank_H(n,rng)
    basis=[0]*(2*n); rank=disc=dep=rounds=pairs=reject=0
    milestones={}
    for _ in range(cycles):
        for w,p in schedule:
            hits,cost=stern_round(rows,w,p,rng)
            rounds += 1
            if hits is None:
                reject += 1
                continue
            pairs += cost
            for x in hits:
                disc += 1
                if add_to_basis(basis,x):
                    rank += 1
                    milestones.setdefault(rank,(rounds,pairs))
                else: dep += 1
            if rank==n:
                return rank,disc,dep,rounds,pairs,reject,milestones
    return rank,disc,dep,rounds,pairs,reject,milestones

if __name__ == "__main__":
    campaigns = {
        12: ([(4,1),(5,2),(6,2)], 100),
        16: ([(5,2),(6,2),(7,3)], 100),
        20: ([(5,2),(6,2),(7,3),(8,3)], 100),
    }
    for n,(schedule,cycles) in campaigns.items():
        vals=[campaign(n,schedule,cycles,9000+n*100+s) for s in range(10)]
        print("n",n)
        for r in [1,2,4,8,n]:
            rr=[v[6][r][0] for v in vals if r in v[6]]
            pp=[v[6][r][1] for v in vals if r in v[6]]
            print(r, len(rr), statistics.mean(rr), statistics.median(rr),
                  statistics.mean(pp), statistics.median(pp))
        dep=[v[2]/v[1] for v in vals if v[1]]
        print("dependent_fraction",statistics.mean(dep),statistics.median(dep))
