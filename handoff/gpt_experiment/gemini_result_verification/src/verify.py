from pathlib import Path
from collections import Counter, defaultdict
from itertools import combinations_with_replacement
import json, random, time, math

ROOT=Path(__file__).resolve().parents[4]
GEM=ROOT/'handoff'/'gemini_audit'/'nonempty_scaling_audit'/'data'/'results.json'
OUT=Path(__file__).resolve().parents[1]/'data'; OUT.mkdir(parents=True,exist_ok=True)
OFFSETS=(1,3,5); COSTS=(1,2,3)

def L(z,Q): return (4*z*(Q-z))//Q
def neigh(u,N): return ((u+1)%N,(u-1)%N,u)
def single(p,N,Q,D):
    u,s,z,d=p; b=min(2,(2*z)//(Q+1)); out=[]
    for j in range(b):
        uu=(u+OFFSETS[j])%N; zz=L((z+23*(j+1)+5*(u+1))%(Q+1),Q); dd=d+COSTS[j]+zz%2
        if dd<=D: out.append((uu,s,zz,dd))
    return out
def pair(u,p1,p2,N,Q,D):
    _,s1,z1,d1=p1; _,s2,z2,d2=p2
    m=(z1+5*z2+11*(u+1)+7*(s1<0)+13*(s2<0))%(Q+1); z0=L(m,Q); d0=max(d1,d2)+1
    b=min(2,(3*z0)//(Q+1)); out=[]
    for j in range(b):
        uu=(u+OFFSETS[j])%N; ss=-1 if (z0+j+u)%2 else 1; zz=L((z0+19*(j+1)+7*(u+1))%(Q+1),Q); dd=d0+zz%3
        if dd<=D: out.append((uu,ss,zz,dd))
    return out
def step(counts,N,Q,D,with_ancestry=False):
    by=defaultdict(list)
    for st,n in counts.items(): by[st[0]].extend([st]*n)
    nxt=Counter()
    for u in sorted(by):
        grp=sorted(by[u]); i=0
        while i+1<len(grp):
            for c in pair(u,grp[i],grp[i+1],N,Q,D): nxt[c]+=1
            i+=2
        if i<len(grp):
            for c in single(grp[i],N,Q,D): nxt[c]+=1
    return nxt
def run(pair0,N,Q,D,T):
    c=Counter(pair0)
    for _ in range(T): c=step(c,N,Q,D)
    return tuple(sorted((tuple(k),int(v)) for k,v in c.items() if v))
def states(N,Q): return [(u,s,z,0) for u in range(N) for s in (-1,1) for z in range(Q+1)]
def canonical_inputs(N,Q): return list(combinations_with_replacement(states(N,Q),2))

def search_metrics(groups, n_all, ne_inputs):
    ne=Counter({y:k for y,k in []})
    weighted=Counter()
    for y,k in groups.items():
        if y: weighted[y]=k
    n_ne=sum(weighted.values()); ys=list(weighted)
    # Challenge is sampled uniformly from non-empty inputs, as in Gemini.
    geom_mean=sum((n_all/k)*(k/n_ne) for y,k in weighted.items())
    without_mean=sum((((n_all+1)/(k+1)))*(k/n_ne) for y,k in weighted.items())
    fixed=0
    first={}; ordered=list(groups['_order']) if '_order' in groups else []
    return {'with_replacement_expected':geom_mean,'without_replacement_random_permutation_expected':without_mean,
            'per_output':{str(y):{'valid_preimages':k,'with_replacement_expected':n_all/k,
                                  'without_replacement_expected':(n_all+1)/(k+1)} for y,k in weighted.items()}}

def ancestry(N,Q,D,T,samples=500,seed=20261219):
    rng=random.Random(seed); ss=states(N,Q); total=unique=collisions=hist_collapsed=0
    for _ in range(samples):
        a,b=rng.choice(ss),rng.choice(ss); particles=[(a,('a',a)),(b,('b',b))]
        for gen in range(T):
            by=defaultdict(list)
            for st,h in particles: by[st[0]].append((st,h))
            nxt=[]
            for u in sorted(by):
                grp=sorted(by[u],key=lambda x:x[0]); i=0
                while i+1<len(grp):
                    for j,c in enumerate(pair(u,grp[i][0],grp[i+1][0],N,Q,D)): nxt.append((c,(gen,'pair',j,grp[i][1],grp[i+1][1])))
                    i+=2
                if i<len(grp):
                    for j,c in enumerate(single(grp[i][0],N,Q,D)): nxt.append((c,(gen,'single',j,grp[i][1])))
            particles=nxt
        if particles:
            total+=len(particles); bys=defaultdict(set)
            for st,h in particles: bys[st].add(h)
            unique+=len(bys)
            for hset in bys.values():
                if len(hset)>1: collisions+=1; hist_collapsed+=len(hset)
    return {'N':N,'Q':Q,'T':T,'samples':samples,'total_final_particles':total,'unique_final_states':unique,
            'colliding_state_instances':collisions,'distinct_histories_collapsed':hist_collapsed,
            'collision_rate':collisions/unique if unique else 0}

def verify_config(N,Q,D,T,trials=500):
    ins=canonical_inputs(N,Q); outputs={p:run(p,N,Q,D,T) for p in ins}; groups=Counter(outputs.values()); ne={p:y for p,y in outputs.items() if y}; ng=Counter(ne.values())
    n=len(ins); metrics=search_metrics(groups,n,ne)
    rng=random.Random(20261219); measured=[]
    for _ in range(trials):
        target=outputs[rng.choice(list(ne))]; g=0
        while True:
            g+=1
            if outputs[rng.choice(ins)]==target: break
        measured.append(g)
    fixed={y:i+1 for i,(p,y) in enumerate(outputs.items()) if y and y not in fixed} if False else {}
    first={};
    for i,(p,y) in enumerate(outputs.items(),1):
        if y and y not in first: first[y]=i
    exhaustive=sum(first[outputs[p]] for p in ne)/len(ne)
    return {'config':{'N':N,'Q':Q,'D':D,'T':T},'canonical_count':n,'ordered_count':len(states(N,Q))**2,
            'nonempty_count':len(ne),'nonempty_fraction':len(ne)/n,'distinct_nonempty_outputs':len(ng),
            'preimage_counts':{str(y):k for y,k in ng.items()},'search_expectations':metrics,
            'measured_with_replacement':{'seed':20261219,'trials':trials,'mean':sum(measured)/trials,'median':sorted(measured)[trials//2],
                                         'p90':sorted(measured)[int(.9*(trials-1))],'p99':sorted(measured)[int(.99*(trials-1))]},
            'fixed_order_exhaustive_mean':exhaustive,'ancestry':ancestry(N,Q,D,T,trials)}

def main():
    configs=[(2,7,12,2),(2,7,12,3),(3,7,12,2),(4,7,12,2),(2,15,12,2),(3,15,12,2)]
    rows=[verify_config(*c) for c in configs]
    payload={'source_gemini_results':str(GEM),'verification_method':'independent exact reimplementation', 'rows':rows}
    (OUT/'verification_results.json').write_text(json.dumps(payload,indent=2),encoding='utf8')
    print(json.dumps(payload,indent=2))
if __name__=='__main__': main()
