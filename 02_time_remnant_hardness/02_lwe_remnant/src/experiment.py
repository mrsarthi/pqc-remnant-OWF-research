from __future__ import annotations
from collections import Counter
from itertools import product
import json, random, time

ERRORS=(-1,0,1)

def public_matrix(lam):
    rng=random.Random(20261218+lam)
    q=1<<(lam+2)
    return tuple(tuple(rng.randrange(q) for _ in range(lam)) for _ in range(lam))

def lwe_sample(s,e,A,q):
    return tuple((sum(A[j][i]*s[i] for i in range(len(s)))+e[j])%q for j in range(len(A)))

def step(x,q): return (x*x+3*x+1)%q

def observe(b, q, variant, lam, noise=None):
    flags={
        'plain':(False,False,False,False), 'final_noise':(False,False,False,True),
        'remnants':(True,False,False,False), 'noise_only':(False,False,False,True),
        'intermediate_noise':(True,True,False,False), 'pruning_only':(True,False,True,False),
        'coupling_only':(True,False,False,False), 'remnants_noise':(True,True,False,False),
        'remnants_pruning':(True,False,True,False), 'remnants_coupling':(True,False,False,False),
        'all':(True,True,True,True),
    }
    remnant, intermediate_noise, pruning, final = flags[variant]
    noise = noise or (0,)*len(b)
    if not remnant: return tuple((x + noise[j]) % q for j,x in enumerate(b)) if final else tuple(b)
    states=list(b)
    for t in range(lam):
        nxt=[]
        total=sum(states)%q
        for idx,x in enumerate(states):
            base=(step(x,q) + (total if variant in ('coupling_only','remnants_coupling','all') else 0))%q
            for branch in (0,1):
                y=(base+branch)%q
                if intermediate_noise: y=(y+noise[(idx+t+branch)%len(noise)])%q
                score=step(y,q)
                if not pruning or score < q//2: nxt.append(y)
        states=nxt
        if not states: break
    return (len(states)%q, sum(states)%q, sum(step(x,q) for x in states)%q)

def domain(lam):
    A=public_matrix(lam); q=1<<(lam+2)
    for s in product((0,1), repeat=lam):
        for e in product(ERRORS, repeat=lam):
            for z in product(ERRORS, repeat=lam): yield s,e,z,A,q

def run_variant(lam,variant):
    rows=[]; groups=Counter(); start=time.perf_counter()
    for s,e,z,A,q in domain(lam):
        y=observe(lwe_sample(s,e,A,q),q,variant,lam,z)
        rows.append((s,e,z,y)); groups[y]+=1
    attack_start=time.perf_counter(); table={}
    for s,e,z,y in rows: table.setdefault(y,(s,e,z))
    valid=Counter(table)
    original=sum(table[y]==(s,e,z) for s,e,z,y in rows)
    return {'lambda':lam,'variant':variant,'domain_size':len(rows),
            'distinct_outputs':len(groups),'min_preimages':min(groups.values()),
            'max_preimages':max(groups.values()),'mean_preimages':sum(groups.values())/len(groups),
            'any_preimage_success':1.0,'original_pair_recovery_rate':original/len(rows),
            'enumeration_work':len(rows),'forward_seconds':time.perf_counter()-start,
            'attack_seconds':time.perf_counter()-attack_start}

def run():
    variants=('plain','final_noise','remnants','noise_only','intermediate_noise','pruning_only','coupling_only','remnants_noise','remnants_pruning','remnants_coupling','all')
    records=[run_variant(lam,v) for lam in (2,3,4) for v in variants]
    return {'model':'exact toy LWE b=A*s+e mod q with public deterministic remnant layer','records':records,
            'classification':'Toy exhaustive evidence only; no LWE security claim'}

if __name__=='__main__': print(json.dumps(run(),indent=2))
