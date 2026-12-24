"""Stage 9F.1 correctness audit; does not alter Stage 9F dynamics."""
from collections import Counter
from .branching_diverse import DState
from .branching_noise import exact_output, bounded_noise, verify, centered_distance, OUTPUTS
from .branching_compact import aggregate

def all_inputs(N):
    return [(DState(u1,s1,1),DState(u2,s2,2)) for u1 in range(N) for s1 in (-1,1) for u2 in range(N) for s2 in (-1,1)]

def audit_outputs(N=4,T=4):
    xs=all_inputs(N); result={}
    for name in OUTPUTS:
        counts=Counter(exact_output(x,N,T,name) for x in xs)
        result[name]={'distinct_outputs':len(counts),'preimage_counts':sorted(counts.values()),
          'min_preimages':min(counts.values()),'max_preimages':max(counts.values()),'mean_preimages':sum(counts.values())/len(counts),
          'all_inputs_same_output':len(counts)==1}
    return result

def noise_check(N=4,T=4,Bs=(0,1,4)):
    xs=all_inputs(N); out={}
    for name in OUTPUTS:
      rows=[]
      for B in Bs:
        z=exact_output(xs[0],N,T,name); y,e=bounded_noise(z,257,B,__import__('random').Random(9))
        assert all(abs(v)<=B for v in e)
        valid=sum(verify(y,exact_output(x,N,T,name),257,B) for x in xs)
        original_valid=verify(y,z,257,B)
        rows.append({'B':B,'noise':e,'candidates':valid,'examined':len(xs),'original_is_valid':original_valid,'random_guess_success':valid/len(xs),'exhaustive_success':valid>0,'exact_preimage_definition':'candidate equals z','approximate_definition':'max centered modular coordinate distance <= B'})
      out[name]=rows
    return out

def run():
    return {'pruning':{'active':False,'reason':'Stage 9F calls aggregate() without a pruning predicate; no threshold or elimination step runs','per_generation':'population is exactly doubled; eliminated=0'},'exact_output_audit':audit_outputs(),'noise_audit':noise_check(),'conclusion':'The 64-candidate result is correct for these outputs, but it is caused by complete output invariance, not by a verifier failure. Original-state recovery metric in Stage 9F compared incompatible representations and requires correction.'}
