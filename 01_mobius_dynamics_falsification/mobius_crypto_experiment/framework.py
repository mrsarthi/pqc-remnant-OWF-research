"""Scalable experiment contracts, manifests, and attack benchmarks."""
from __future__ import annotations
from dataclasses import dataclass, asdict
from time import perf_counter
import json, tracemalloc

@dataclass
class ArithmeticSpec:
    mathematical_domain: str = 'exact finite/integer'
    implementation_domain: str = 'Python int/Fraction'
    approximation_used: bool = False
    approximation_method: str | None = None
    error_bound: str | None = None
    precision_bits: int | None = None

@dataclass
class RandomnessSpec:
    visibility: str = 'none'
    seed_is_input: bool = False
    process_is_state: bool = False
    deterministic_given_seed: bool = True

@dataclass
class SecuritySpec:
    symbol: str = 'lambda'
    value: int = 0
    definition: str = ''

@dataclass
class ExperimentManifest:
    experiment_id: str
    version: str
    public_parameters: dict
    security: SecuritySpec
    state_model: dict
    observation: dict
    arithmetic: ArithmeticSpec
    randomness: RandomnessSpec
    complexity: dict
    properties: dict | None = None

    def as_dict(self):
        return asdict(self)

class Experiment:
    manifest: ExperimentManifest
    def sample_initial_state(self, rng): raise NotImplementedError
    def enumerate_initial_states(self, limit=None): raise NotImplementedError
    def validate_state(self, state): raise NotImplementedError
    def forward(self, state, rng=None): raise NotImplementedError
    def verify_preimage(self, candidate, observation): return self.forward(candidate) == observation
    def reconstruct_any(self, observation, budget=None): raise NotImplementedError
    def recover_original(self, observation, budget=None): raise NotImplementedError

def benchmark_attack(experiment: Experiment, attack: str, trials: int, rng, budget=None):
    successes=0; records=[]; total_evals=0
    for _ in range(trials):
        x=experiment.sample_initial_state(rng); y=experiment.forward(x)
        tracemalloc.start(); start=perf_counter()
        result=(experiment.reconstruct_any(y,budget) if attack=='any_preimage'
                else experiment.recover_original(y,budget))
        elapsed=perf_counter()-start; _,peak=tracemalloc.get_traced_memory(); tracemalloc.stop()
        candidate=result[0] if isinstance(result,list) and result else result
        valid=experiment.verify_preimage(candidate,y) if candidate is not None else False
        original=(candidate == x)
        successes += int(valid and (attack=='any_preimage' or original))
        records.append({'valid_preimage':valid,'original_recovered':original,
                        'runtime_seconds':elapsed,'peak_bytes':peak,
                        'evaluation_budget':budget})
        total_evals += 1
    return {'attack':attack,'trials':trials,'successes':successes,
            'success_probability':successes/trials if trials else 0,
            'records':records,'forward_evaluations':total_evals}

def write_manifest(path, manifest):
    with open(path,'w',encoding='utf8') as f: json.dump(manifest.as_dict(),f,indent=2,default=str)
