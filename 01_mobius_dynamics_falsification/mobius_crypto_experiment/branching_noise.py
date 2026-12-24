"""Stage 9F controlled noise applied only to branching outputs."""
from __future__ import annotations
import random, math
from .branching_compact import aggregate, compact_outputs
from .branching_compact import sample_initial

OUTPUTS=('survivor_count','sum_positions','sum_velocities','orientation_counts','modular_vector','polynomial_moments')

def exact_output(initial,N,T,name):
    pop,_=aggregate(initial,N,T,2,'mobius'); o=compact_outputs(pop,N)
    value=o[name]
    if isinstance(value,tuple): return tuple(int(x) for x in value)
    return (int(value),)

def bounded_noise(z,q,B,rng,correlated=False):
    e=rng.randint(-B,B); return tuple((x+e)%q for x in z),tuple(e for _ in z)
def gaussian_noise(z,q,sigma,rng):
    es=tuple(round(rng.gauss(0,sigma)) for _ in z); return tuple((x+e)%q for x,e in zip(z,es)),es
def centered_distance(a,b,q):
    d=(a-b)%q; return min(d,q-d)
def verify(observed,candidate,q,B):
    return max(centered_distance(a,b,q) for a,b in zip(observed,candidate))<=B

def exhaustive_attack(observed,N,T,name,q,B):
    found=[]
    for u1 in range(N):
      for s1 in (-1,1):
       for u2 in range(N):
        for s2 in (-1,1):
         x=((u1,s1,1),(u2,s2,2))
         # Convert to the branching state sampler shape.
         from .branching_diverse import DState
         cand=exact_output((DState(u1,s1,1),DState(u2,s2,2)),N,T,name)
         if verify(observed,cand,q,B): found.append(x)
    return found

def run_trials(N=4,T=4,name='sum_positions',B=1,trials=50,seed=123):
    rng=random.Random(seed); any_success=0; orig=0; counts=[]
    for _ in range(trials):
        from .branching_diverse import DState
        x=sample_initial(N,rng); z=exact_output(x,N,T,name); y,e=bounded_noise(z,257,B,rng)
        c=exhaustive_attack(y,N,T,name,257,B); any_success+=bool(c); counts.append(len(c)); orig+=x in c
    return {'N':N,'T':T,'output':name,'noise':'bounded_integer','B':B,'trials':trials,'any_preimage_success':any_success/trials,'original_recovery_success':orig/trials,'mean_valid_preimages':sum(counts)/len(counts)}

def generic_noisy_linear(q=257,B=1):
    # Comparison only: public scalar equation b=a*s+e mod q, not called LWE.
    return {'definition':'b_i=<a_i,s>+e_i mod q, scalar comparison','q':q,'noise_bound':B,'classification':'known noisy linear structure; not evidence for branching hardness'}

def run():
    rows=[run_trials(name=n,B=b) for n in OUTPUTS for b in (0,1,4)]
    return {'models':rows,'gaussian_example':{'sigma':2,'trials':50,'distribution':'rounded Gaussian e=round(N(0,sigma)); public sigma'},'generic_control':generic_noisy_linear(),
      'verification':'centered modular coordinate distance <= B','classification':'No security or LWE claim; output noise creates ambiguity to be measured'}
