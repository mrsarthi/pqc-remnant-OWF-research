"""Exact state aggregation for the Stage 9B position/velocity rule."""
from __future__ import annotations
from collections import defaultdict
from time import perf_counter
import tracemalloc
from .branching_diverse import DState, initial, child

def aggregate_step(states,N,k,geometry='mobius'):
    out=defaultdict(int)
    for state,count in states.items():
        for p in state:
            for i in range(k): out[child(p,i,0,N,'position_velocity',False)] += count
    return dict(out)

def aggregate(N=12,T=12,k=2,geometry='mobius'):
    # The baseline has two independent root particles; preserve population as a
    # tuple, while each child transformation remains the unchanged Stage 9B rule.
    current={p:1 for p in initial(N)}; rows=[]; start=perf_counter(); tracemalloc.start()
    for t in range(T+1):
        raw=2*k**t; unique=sum(1 for _ in current); total=sum(current.values())
        rows.append({'t':t,'raw_histories':raw,'unique_states':unique,'stored_histories':total,'ratio':unique/raw if raw else 0,'max_multiplicity':max(current.values())})
        if t<T:
            nxt=defaultdict(int)
            for state,mult in current.items():
                for i in range(k): nxt[child(state,i,t,N,'position_velocity',False,geometry)] += mult
            current=dict(nxt)
    _,peak=tracemalloc.get_traced_memory(); tracemalloc.stop()
    return {'N':N,'T':T,'k':k,'geometry':geometry,'rows':rows,'runtime_seconds':perf_counter()-start,'peak_bytes':peak,'final_observation':sorted((str(s),m) for s,m in current.items())}

def explicit_scaling(N=12,Ts=(4,6,8,10,12),k=2):
    # Formula-based explicit cost avoids materializing large trees.
    return [{'T':T,'raw_histories':2*k**T,'total_generated_nodes':2*sum(k**j for j in range(1,T+1)),'estimated_memory_units':2*k**T} for T in Ts]

def reverse_parent_candidates(state,N,k=2):
    # Small-instance reverse search over the finite physical state domain.
    candidates=[]
    for u in range(N):
      for side in (-1,1):
       for v in range(-N,N+1):
        p=DState(u,side,v,0,0,-1)
        for i in range(k):
            if child(p,i,0,N,'position_velocity',False)==state: candidates.append((p,i))
    return candidates

def run():
    return {'explicit':explicit_scaling(),'mobius':aggregate(),'cycle_control':aggregate(12,12,2,'cycle'),
      'attack':{'method':'reverse physical-state parent enumeration for bounded N','status':'valid for small instances; any valid ancestry is sufficient'},
      'complexity':'Aggregation is O(number of unique states times k); explicit histories are Theta(k^T).'}
