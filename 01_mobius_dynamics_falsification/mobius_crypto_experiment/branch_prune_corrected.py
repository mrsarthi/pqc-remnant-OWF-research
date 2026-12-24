"""Stage 9F.2 corrected canonical branch-and-prune baseline."""
from __future__ import annotations
from collections import Counter
from .branching_diverse import DState,child

def encode_particle(p): return (int(p.u),int(p.side),int(p.velocity),int(p.decay),int(p.internal))
def encode(state): return tuple(sorted(encode_particle(p) for p in state))
def decode(code): return tuple(DState(*p,-1) for p in code)
def canonical_roundtrip(state): return encode(decode(encode(state)))==encode(state)
def initial_states(N): return [(DState(u1,s1,1,8,0),DState(u2,s2,2,8,0)) for u1 in range(N) for s1 in (-1,1) for u2 in range(N) for s2 in (-1,1)]
def step_explicit(pop,N,k=2,threshold=None):
    branched=[child(p,i,0,N,'position_velocity',False) for p in pop for i in range(k)]
    decayed=[DState(p.u,p.side,p.velocity,p.decay-1,p.internal) for p in branched]
    survived=decayed if threshold is None else [p for p in decayed if p.decay>=threshold]
    return survived,{'before_branching':len(pop),'after_branching':len(branched),'after_movement':len(branched),'after_collisions':len(branched),'after_decay':len(decayed),'after_pruning':len(survived),'removed':len(decayed)-len(survived),'threshold':threshold}
def simulate(initial,N,T,threshold=None):
    pop=list(initial); stats=[]
    for _ in range(T): pop,stat=step_explicit(pop,N,2,threshold); stats.append(stat)
    return pop,stats
def aggregate(initial,N,T,threshold=None):
    cur=Counter(encode_particle(p) for p in initial); stats=[]
    for _ in range(T):
        nxt=Counter()
        for code,m in cur.items():
            p=decode((code,))[0]
            for i in range(2):
                c=child(p,i,0,N,'position_velocity',False); c=DState(c.u,c.side,c.velocity,c.decay-1,c.internal)
                if threshold is None or c.decay>=threshold: nxt[encode_particle(c)]+=m
        stats.append({'before_branching':sum(cur.values()),'after_pruning':sum(nxt.values()),'removed':2*sum(cur.values())-sum(nxt.values()),'threshold':threshold}); cur=nxt
    return cur,stats
def observations(pop): return {'full':tuple(sorted(encode_particle(p) for p in pop)),'positions':tuple(sorted(p.u for p in pop)),'count':len(pop),'decay':tuple(sorted(p.decay for p in pop)),'orientations':tuple(sorted(p.side for p in pop))}
def sweep(N=4,T=4,thresholds=(None,0,1,4,7,8,9)):
    xs=initial_states(N); out=[]
    for th in thresholds:
        groups={k:Counter() for k in observations([])}; sizes=[]; removed=0
        for x in xs:
            pop,stats=simulate(x,N,T,th); sizes.append(len(pop)); removed+=sum(s['removed'] for s in stats)
            for k,v in observations(pop).items(): groups[k][str(v)]+=1
        out.append({'threshold':th,'initial_states':len(xs),'mean_survivors':sum(sizes)/len(sizes),'empty_frequency':sum(s==0 for s in sizes)/len(sizes),'max_survivors':max(sizes),'pruning_percentage':removed/(removed+sum(sizes)) if removed+sum(sizes) else 0,'outputs':{k:{'distinct':len(v),'min_preimages':min(v.values()),'max_preimages':max(v.values()),'mean_preimages':sum(v.values())/len(v)} for k,v in groups.items()}})
    return out
def run():
    xs=initial_states(4); explicit,_=simulate(xs[0],4,4,4); agg,_=aggregate(xs[0],4,4,4)
    return {'canonical_tests':{'states':len(xs),'roundtrip_passed':all(canonical_roundtrip(x) for x in xs)},'explicit_vs_aggregate':{'exact_match':Counter(encode_particle(p) for p in explicit)==agg},'threshold_sweep':sweep(),'classification':'Correctness baseline; no noise and no hardness claim'}
