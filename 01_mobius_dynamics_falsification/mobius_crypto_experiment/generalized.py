"""General constant-velocity collision-family analysis."""
from __future__ import annotations
from math import gcd, lcm
from random import Random
from time import perf_counter
from .model import Params, State, step, collision
from .version1 import all_states

def state_period(s: int, N: int) -> int:
    return 2*N // gcd(abs(s), 2*N) if s else 1

def pair_period(N: int, s1: int, s2: int) -> int:
    return lcm(state_period(s1,N), state_period(s2,N))

def longitudinal_solutions(initial: State, N: int, s1: int, s2: int):
    delta=(initial[0][0]-initial[1][0]) % N; ds=s1-s2; g=gcd(abs(ds),N)
    if delta % g: return {'g':g,'solvable':False,'residues':[]}
    if ds % N == 0:
        t0=0
    else:
        # Reduce ds/g * t = -delta/g mod N/g.
        m=N//g; a=ds//g; b=(-delta//g)%m
        t0=(b*pow(a % m,-1,m))%m if m != 1 else 0
    return {'g':g,'solvable':True,'residues':[t0+k*(N//g) for k in range(g)]}

def signature(state: State, N: int, s1: int, s2: int):
    period=pair_period(N,s1,s2); p=Params(N,s1,s2); x=state; out=[]
    for t in range(period):
        if collision(x): out.append(t)
        x,_=step(x,p)
    return tuple(out)

def analytical_preimages(observed, N: int, s1: int, s2: int):
    """Polynomial candidate construction; returns the first valid preimage.

    For each public u2, use the first observed collision to solve u1. Set v1=+1
    and choose v2 to satisfy orientation equality at that collision, then verify
    the complete periodic signature. This is a finite O(N*period) check.
    """
    if not observed:
        # No meeting is itself a valid phase. A public deterministic search
        # finds a witness when one exists; this is still polynomial and keeps
        # the no-collision case separate from the first-collision formula.
        return [x for x in all_states(N) if not signature(x,N,s1,s2)][:1]
    t=observed[0]; ds=s1-s2; candidates=[]
    for u2 in range(N):
        u1=(u2-t*ds)%N
        for v1 in (1,):
            q1=(u1+s1*t)//N; q2=(u2+s2*t)//N
            v2=v1*((-1)**(q1-q2))
            candidate=((u1,v1),(u2,v2))
            if signature(candidate,N,s1,s2)==observed: candidates.append(candidate)
    return candidates

def brute_candidates(observed,N,s1,s2):
    return [x for x in all_states(N) if signature(x,N,s1,s2)==observed]

def check_case(N,s1,s2, exhaustive=True, samples=100, seed=1234):
    states=all_states(N) if exhaustive else Random(seed).sample(all_states(N),min(samples,4*N*N))
    failures=[]; analytical_time=0.0; brute_time=0.0; tested=0
    for state in states:
        obs=signature(state,N,s1,s2); a=perf_counter(); pre=analytical_preimages(obs,N,s1,s2); analytical_time+=perf_counter()-a
        if not pre or signature(pre[0],N,s1,s2)!=obs: failures.append((state,obs,pre))
        if tested < min(10,len(states)):
            a=perf_counter(); b=brute_candidates(obs,N,s1,s2); brute_time+=perf_counter()-a
            if not any(x in b for x in pre): failures.append(('not-brute',state,obs,pre,b))
        tested+=1
    g=gcd(abs(s1-s2),N)
    return {'N':N,'s1':s1,'s2':s2,'gcd':g,'period':pair_period(N,s1,s2),
            'states_tested':len(states),'failures':failures,'all_passed':not failures,
            'analytical_seconds':analytical_time,'brute_sample_seconds':brute_time}
