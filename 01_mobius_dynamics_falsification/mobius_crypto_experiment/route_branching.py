"""Stage 9H initial graph-driven multi-route branching experiment."""
from __future__ import annotations
from collections import Counter,defaultdict
from dataclasses import dataclass
from time import perf_counter

@dataclass(frozen=True)
class RParticle:
    v:int; side:int; decay:int=0

def encode(p): return (p.v,p.side,p.decay)
def mobius_neighbors(p,N,degree):
    deltas=(1,-1,2,-2)[:degree]; out=[]
    for d in deltas:
        wraps=(p.v+d)//N; v=(p.v+d)%N; side=p.side if wraps%2==0 else -p.side; out.append((v,side,abs(d)))
    return out
def cycle_neighbors(p,N,degree):
    deltas=(1,-1,2,-2)[:degree]; return [((p.v+d)%N,p.side,abs(d)) for d in deltas]
def neighbors(p,N,geometry,degree): return mobius_neighbors(p,N,degree) if geometry=='mobius' else cycle_neighbors(p,N,degree)

def initial_states(N): return [(RParticle(0,1),RParticle(N//2,-1))]
def expand(pop,N,geometry,degree,threshold=None):
    children=[]
    for p in pop:
        for v,side,cost in neighbors(p,N,geometry,degree):
            q=RParticle(v,side,p.decay+cost); children.append(q)
    kept=children if threshold is None else [p for p in children if p.decay<threshold]
    return kept,{'before_branching':len(pop),'generated_children':len(children),'after_movement':len(children),'after_collisions':len(children),'after_decay':len(children),'pruned':len(children)-len(kept),'after_pruning':len(kept),'distinct_after_pruning':len(set(encode(p) for p in kept))}

def explicit(initial,N,T,geometry,degree,threshold=None):
    pop=list(initial); stats=[]; start=perf_counter()
    for _ in range(T): pop,s=expand(pop,N,geometry,degree,threshold); stats.append(s)
    return pop,stats,perf_counter()-start
def aggregate(initial,N,T,geometry,degree,threshold=None):
    cur=Counter(encode(p) for p in initial); stats=[]; start=perf_counter()
    for _ in range(T):
        nxt=Counter(); before=sum(cur.values()); generated=0
        for code,m in cur.items():
            p=RParticle(*code)
            for v,side,cost in neighbors(p,N,geometry,degree):
                generated+=m; q=RParticle(v,side,p.decay+cost)
                if threshold is None or q.decay<threshold: nxt[encode(q)]+=m
        stats.append({'before_branching':before,'generated_children':generated,'pruned':generated-sum(nxt.values()),'after_pruning':sum(nxt.values()),'distinct_after_pruning':len(nxt)}); cur=nxt
    return cur,stats,perf_counter()-start

def observations(pop):
 return {'full':tuple(sorted(encode(p) for p in pop)),'count':len(pop),'positions':tuple(sorted(p.v for p in pop)),'orientations':tuple(sorted(p.side for p in pop)),'aggregate_decay':sum(p.decay for p in pop),'position_decay':tuple(sorted((p.v,p.decay) for p in pop))}

def experiment(N=12,T=6,degree=2,threshold=8):
 out={}
 for geo in ('mobius','cycle'):
  init=initial_states(N)[0]; ep,es,et=explicit(init,N,T,geo,degree,threshold); ac,as_,at=aggregate(init,N,T,geo,degree,threshold)
  out[geo]={'N':N,'T':T,'degree':degree,'threshold':threshold,'explicit_stats':es,'aggregate_stats':as_,'explicit_runtime':et,'aggregate_runtime':at,'exact_match':Counter(encode(p) for p in ep)==ac,'observations':observations(ep),'raw_histories':sum(s['generated_children'] for s in es),'distinct_final_states':len(ac),'classification':'graph traversal / dynamic programming; no hardness evidence'}
 return out

def run(): return {'degree2':experiment(degree=2),'degree4':experiment(degree=4),'controls':{'no_pruning':experiment(threshold=None),'aggressive_pruning':experiment(threshold=1)}}
