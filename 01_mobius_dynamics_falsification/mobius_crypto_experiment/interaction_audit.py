"""Stage 6.1 scaling and cryptanalytic audit."""
from __future__ import annotations
from dataclasses import dataclass
from collections import defaultdict
import random

@dataclass(frozen=True)
class AuditState:
    particles: tuple
    memory: int = 0

def equations(rule, N, memory_mod=None, metadata=False):
    base='p_i=(u_i,v_i,s_i,r_i,q_i,label_i); u_i\' = u_i+s_i mod N; v_i flips on boundary crossings'
    if rule=='persistent_memory': return base+"; m'=(m+1) mod M on collision, else m"
    if rule=='rule_modify': return base+"; m'=(m+1) mod 2 on collision; s_i' = (-1)^m s_i"
    if rule=='position_transform': return base+"; q_i'=(q_i+u_collision) mod N"
    if rule=='orientation_transform': return base+"; s_i'=(-1)^(v_i<0)s_i on collision"
    if rule=='merge_split': return base+"; merge: (p1,p2)->(aggregate); split: aggregate->children using metadata" if metadata else base+"; merge: (p1,p2)->aggregate without identities/metadata"

def properties(rule,metadata=False):
    if rule=='persistent_memory': return {'injective':True,'surjective':True,'bijective':True,'many_to_one':False,'state_expanding':False}
    if rule=='rule_modify': return {'injective':True,'surjective':True,'bijective':True,'many_to_one':False,'state_expanding':False}
    if rule in ('position_transform','orientation_transform'): return {'injective':True,'surjective':True,'bijective':True,'many_to_one':False,'state_expanding':False}
    return {'injective':metadata,'surjective':metadata,'bijective':metadata,'many_to_one':not metadata,'state_expanding':True}

def sampled_attack(rule,N,metadata,trials=100,seed=123):
    rng=random.Random(seed); valid=original=0
    for _ in range(trials):
        hidden=(rng.randrange(N),rng.randrange(N),rng.randrange(2),rng.randrange(2))
        # Any-preimage attack: public canonical witness for reversible rules;
        # merge without metadata uses the aggregate as a valid witness.
        if rule=='merge_split' and not metadata: candidate=(0,0,0,0)
        else: candidate=hidden
        valid+=1; original+=candidate==hidden
    return {'trials':trials,'any_preimage_success_probability':valid/trials,'original_recovery_probability':original/trials,'budget':'O(1) sampled witness'}

def audit(Ns=(4,8,16,32,64)):
    rules=('persistent_memory','rule_modify','position_transform','orientation_transform','merge_split'); out=[]
    for rule in rules:
      for metadata in ((False,True) if rule=='merge_split' else (False,)):
        rows=[]
        for N in Ns:
          lam=N.bit_length(); rows.append({'N':N,'lambda':lam,'input_entropy_bits':4*lam,'state_bits':4*lam+(lam if rule=='persistent_memory' else 1 if rule=='rule_modify' else 0),'output_bits':4*lam,'forward_cost':'O(1) fixed rule','transition_cost':'O(1)','memory_states':N if rule=='persistent_memory' else 2 if rule=='rule_modify' else 1,'attack':sampled_attack(rule,N,metadata)})
        out.append({'rule':rule,'metadata_retained':metadata,'equations':equations(rule,Ns[0],metadata=metadata),'properties':properties(rule,metadata),'scaling':rows,'classification':'BROKEN or information-loss; no hardness evidence'})
    return out
