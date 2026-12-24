"""Stage 6 isolated collision/interaction campaign."""
from __future__ import annotations
from dataclasses import dataclass, replace
from collections import defaultdict
from .model import move, collision

@dataclass(frozen=True)
class Particle:
    u:int; side:int; velocity:int=1; decay_rate:int=1; internal:int=0; label:int=0

@dataclass(frozen=True)
class IState:
    particles:tuple
    collision_count:int=0
    memory:int=0

RULES=('passive','velocity_exchange','decay_exchange','direction_reversal','internal_exchange','partial_exchange',
       'internal_modify','merge','split','persistent_memory','count_transform','orientation_transform',
       'position_transform','rule_modify')

def initial_states(N):
    for u1 in range(N):
      for s1 in (-1,1):
       for u2 in range(N):
        for s2 in (-1,1): yield IState((Particle(u1,s1,1,1,0,0),Particle(u2,s2,2,2,0,1)))

def collide_pair(ps):
    return len(ps)>=2 and ps[0].u==ps[1].u and ps[0].side==ps[1].side

def interaction(state,N,rule):
    ps=list(state.particles); hit=collide_pair(ps); count=state.collision_count+int(hit); mem=state.memory
    if hit:
        a,b=ps[0],ps[1]
        if rule=='velocity_exchange': a,b=replace(a,velocity=b.velocity),replace(b,velocity=a.velocity)
        elif rule=='decay_exchange': a,b=replace(a,decay_rate=b.decay_rate),replace(b,decay_rate=a.decay_rate)
        elif rule=='direction_reversal': a,b=replace(a,velocity=-a.velocity),replace(b,velocity=-b.velocity)
        elif rule=='internal_exchange': a,b=replace(a,internal=b.internal),replace(b,internal=a.internal)
        elif rule=='partial_exchange': a,b=replace(a,internal=b.internal),replace(b,velocity=a.velocity)
        elif rule=='internal_modify': a,b=replace(a,internal=(a.internal+1)%N),replace(b,internal=(b.internal+1)%N)
        elif rule=='merge': ps=[replace(a,internal=(a.internal+b.internal)%N,label=0)]
        elif rule=='split': ps=[a, b, replace(a,label=2,internal=(a.internal+1)%N)]
        elif rule=='persistent_memory': mem=(mem+1)%N
        elif rule=='count_transform': a,b=replace(a,internal=(a.internal+count)%N),replace(b,internal=(b.internal+count)%N)
        elif rule=='orientation_transform': a,b=replace(a,velocity=-a.velocity if a.side<0 else a.velocity),replace(b,velocity=-b.velocity if b.side<0 else b.velocity)
        elif rule=='position_transform': a,b=replace(a,internal=(a.internal+a.u)%N),replace(b,internal=(b.internal+b.u)%N)
        elif rule=='rule_modify': mem=(mem+1)%2; a,b=replace(a,velocity=(-a.velocity if mem else a.velocity)),replace(b,velocity=(-b.velocity if mem else b.velocity))
        if rule not in ('merge','split') and len(ps)>=2: ps=[a,b]
    moved=[]
    for p in ps:
        q,_=move((p.u,p.side),p.velocity,N); moved.append(replace(p,u=q[0],side=q[1]))
    return IState(tuple(moved),count,mem)

def graph(N,rule):
    states=list(initial_states(N)); nxt={s:interaction(s,N,rule) for s in states}; pred=defaultdict(list)
    for x,y in nxt.items(): pred[y].append(x)
    return states,nxt,pred

def cycle_info(nxt):
    seen=set(); cycles=[]; transients=[]
    for s in nxt:
        path=[]; pos={}; x=s
        while x not in seen and x not in pos:
            pos[x]=len(path); path.append(x); x=nxt.get(x,x)
        if x in pos: cycles.append(len(path)-pos[x])
        seen.update(path); transients.append(pos.get(x,0) if x in pos else 0)
    return cycles

def obs(state,kind):
    if kind=='full': return state
    if kind=='positions': return tuple(p.u for p in state.particles)
    if kind=='labels': return tuple(p.label for p in state.particles)
    if kind=='internal': return tuple(p.internal for p in state.particles)
    if kind=='count': return len(state.particles)
    if kind=='memory': return state.memory
    if kind=='collision': return state.collision_count
    return (len(state.particles),state.collision_count,state.memory)

def analyze(N,rule,steps=8):
    states,nxt,pred=graph(N,rule); indeg=[len(pred[s]) for s in states]; cs=cycle_info(nxt)
    groups={k:defaultdict(int) for k in ('full','positions','labels','internal','count','memory','collision','combined')}
    for s in states:
        x=s
        for _ in range(steps): x=nxt.get(x,x)
        for k in groups: groups[k][obs(x,k)]+=1
    return {'N':N,'rule':rule,'initial_states':len(states),'variable_particle_count':rule in ('merge','split'),
      'injective':max(indeg)<=1,'surjective':all(indeg),'indegree_min':min(indeg),'indegree_max':max(indeg),
      'cycle_count':len(cs),'cycle_lengths':sorted(cs),'observations':{k:{'distinct':len(g),'max_candidates':max(g.values())} for k,g in groups.items()},
      'classification':'finite deterministic interaction; no hardness evidence'}

def run(): return {r:analyze(4,r) for r in RULES}
