"""Stage 8A exact prime-field polynomial dynamics and attacks."""
from __future__ import annotations
from dataclasses import dataclass
from itertools import product
from collections import defaultdict
from time import perf_counter

@dataclass(frozen=True)
class PolyMap:
    name:str; q:int; n:int; degree:int; terms:int; kind:str
    def step(self,x):
        q=self.q
        if self.kind=='triangular': return ((x[0]+x[1])%q,(x[1]+1)%q)
        if self.kind=='many_to_one': return ((x[0]*x[0])%q,x[1]%q)
        if self.kind=='coupled': return ((x[0]+x[1]+1)%q,(x[0]*x[1]+x[1]+1)%q)
        if self.kind=='linear': return ((2*x[0]+x[1])%q,(x[0]+2*x[1])%q)
        if self.kind=='quadratic': return ((x[0]*x[0]+x[1]+1)%q,(x[1]*x[1]+x[0]+2)%q)
        if self.kind=='cubic': return ((x[0]**3+x[1]+1)%q,(x[1]**3+x[0]+2)%q)
        if self.kind=='sparse': return ((x[0]*x[1]+1)%q,(x[1]+1)%q)
        if self.kind=='dense': return ((x[0]**2+x[0]*x[1]+x[1]**2+1)%q,(x[0]**2+x[1]**2+x[0]+2)%q)
        raise ValueError(self.kind)
    def iterate(self,x,T):
        for _ in range(T): x=self.step(x)
        return x

def states(q,n): return product(range(q),repeat=n)
def attack(m,T,y):
    candidates=[]; start=perf_counter(); tested=0
    for x in states(m.q,m.n):
        tested+=1
        if m.iterate(x,T)==y: candidates.append(x)
    return candidates,perf_counter()-start,tested

def analyze(m,T=1):
    groups=defaultdict(list); total=0
    for x in states(m.q,m.n): groups[m.iterate(x,T)].append(x); total+=1
    sizes=[len(v) for v in groups.values()]
    return {'name':m.name,'q':m.q,'n':m.n,'degree':m.degree,'terms':m.terms,'T':T,'state_count':total,
      'distinct_outputs':len(groups),'min_preimages':min(sizes),'max_preimages':max(sizes),
      'injective':len(groups)==total,'surjective':len(groups)==total,
      'any_preimage_success':True,'original_recovery_success':sum(1 for v in groups.values() if len(v)==1)/total,
      'attack':'exhaustive exact finite-field search','attack_cost':'O(q^n*T) evaluations; exponential in lambda if q,n scale'}

def run():
    maps=[PolyMap('triangular',5,2,1,3,'triangular'),PolyMap('many_to_one',5,2,2,2,'many_to_one'),
      PolyMap('dynamics_derived_coupled',5,2,2,6,'coupled'),PolyMap('generic_linear',5,2,1,4,'linear'),
      PolyMap('generic_quadratic',5,2,2,6,'quadratic'),PolyMap('generic_cubic',5,2,3,6,'cubic'),
      PolyMap('generic_sparse',5,2,2,3,'sparse'),PolyMap('generic_dense',5,2,2,7,'dense')]
    rows=[analyze(m,T=1) for m in maps]
    scaling=[]
    for q in (3,5,7,11):
      m=PolyMap('dynamics_derived_coupled',q,2,2,6,'coupled'); scaling.append(analyze(m))
    return {'track_A_and_B':rows,'scaling':scaling,'formal_system':'H(F^T(x))-y=0 over F_q','controls':['triangular','many_to_one'],'classification':'No hardness claim; generic MQ is a known baseline'}
