"""Stage 9 baseline: deterministic explicit branching and pruning only."""
from __future__ import annotations
from dataclasses import dataclass
from collections import Counter
from time import perf_counter
from .model import move

@dataclass(frozen=True)
class Particle:
    u:int; side:int; velocity:int; decay:float; history:tuple

def initial_population(N, geometry='mobius'):
    return (Particle(0,1,1,1.0,()), Particle(N//2,-1,2,1.0,()))

def move_geometry(p,N,geometry):
    if geometry=='mobius': return move((p.u,p.side),p.velocity,N)[0]
    return ((p.u+p.velocity)%N,p.side)

def generation(pop,N,k=2,threshold=0.0,geometry='mobius',alpha=1.0):
    branched=[]
    for p in pop:
        for child in range(k):
            u,side=move_geometry(p,N,geometry)
            branched.append(Particle(u,side,p.velocity,p.decay*alpha,p.history+(child,)))
    # Passive collision: no state change. Threshold pruning is deterministic.
    survivors=[p for p in branched if p.decay>=threshold]
    return branched,survivors

def run(N=12,T=8,k=2,threshold=0.0,geometry='mobius',alpha=1.0):
    pop=initial_population(N,geometry); rows=[]; all_nodes=0; start=perf_counter()
    for t in range(T+1):
        unique=len(set((p.u,p.side,p.decay) for p in pop)); rows.append({'t':t,'particles':len(pop),'unique_states':unique,'duplicate_rate':1-unique/len(pop) if pop else 0})
        if t==T: break
        branched,pop=generation(pop,N,k,threshold,geometry,alpha); all_nodes+=len(branched)
    observations={'full':tuple((p.u,p.side) for p in pop),'positions':tuple(p.u for p in pop),'count':len(pop),'decay':tuple(p.decay for p in pop)}
    return {'parameters':{'N':N,'T':T,'k':k,'threshold':threshold,'geometry':geometry,'alpha':alpha},'growth':rows,'total_generated_nodes':all_nodes,'survivors':len(pop),'observations':observations,'runtime_seconds':perf_counter()-start,'histories':tuple(p.history for p in pop)}

def scaling(N=12,ks=(2,3,4,8),Ts=(4,6,8),geometry='mobius',max_nodes=200000):
    rows=[]
    for k in ks:
        for T in Ts:
            predicted=2*k**T
            if predicted > max_nodes:
                rows.append({'parameters':{'N':N,'T':T,'k':k,'geometry':geometry},'skipped':True,'predicted_leaf_particles':predicted,'reason':'explicit node budget exceeded'})
            else: rows.append(run(N,T,k,0.0,geometry))
    return rows

def theoretical_nodes(initial_particles,k,T):
    return initial_particles*k**T
