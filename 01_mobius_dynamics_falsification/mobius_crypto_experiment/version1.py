"""Version 1: observation and hidden-state reconstruction.

The public transition is exactly the Version 0 transition. Only the initial
two-particle state is hidden. Observations are finite windows of length T.
"""
from __future__ import annotations
from dataclasses import dataclass
from decimal import Decimal, getcontext
from collections import defaultdict
from time import perf_counter
from .model import Params, State, step, collision

MODES = ('full', 'longitudinal', 'collision_indicator', 'collision_times',
         'collision_decay_survivor')

@dataclass(frozen=True)
class ObservationConfig:
    steps: int = 24
    decay_A1: Decimal = Decimal('1')
    decay_A2: Decimal = Decimal('2')
    decay_k: Decimal = Decimal('0.1')
    precision: int = 50

def all_states(N: int):
    points = [(u, side) for u in range(N) for side in (-1, 1)]
    return [(a, b) for a in points for b in points]

def trajectory(initial: State, params: Params, steps: int):
    state = initial; out = []
    for t in range(steps):
        out.append(state)
        state, _ = step(state, params)
    return out

def _survivor(t: int, cfg: ObservationConfig) -> int:
    """Return particle with larger A_i exp(-k t); ties are recorded as 0."""
    getcontext().prec = cfg.precision
    y1 = cfg.decay_A1 * (-cfg.decay_k * Decimal(t)).exp()
    y2 = cfg.decay_A2 * (-cfg.decay_k * Decimal(t)).exp()
    return 1 if y1 > y2 else 2 if y2 > y1 else 0

def observe(initial: State, params: Params, mode: str, cfg=ObservationConfig()):
    if mode not in MODES: raise ValueError(mode)
    tr = trajectory(initial, params, cfg.steps)
    if mode == 'full': return tuple(tr)
    if mode == 'longitudinal': return tuple((a[0], b[0]) for a,b in tr)
    hits = tuple(t for t,s in enumerate(tr) if collision(s))
    if mode == 'collision_indicator': return tuple(t in hits for t in range(cfg.steps))
    if mode == 'collision_times': return hits
    return (hits, tuple(_survivor(t, cfg) for t in hits))

def observation_groups(params: Params, mode: str, cfg=ObservationConfig()):
    groups = defaultdict(list)
    for state in all_states(params.N):
        groups[observe(state, params, mode, cfg)].append(state)
    return dict(groups)

def reconstruct_bruteforce(observation, params: Params, mode: str, cfg=ObservationConfig()):
    return [s for s in all_states(params.N) if observe(s, params, mode, cfg) == observation]

def reconstruct_direct(observation, params: Params, mode: str, cfg=ObservationConfig()):
    """Direct reconstruction where the observation exposes t=0 positions.

    For collision-only modes, no stronger direct inversion is claimed: the
    exact candidate set is computed by the public finite-state model.
    """
    if mode == 'full': return [observation[0]]
    if mode == 'longitudinal':
        points = [(u, side) for u in range(params.N) for side in (-1, 1)]
        return [(a,b) for a in points for b in points
                if (a[0],b[0]) == observation[0]]
    return reconstruct_bruteforce(observation, params, mode, cfg)

def analyze_mode(params: Params, mode: str, cfg=ObservationConfig()):
    groups = observation_groups(params, mode, cfg)
    sizes = [len(v) for v in groups.values()]
    return {'mode': mode, 'N': params.N, 'steps': cfg.steps,
            'initial_states': len(all_states(params.N)),
            'distinct_observations': len(groups),
            'min_candidates': min(sizes), 'max_candidates': max(sizes),
            'mean_candidates': sum(sizes)/len(sizes),
            'uniquely_recoverable_states': sum(1 for v in groups.values() if len(v)==1),
            'ambiguous_observations': sum(1 for v in groups.values() if len(v)>1),
            'any_valid_state_recoverable': True,
            'bruteforce_cost_states_per_query': len(all_states(params.N)),
            'direct_method': 't=0 projection for full/longitudinal; finite enumeration otherwise'}

def scaling(params_list, mode, cfg=ObservationConfig()):
    rows=[]
    for p in params_list:
        start=perf_counter(); row=analyze_mode(p,mode,cfg)
        row['runtime_seconds']=perf_counter()-start; rows.append(row)
    return rows
