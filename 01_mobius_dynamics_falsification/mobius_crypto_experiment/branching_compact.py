"""Stage 9D scaling and compact-output experiments."""
from __future__ import annotations
from collections import defaultdict,Counter
from math import log2
import random
from time import perf_counter
from .branching_diverse import DState,child

def sample_initial(N,rng):
    return (DState(rng.randrange(N),rng.choice((-1,1)),1),DState(rng.randrange(N),rng.choice((-1,1)),2))

def aggregate(initial_state,N,T,k=2,geometry='mobius'):
    current={p:1 for p in initial_state}; rows=[]
    for t in range(T+1):
        raw=len(initial_state)*k**t; rows.append({'t':t,'raw_histories':raw,'unique_states':len(current),'ratio':len(current)/raw,'max_multiplicity':max(current.values())})
        if t==T: break
        nxt=defaultdict(int)
        for state,m in current.items():
            for i in range(k): nxt[child(state,i,t,N,'position_velocity',False,geometry)] += m
        current=dict(nxt)
    return current,rows

def compact_outputs(pop,N):
    counts=Counter(); pos_sum=vel_sum=0; orient=[0,0]; decay_sum=0
    for p,m in pop.items():
        counts[p]+=m; pos_sum += p.u*m; vel_sum += p.velocity*m; orient[0 if p.side<0 else 1]+=m; decay_sum += p.decay*m
    moments=(sum((p.u*p.u)*m for p,m in pop.items())%N, sum((p.velocity*p.velocity)*m for p,m in pop.items())%N)
    return {'survivor_count':sum(pop.values()),'sum_positions':pos_sum,'sum_velocities':vel_sum,
            'orientation_counts':tuple(orient),'aggregate_decay':decay_sum,
            'position_orientation_stats':(pos_sum%N,orient[0],orient[1]),'modular_vector':(sum(pop.values())%N,pos_sum%N,vel_sum%N),
            'polynomial_moments':moments}

def scaling(lambdas=(2,3,4,5,6),seed=12345,geometry='mobius'):
    rng=random.Random(seed); rows=[]
    for lam in lambdas:
        N=2**lam; T=lam; init=sample_initial(N,rng); start=perf_counter(); pop,growth=aggregate(init,N,T,2,geometry); elapsed=perf_counter()-start
        rows.append({'lambda':lam,'N':N,'T':T,'k':2,'input_support':4*N*N,'input_min_entropy_bits':log2(4*N*N),'input_encoding_bits':4*lam+2,
          'raw_histories':growth[-1]['raw_histories'],'unique_final_states':len(pop),'unique_per_generation':growth,
          'max_history_multiplicity':max(pop.values()),'aggregation_runtime_seconds':elapsed,'output_examples':compact_outputs(pop,N),
          'forward_complexity':'O(k * U_t) per generation; U_t measured, not assumed polynomial'})
    return rows

def small_output_distribution(N=4,T=4):
    outputs=defaultdict(int); inputs=0
    for u1 in range(N):
      for s1 in (-1,1):
       for u2 in range(N):
        for s2 in (-1,1):
         pop,_=aggregate((DState(u1,s1,1),DState(u2,s2,2)),N,T); o=compact_outputs(pop,N); inputs+=1
         for name,value in o.items(): outputs.setdefault(name,Counter())[str(value)]+=1
    return {'inputs':inputs,'input_min_entropy_bits':log2(inputs),'outputs':{k:{'distinct':len(v),'max_preimages':max(v.values()),'distribution':dict(v)} for k,v in outputs.items()}}

def run(): return {'mobius_scaling':scaling(),'cycle_scaling':scaling(geometry='cycle'),'small_output_distribution_mobius':small_output_distribution(),'classification':'No hardness evidence; output compactness and any-preimage ambiguity are measured separately'}
