from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction
from typing import Tuple

Point = Tuple[int, int]
State = Tuple[Point, Point]

@dataclass(frozen=True)
class Params:
    N: int = 12
    s1: Fraction = Fraction(1)
    s2: Fraction = Fraction(2)

def move(point: Point, speed: int, N: int) -> tuple[Point, int]:
    """Exact integer move; divmod gives correct behavior for negative speeds."""
    u, side = point
    wraps, new_u = divmod(u + speed, N)
    flips = abs(wraps) % 2
    new_side = -side if flips else side
    return (new_u, new_side), flips

def step(state: State, params: Params) -> tuple[State, int]:
    p1, f1 = move(state[0], int(params.s1), params.N)
    p2, f2 = move(state[1], int(params.s2), params.N)
    return (p1, p2), f1 + f2

def collision(state: State) -> bool:
    # Deliberately the canonical-state definition requested by the experiment.
    return state[0] == state[1]

def relative_u(state: State, N: int) -> int:
    return (state[0][0] - state[1][0]) % N

def symbolic(state: State) -> str:
    return ''.join('+' if p[1] == 1 else '-' for p in state)

