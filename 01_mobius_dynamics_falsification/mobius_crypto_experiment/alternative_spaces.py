"""Stage 7 independent finite dynamical spaces."""
from __future__ import annotations
from collections import defaultdict
from dataclasses import dataclass
from math import gcd

def torus_states(n1,n2): return [(x,y) for x in range(n1) for y in range(n2)]
def torus_step(s,n1,n2,kind):
 x,y=s
 if kind=='rotation': return ((x+1)%n1,(y+2)%n2)
 if kind=='coupled_rotation': return ((x+y+1)%n1,(y+x+2)%n2)
 if kind=='position': return ((x+x+1)%n1,(y+2*y+1)%n2)
 if kind=='nonlinear': return ((x*x+y+1)%n1,(y*y+x+2)%n2)
 raise ValueError(kind)

def graph(states,step):
 nxt={s:step(s) for s in states}; pred=defaultdict(list)
 for x,y in nxt.items(): pred[y].append(x)
 return nxt,pred

def cycle_lengths(nxt):
 seen=set(); out=[]
 for s in nxt:
  if s in seen: continue
  path=[]; pos={}; x=s
  while x not in seen and x not in pos: pos[x]=len(path); path.append(x); x=nxt[x]
  if x in pos: out.append(len(path)-pos[x])
  seen.update(path)
 return sorted(out)

def analyze_torus(n1=4,n2=6):
 out=[]
 for kind in ('rotation','coupled_rotation','position','nonlinear'):
  ss=torus_states(n1,n2); nxt,pred=graph(ss,lambda s:torus_step(s,n1,n2,kind)); indeg=[len(pred[s]) for s in ss]
  out.append({'kind':kind,'states':len(ss),'injective':max(indeg)<=1,'surjective':all(indeg),'indegree_max':max(indeg),'cycles':cycle_lengths(nxt),
   'group_structure':'Z_N1 x Z_N2' if kind=='rotation' else 'nonlinear finite map','classification':'BROKEN/INFORMATIONALLY AMBIGUOUS; no hardness evidence'})
 return out

def analyze_graph(vertices=8,degree=2):
 edges={v:{(v+i+1)%vertices for i in range(degree)} for v in range(vertices)}
 pred=defaultdict(list)
 for x,ys in edges.items():
  for y in ys: pred[y].append(x)
 return {'vertices':vertices,'degree':degree,'explicit_representation':True,'indegrees':{str(v):len(pred[v]) for v in range(vertices)},'predecessors':{str(v):pred[v] for v in range(vertices)},'note':'explicit graph inversion is predecessor lookup; succinct graph generation must be polynomial in lambda'}

def analyze_skew(n=6):
 ss=[(x,y) for x in range(n) for y in range(n)]
 for kind in ('invertible','noninvertible'):
  def f(s):
   x,y=s; return ((x+1)%n,(y+x+1)%n) if kind=='invertible' else ((x+1)%n,(y+x*x)%n)
  nxt,pred=graph(ss,f); indeg=[len(pred[s]) for s in ss]
  yield {'kind':kind,'states':len(ss),'injective':max(indeg)<=1,'surjective':all(indeg),'indegree_max':max(indeg),'equations':'x\'=x+1; y\'=y+x+1' if kind=='invertible' else 'x\'=x+1; y\'=y+x^2','classification':'finite skew-product; algebraically reducible'}

def analyze_coupled(n=6):
 ss=[(x,y) for x in range(n) for y in range(n)]; out=[]
 for kind in ('polynomial','modular','nonlinear'):
  def f(s):
   x,y=s
   return ((x+y+1)%n,(x+2*y+1)%n) if kind=='polynomial' else (((x*x+y)%n,(y*y+x)%n) if kind=='modular' else ((x*y+1)%n,(x+y*y+1)%n))
  nxt,pred=graph(ss,f); indeg=[len(pred[s]) for s in ss]
  out.append({'kind':kind,'states':len(ss),'injective':max(indeg)<=1,'surjective':all(indeg),'indegree_max':max(indeg),'cycles':cycle_lengths(nxt),'classification':'finite joint map; no hardness evidence'})
 return out

def equivalence_demo(n=12):
 h=lambda x:(x+3)%n; hi=lambda x:(x-3)%n; f=lambda x:(x+1)%n; g=lambda x:h(f(hi(x)))
 return {'h':'x -> x+3 mod N','h_inverse':'x -> x-3 mod N','conjugacy_verified':all(g(x)==(x+1)%n for x in range(n)),'conclusion':'efficient conjugacy preserves inversion difficulty'}
