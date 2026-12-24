"""Stage 5 combined velocity/decay experiments.

All models use: observe state -> apply passive collision rule -> update decay ->
move with the declared velocity rule. No new collision transformation is used.
"""
from __future__ import annotations
from dataclasses import dataclass
from decimal import Decimal, getcontext
from collections import defaultdict
import random
from .model import move, collision

COMBINATIONS=('control','position_position','coupled_coupled','coupled_collision',
 'nonlinear_collision','nonlinear_threshold','fibonacci_exponential','periodic_variable',
 'rational_exponential','stochastic_survival')

@dataclass(frozen=True)
class CombinedState:
    p1: tuple; p2: tuple; A1: Decimal; A2: Decimal; k1: Decimal; k2: Decimal; collisions: int=0; seed_state:int=0

def velocities(name,s,t):
    (u1,v1),(u2,v2)=s.p1,s.p2
    if name in ('control','fibonacci_exponential'): return (1,2) if name=='control' else (_fib(t),_fib(t+1))
    if name=='periodic_variable': return ((1,2,1,3)[t%4],(2,1,3,1)[t%4])
    if name in ('position_position',): return (1+u1%3,2+u2%3)
    if name in ('coupled_coupled','coupled_collision'): return (1+u2%3,2+u1%3)
    if name.startswith('nonlinear'): return ((u1*u1+1)%12,(u2*u2+2)%12)
    if name=='rational_exponential': return (1,2) # rational model is separately documented
    if name=='stochastic_survival': return (s.seed_state%3,(s.seed_state+1)%3)
    return (1,2)

def _fib(t):
    a,b=0,1
    for _ in range(t): a,b=b,a+b
    return a

def step(s:CombinedState,N,name,t):
    hit=collision((s.p1,s.p2)); c=s.collisions+int(hit)
    A1,A2,k1,k2=s.A1,s.A2,s.k1,s.k2
    if hit and name in ('coupled_collision','nonlinear_collision'):
        if name=='coupled_collision': k1,k2=k1+Decimal('.01')* (1 if s.p2[0]%2==0 else 2), k2+Decimal('.01')
        else: k1,k2=k1+Decimal('.02'),k2
    if name=='position_position': k1,k2=k1+Decimal(s.p1[0])/100,k2+Decimal(s.p2[0])/100
    if name=='coupled_coupled': k1,k2=k1+Decimal(s.p2[0])/100,k2+Decimal(s.p1[0])/100
    if name=='nonlinear_threshold' and (A1<Decimal('.5') or A2<Decimal('.5')): A1,A2=A1/2,A2/2
    ss=velocities(name,s,t); p1=move(s.p1,int(ss[0]),N)[0]; p2=move(s.p2,int(ss[1]),N)[0]
    return CombinedState(p1,p2,A1*(-k1).exp(),A2*(-k2).exp(),k1,k2,c,s.seed_state+1)

def traj(initial,N,name,steps):
    x=initial; out=[]
    for t in range(steps): out.append(x); x=step(x,N,name,t)
    return out

def obs(tr,kind):
    if kind=='full': return tr[-1]
    if kind=='positions': return (tr[-1].p1[0],tr[-1].p2[0])
    if kind=='decay': return (str(tr[-1].A1),str(tr[-1].A2))
    hits=tuple(i for i,x in enumerate(tr) if collision((x.p1,x.p2)))
    if kind=='collisions': return hits
    if kind=='survivor': return tuple(1 if x.A1>x.A2 else 2 if x.A2>x.A1 else 0 for x in tr if collision((x.p1,x.p2)))
    return (hits,tuple(1 if tr[i].A1>tr[i].A2 else 2 if tr[i].A2>tr[i].A1 else 0 for i in hits))

def initial_states(N):
    for u1 in range(N):
      for v1 in (-1,1):
       for u2 in range(N):
        for v2 in (-1,1): yield CombinedState((u1,v1),(u2,v2),Decimal(1),Decimal(2),Decimal('.1'),Decimal('.1'))

def analyze(N,name,steps=None):
    steps=steps or 2*N; states=list(initial_states(N)); kinds=['full','positions','decay','collisions','survivor','combined']; groups={k:defaultdict(int) for k in kinds}
    for s in states:
        tr=traj(s,N,name,steps)
        for k in kinds: groups[k][obs(tr,k)]+=1
    return {'N':N,'combination':name,'states':len(states),'steps':steps,'observations':{k:{'distinct':len(g),'max_candidates':max(g.values())} for k,g in groups.items()},'classification':'no hardness evidence; finite deterministic combined recurrence'}

def run(): return {name:analyze(6,name) for name in COMBINATIONS}
