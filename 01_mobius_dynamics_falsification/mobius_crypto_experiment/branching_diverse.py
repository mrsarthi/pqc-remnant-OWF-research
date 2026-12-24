"""Stage 9B: branching whose child identity emerges from physical state."""
from __future__ import annotations
from dataclasses import dataclass
from collections import Counter,defaultdict
from math import log2
from .model import move

@dataclass(frozen=True)
class DState:
    u:int; side:int; velocity:int; decay:int=0; internal:int=0; child_id:int=-1

def initial(N): return (DState(0,1,1),DState(N//2,-1,2))

def child(p,index,t,N,rule,metadata=False,geometry='mobius'):
    v=p.velocity; side=p.side; decay=p.decay; internal=p.internal
    if rule=='velocity_offset': v += 2*index-1
    elif rule=='orientation': side = side if index==0 else -side
    elif rule=='decay_state': decay += index+1
    elif rule=='position_velocity': v += index; internal=(internal+p.u+index)%N
    elif rule=='collision_child': v += index if p.u==0 else -index; internal=(internal+t+index)%N
    if metadata: internal=index
    if geometry=='cycle': q=((p.u+v)%N,side)
    else: q,_=move((p.u,side),v,N)
    return DState(q[0],q[1],v,decay,internal,index if metadata else -1)

def run(N=12,T=8,k=2,rule='velocity_offset',geometry='mobius',metadata=False,prune=None):
    pop=list(initial(N)); stats=[]; parents=defaultdict(set); history_counts=Counter()
    for t in range(T+1):
        counts=Counter(pop); total=len(pop); distinct=len(counts)
        entropy=-sum((c/total)*log2(c/total) for c in counts.values()) if total else 0
        stats.append({'t':t,'histories':total,'distinct_states':distinct,'duplicate_rate':1-distinct/total if total else 0,
                      'max_histories_one_state':max(counts.values()) if counts else 0,'state_entropy_bits':entropy,'multiple_parent_states':sum(1 for s,c in counts.items() if c>1)})
        if t==T: break
        nxt=[]
        for p in pop:
            for i in range(k):
                c=child(p,i,t,N,rule,metadata); nxt.append(c); parents[c].add(p)
        before=len(nxt)
        if prune:
            nxt=[p for p in nxt if (p.decay>=prune[1] if prune[0]=='decay' else p.u<prune[1] if prune[0]=='position' else p.side==prune[1])]
        stats[-1]['generated_next']=before; stats[-1]['survived_next']=len(nxt)
        pop=nxt
    return {'parameters':{'N':N,'T':T,'k':k,'rule':rule,'geometry':geometry,'metadata':metadata,'prune':prune},'stats':stats,
      'final_distinct_states':len(set(pop)),'final_histories':len(pop),'parent_merge_count':sum(1 for v in parents.values() if len(v)>1),
      'max_distinct_parents':max((len(v) for v in parents.values()),default=0),'any_valid_ancestry':'easy by explicit search on small instances',
      'explicit_complexity':'Theta(k^T) histories before pruning; exponential if T grows with lambda'}

def campaign():
    return {'mobius':{r:run(rule=r) for r in ('velocity_offset','orientation','decay_state','position_velocity','collision_child')},
      'cycle_control':{r:run(rule=r,geometry='cycle') for r in ('velocity_offset','orientation','decay_state','position_velocity','collision_child')},
      'metadata_control':run(rule='velocity_offset',metadata=True),
      'pruning':{p[0]:run(rule='velocity_offset',prune=p) for p in (('decay',3),('position',6),('orientation',1))}}
