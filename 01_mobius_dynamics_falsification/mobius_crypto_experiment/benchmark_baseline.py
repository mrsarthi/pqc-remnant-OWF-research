from __future__ import annotations
import random
from .framework import *
from .model import Params
from .version1 import all_states, observe, ObservationConfig

class BaselineObservationExperiment(Experiment):
    def __init__(self,N=12,steps=24,mode='collision_times'):
        self.params=Params(N,1,2); self.cfg=ObservationConfig(steps); self.mode=mode
        self.manifest=ExperimentManifest('baseline-observation','1.0',{'N':N,'steps':steps,'mode':mode},
          SecuritySpec(value=max(1,N.bit_length()),definition='lambda=bit length of N'),
          {'geometry':'discrete Möbius','state_bits':f'{4*N.bit_length()} bits upper bound'},
          {'type':mode,'steps':steps},ArithmeticSpec(),RandomnessSpec(),
          {'forward_time_in_lambda':'O(steps)','forward_memory_in_lambda':'O(steps)','output_bits':'measured'})
    def sample_initial_state(self,rng): return ((rng.randrange(self.params.N),rng.choice((-1,1))), (rng.randrange(self.params.N),rng.choice((-1,1))))
    def enumerate_initial_states(self,limit=None):
        states=all_states(self.params.N)
        if limit is not None and len(states)>limit: raise ValueError('enumeration limit exceeded')
        return states
    def validate_state(self,state):
        return all(0<=p[0]<self.params.N and p[1] in (-1,1) for p in state)
    def forward(self,state,rng=None): return observe(state,self.params,self.mode,self.cfg)
    def reconstruct_any(self,observation,budget=None):
        for s in self.enumerate_initial_states(budget):
            if self.forward(s)==observation: return s
        return None
    def recover_original(self,observation,budget=None): return self.reconstruct_any(observation,budget)

def main():
    e=BaselineObservationExperiment(); rng=random.Random(12345)
    result={'manifest':e.manifest.as_dict(),
            'any_preimage':benchmark_attack(e,'any_preimage',20,rng),
            'original_state':benchmark_attack(e,'original_state',20,rng)}
    import json; print(json.dumps(result,indent=2,default=str))
if __name__=='__main__': main()
