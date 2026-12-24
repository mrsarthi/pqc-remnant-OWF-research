"""Stage 3: isolated velocity-mechanism campaign."""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction
from math import gcd
import random
from .model import move, collision
from .version1 import all_states

@dataclass
class CampaignConfig:
    N:int=8; steps:int=16; s1:int=1; s2:int=2; seed:int=12345
    mode:str='public'

def schedules(name, seed=12345):
    if name=='periodic': return (lambda t,u,o: [1,2,1,3][t%4], lambda t,u,o: [2,1,3,1][t%4])
    if name in ('fibonacci','lucas','pell'):
        def seq(t, kind):
            a,b={'fibonacci':(0,1),'lucas':(2,1),'pell':(0,1)}[kind]
            for _ in range(t): a,b=b,(a+b if kind!='pell' else a+2*b)
            return a
        return (lambda t,u,o: seq(t,name), lambda t,u,o: seq(t+1,name))
    if name=='polynomial': return (lambda t,u,o: 1+t+2*t*t, lambda t,u,o: 2+2*t+t*t)
    if name=='irrational_rational':
        # Explicit convergent approximation 89/55 to 1/phi; no silent float.
        r=Fraction(89,55); return (lambda t,u,o: r, lambda t,u,o: 2*r)
    if name=='stochastic':
        rng=random.Random(seed); a=[rng.randrange(-2,3) for _ in range(1000)]; b=[rng.randrange(-2,3) for _ in range(1000)]
        return (lambda t,u,o: a[t], lambda t,u,o: b[t])
    raise ValueError(name)

def transition(state, t, cfg, family, hidden_seed=None):
    (u1,v1),(u2,v2)=state
    if family in ('position','coupled','nonlinear'):
        if family=='position': s1,s2=1+u1%3, 2+u2%3
        elif family=='coupled': s1,s2=1+u2%3, 2+u1%3
        else: s1,s2=(u1*u1+1)%cfg.N,(u2*u2+2)%cfg.N
    else:
        f1,f2=schedules(family, hidden_seed or cfg.seed); s1,s2=f1(t,u1,u2),f2(t,u2,u1)
    p1,_=move((u1,v1),int(s1),cfg.N); p2,_=move((u2,v2),int(s2),cfg.N)
    return p1,p2

def trajectory(initial,cfg,family):
    x=initial; out=[]
    for t in range(cfg.steps): out.append(x); x=transition(x,t,cfg,family)
    return out

def observe(initial,cfg,family,kind):
    tr=trajectory(initial,cfg,family)
    if kind=='full': return tuple(tr[-1])
    if kind=='longitudinal': return tuple(p[0] for p in tr[-1])
    hits=tuple(t for t,x in enumerate(tr) if collision(x))
    if kind=='collision_indicator': return tuple(t in hits for t in range(cfg.steps))
    if kind=='collision_times': return hits
    return (hits, tuple(0 for _ in hits))

def cumulative(f, steps): return [sum((f(t,0,0) for t in range(k)),Fraction(0)) for k in range(steps+1)]

def analyze_family(family,cfg):
    states=all_states(cfg.N); kinds=['full','longitudinal','collision_indicator','collision_times','collision_survivor']
    groups={k:{} for k in kinds}
    for s in states:
        for k in kinds: groups[k].setdefault(observe(s,cfg,family,k),0); groups[k][observe(s,cfg,family,k)]+=1
    transition_map={s:transition(s,0,cfg,family) for s in states}
    indeg={s:0 for s in states}
    for y in transition_map.values(): indeg[y]+=1
    return {'family':family,'N':cfg.N,'steps':cfg.steps,'state_count':len(states),
      'observations':{k:{'distinct':len(g),'min_candidates':min(g.values()),'max_candidates':max(g.values())} for k,g in groups.items()},
      'transition':{'injective':len(set(transition_map.values()))==len(states),'surjective':set(transition_map.values())==set(states),
                    'max_predecessors':max(indeg.values()),'many_to_one':len(set(transition_map.values()))<len(states)},
      'cumulative_displacement':('sum(v_j) mod N for externally scheduled velocities' if family not in ('position','coupled','nonlinear') else None),
      'classification':'BROKEN' if family not in ('position','coupled','nonlinear') else 'FINITE_STATE_REQUIRES_GRAPH_ANALYSIS'}

def run_campaign(N=8,steps=16): return {f:analyze_family(f,CampaignConfig(N,steps)) for f in ['periodic','fibonacci','lucas','pell','polynomial','irrational_rational','position','coupled','nonlinear','stochastic']}
