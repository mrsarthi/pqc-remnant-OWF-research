"""Stage 9E exact statistic propagation for the unchanged branching rule."""
from __future__ import annotations
from collections import defaultdict
from .branching_compact import aggregate, sample_initial
from .branching_diverse import DState,child

def direct_count(P,k): return k*P
def direct_velocity_sum(V,P,k): return k*V + P*(k*(k-1)//2)

def compare(N=12,T=8,k=2,geometry='mobius'):
    initial=(DState(0,1,1),DState(N//2,-1,2)); pop,rows=aggregate(initial,N,T,k,geometry)
    explicit={'count':sum(pop.values()),'sum_positions':sum(p.u*m for p,m in pop.items()),'sum_velocities':sum(p.velocity*m for p,m in pop.items()),
      'orientation_counts':(sum(m for p,m in pop.items() if p.side<0),sum(m for p,m in pop.items() if p.side>0)),
      'cross_position_velocity':sum(p.u*p.velocity*m for p,m in pop.items())}
    P=2; V=3; recurrence=[]
    for _ in range(T): P,V=direct_count(P,k),direct_velocity_sum(V,P,k); recurrence.append((P,V))
    return {'N':N,'T':T,'k':k,'explicit':explicit,'direct_count':P,'direct_velocity_sum':V,
      'exact_matches':{'count':P==explicit['count'],'sum_velocities':V==explicit['sum_velocities']},
      'statistics_requiring_distribution':['sum_positions','orientation_counts','cross_position_velocity','decay','modular_vector','polynomial_moments'],
      'reason':'position-dependent velocity and Möbius wrap make position/orientation updates depend on the full residue distribution','recurrence_trace':recurrence}

def lambda_scaling():
    out=[]
    for lam in range(2,8):
        N=2**lam; T=lam; r=compare(N,T,2)
        out.append({'lambda':lam,'N':N,'T':T,'raw_histories':2**(lam+1),'unique_states':None,'count_exact':r['exact_matches']['count'],'velocity_sum_exact':r['exact_matches']['sum_velocities'],'representation':'O(1) for count/velocity; full distribution for other outputs'})
    return out

def run():
    return {'small_exact_comparison':compare(),'lambda_scaling':lambda_scaling(),
      'representations':{'count':'closed recurrence P_(t+1)=kP_t','velocity_sum':'V_(t+1)=kV_t+P_t*k(k-1)/2','position':'requires residue/velocity distribution','orientation':'requires side and crossing distribution','moments':'moment hierarchy does not close under modular wrap','generating_function':'exact but coefficient support grows with reachable states','transfer_operator':'exact sparse operator; size tracks reachable state space'},
      'any_preimage':'Count and velocity-sum outputs have trivial valid witnesses under public parameters; no hardness evidence.',
      'classification':'Some outputs are polynomial-size and easily invertible; position/orientation-dependent outputs remain distribution-sized under the tested exact method.'}
