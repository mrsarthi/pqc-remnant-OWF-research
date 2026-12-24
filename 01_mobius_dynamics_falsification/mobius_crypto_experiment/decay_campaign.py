"""Stage 4 isolated decay campaign; velocities remain the Version 0 baseline."""
from __future__ import annotations
from decimal import Decimal, getcontext
from fractions import Fraction
from math import log
import random
from .model import Params, step, collision

def exp_decay(A,k,t,precision=80):
    getcontext().prec=precision; return Decimal(str(A))*(-Decimal(str(k))*Decimal(t)).exp()
def power(A,p,t): return Decimal(str(A))/(Decimal(1)+Decimal(t))**Decimal(str(p))
def stretched(A,k,p,t,precision=80):
    getcontext().prec=precision; return Decimal(str(A))*(-Decimal(str(k))*(Decimal(t)**Decimal(str(p)))).exp()
def logistic(L,k,x0,t,precision=80):
    getcontext().prec=precision; L=Decimal(str(L)); k=Decimal(str(k)); x0=Decimal(str(x0))
    return L/(Decimal(1)+(L-x0)/x0*(-k*Decimal(t)).exp())

def model_value(name,A,k,t,precision=80):
    if name=='exponential': return exp_decay(A,k,t,precision)
    if name=='power_law': return power(A,k,t)
    if name=='stretched': return stretched(A,k,Decimal('1.5'),t,precision)
    if name=='logistic': return logistic(A,k,Decimal('0.1'),t,precision)
    raise ValueError(name)

def observations(name,A1,k1,A2,k2,steps=24,quantum=None,precision=80):
    vals=[(model_value(name,A1,k1,t,precision),model_value(name,A2,k2,t,precision)) for t in range(steps)]
    if quantum is not None: vals=[(a//Decimal(str(quantum))*Decimal(str(quantum)),b//Decimal(str(quantum))*Decimal(str(quantum))) for a,b in vals]
    return {'values':vals,'ordering':tuple(1 if a>b else 2 if b>a else 0 for a,b in vals),
            'survivor':tuple(1 if a>b else 2 if b>a else 0 for a,b in vals),
            'threshold_times':tuple(next((t for t,(a,b) in enumerate(vals) if a<Decimal('0.5')),None) for _ in (1,2))}

def analyze(name):
    cases=[(1,.1,1,.1),(2,.1,1,.1),(1,.2,1,.1),(2,.2,1,.05)]
    rows=[]
    for c in cases:
        o=observations(name,*c); rows.append({'parameters':c,'ordering_changes':sum(o['ordering'][i]!=o['ordering'][i-1] for i in range(1,len(o['ordering']))),'first_values':[str(x) for x in o['values'][:3]]})
    return {'family':name,'rows':rows,'symbolic_inversion': 't=-ln(y/A)/k' if name=='exponential' else 'monotonic inversion/root solving; parameters required','classification':'BROKEN for public parameters; ambiguity when parameters hidden'}

def collision_triggered(steps=24, mode='both'):
    p=Params(12,1,2); state=((0,1),(6,-1)); rates=[Decimal('.1'),Decimal('.1')]; history=[]; collisions=0
    for t in range(steps):
        hit=collision(state)
        if hit:
            collisions+=1
            if mode=='both': rates=[r+Decimal('.01') for r in rates]
            elif mode=='p1': rates[0]+=Decimal('.01')
            elif mode=='p2': rates[1]+=Decimal('.01')
            elif mode=='exchange': rates.reverse()
        history.append({'t':t,'state':state,'collision':hit,'rates':tuple(map(str,rates)),'collision_count':collisions})
        state,_=step(state,p)
    return history

def run():
    return {'independent':[analyze(n) for n in ('exponential','power_law','stretched','logistic')],
      'visibility_variants':{'public_parameters':'analytically invertible for monotone public families','hidden_A_k':'parameter ambiguity; no hardness claim'},
      'collision_triggered':{m:{'collisions':sum(x['collision'] for x in collision_triggered(mode=m)),'distinct_rate_states':len(set(tuple(x['rates']) for x in collision_triggered(mode=m)))} for m in ('both','p1','p2','exchange')},
      'numerics':{'implementation':'Decimal','precision_bits_approximate':80,'quantization':'explicit floor quantum','exact_models':'rational recurrence only; transcendental values are approximated with recorded precision'},
      'complexity':'Fixed-precision forward evaluation is polynomial in time horizon and precision; public exponential inversion is logarithmic/root evaluation.'}
