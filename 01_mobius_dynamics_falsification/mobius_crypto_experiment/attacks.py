from __future__ import annotations
from dataclasses import dataclass
from time import perf_counter
from typing import Callable
from .model import State, Params, step

@dataclass
class Cycle:
    transient: int
    period: int

def predecessors(target: State, params: Params) -> dict:
    points = [(u, side) for u in range(params.N) for side in (-1, 1)]
    states = [(a, b) for a in points for b in points]
    start = perf_counter()
    found = [s for s in states if step(s, params)[0] == target]
    return {'searched': len(states), 'predecessors': found,
            'runtime_seconds': perf_counter() - start}

def trajectory(initial: State, params: Params, count: int) -> list[dict]:
    state = initial; out = []
    for t in range(count):
        out.append({'t': t, 'state': state, 'collision': state[0] == state[1],
                    'relative_u': (state[0][0]-state[1][0]) % params.N})
        state, _ = step(state, params)
    return out

def cycle_detect(initial: State, params: Params) -> Cycle:
    seen = {}; state = initial; t = 0
    while state not in seen:
        seen[state] = t; state, _ = step(state, params); t += 1
    return Cycle(seen[state], t - seen[state])

def inverse_transition(state: State, params: Params) -> dict:
    # Every move is a permutation for integer speeds, so this is a useful
    # empirical check rather than an assumption about all future variants.
    return predecessors(state, params)

def algebraic_summary(initial: State, params: Params) -> dict:
    return {'relative_formula': 'r(t) = (r(0) + t*(s1-s2)) mod N',
            'relative_initial': (initial[0][0]-initial[1][0]) % params.N,
            'relative_velocity': (int(params.s1)-int(params.s2)) % params.N,
            'classification': 'finite modular affine recurrence; DEAD for cryptographic hardness'}

