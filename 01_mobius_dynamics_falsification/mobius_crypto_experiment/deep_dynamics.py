"""Exact graph and attack analysis for state-dependent Möbius dynamics."""
from __future__ import annotations
from collections import defaultdict
from dataclasses import dataclass
from .model import move
from .version1 import all_states

def state_step(state,N,kind):
    (u1,v1),(u2,v2)=state
    if kind=='linear': f1,f2=1+u1,2+u2
    elif kind=='quadratic': f1,f2=u1*u1+1,u2*u2+2
    elif kind=='piecewise': f1,f2=(1 if u1<N//2 else 3),(2 if u2%2==0 else 4)
    elif kind=='modpoly': f1,f2=(u1*u1+u1+1)%N,(u2*u2+2*u2+2)%N
    elif kind=='coupled_linear': f1,f2=1+u2,2+u1
    elif kind=='coupled_product': f1,f2=1+u1*u2,2+u1+u2
    elif kind=='coupled_poly': f1,f2=1+u1*u1+u2,2+u2*u2+u1
    else: raise ValueError(kind)
    return move((u1,v1),f1,N)[0],move((u2,v2),f2,N)[0]

def graph(N,kind):
    states=all_states(N); nxt={s:state_step(s,N,kind) for s in states}; pred=defaultdict(list)
    for x,y in nxt.items(): pred[y].append(x)
    return states,nxt,pred

def cycles(nxt):
    seen={}; out=[]
    for start in nxt:
        x=start; path=[]
        while x not in seen and x not in path:
            path.append(x); x=nxt[x]
        if x in path: out.append(len(path)-path.index(x))
        seen.update({y:1 for y in path})
    return out

def trajectory(x,nxt,steps):
    out=[]
    for _ in range(steps): out.append(x); x=nxt[x]
    return tuple(out)

def analyze(N,kind,steps=None):
    states,nxt,pred=graph(N,kind); steps=steps or 2*N
    indegrees=[len(pred[x]) for x in states]; cs=cycles(nxt)
    groups=defaultdict(list)
    for x in states: groups[trajectory(x,nxt,steps)[-1]].append(x)
    return {'N':N,'kind':kind,'state_count':len(states),'injective':max(indegrees)<=1,
      'surjective':all(indegrees),'indegree_min':min(indegrees),'indegree_max':max(indegrees),
      'indegree_histogram':{str(i):indegrees.count(i) for i in sorted(set(indegrees))},
      'cycle_count':len(cs),'cycle_lengths':sorted(cs),'max_final_state_candidates':max(map(len,groups.values())),
      'any_preimage_success':all(groups.values()),'classification':'finite deterministic map; no hardness claim'}

def attack(N,kind,steps=None):
    states,nxt,pred=graph(N,kind); steps=steps or 2*N
    groups=defaultdict(list)
    for x in states: groups[trajectory(x,nxt,steps)[-1]].append(x)
    any_ok=sum(bool(v) for v in groups.values()); orig_ok=len(states)
    return {'N':N,'kind':kind,'states':len(states),'any_preimage_rate':any_ok/len(states),'original_rate':orig_ok/len(states),
            'bruteforce_tests_per_query':len(states),'analytical_attack':'inverse polynomial solving where available; otherwise graph enumeration'}
