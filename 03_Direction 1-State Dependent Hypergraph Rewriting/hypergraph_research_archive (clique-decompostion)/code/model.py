"""Exact toy model for the state-dependent-topology A/B/C experiment.

This is a research diagnostic only, not a cryptographic construction.
Requires NumPy for vectorized exhaustive enumeration.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, Iterable, Tuple

import numpy as np


@dataclass(frozen=True)
class OutputMetrics:
    model: str
    n: int
    rounds: int
    domain_size: int
    distinct_outputs: int
    max_preimage_multiplicity: int
    collision_entropy_bits: float
    collision_sum_squares: int


def bit_mask(n: int) -> int:
    if n < 1:
        raise ValueError("n must be >= 1")
    return (1 << n) - 1


def rotate_left_bits(values: np.ndarray, n: int) -> np.ndarray:
    """Bit i of result equals bit i-1 (mod n) of input."""
    mask = np.uint64(bit_mask(n))
    return ((values << np.uint64(1)) & mask) | (values >> np.uint64(n - 1))


def rotate_right_bits(values: np.ndarray, n: int) -> np.ndarray:
    """Bit i of result equals bit i+1 (mod n) of input."""
    return (values >> np.uint64(1)) | ((values & np.uint64(1)) << np.uint64(n - 1))


def dynamic_step_scalar(x: int, g: int, n: int) -> Tuple[int, int]:
    """One synchronous update of the published toy rule, using Python ints."""
    mask = bit_mask(n)
    if x < 0 or x > mask or g < 0 or g > mask:
        raise ValueError("x and g must be n-bit nonnegative integers")

    x_next = 0
    g_next = 0
    for i in range(n):
        left = (x >> ((i - 1) % n)) & 1
        right = (x >> ((i + 1) % n)) & 1
        xi = (x >> i) & 1
        gi = (g >> i) & 1
        a = right if gi else left
        b = left if gi else right

        yi = xi ^ (left & right) ^ (gi & a)
        zi = gi ^ xi ^ (left & right) ^ (gi & b)
        x_next |= yi << i
        g_next |= zi << i

    return x_next & mask, g_next & mask


def fixed_step_vector(x: np.ndarray, n: int) -> np.ndarray:
    """Fixed-topology A update: x' = x XOR (left AND right), g is fixed at 0."""
    left = rotate_left_bits(x, n)
    right = rotate_right_bits(x, n)
    return x ^ (left & right)


def dynamic_step_vector(x: np.ndarray, g: np.ndarray, n: int) -> Tuple[np.ndarray, np.ndarray]:
    """Vectorized dynamic-topology update for arrays of n-bit states."""
    mask = np.uint64(bit_mask(n))
    left = rotate_left_bits(x, n)
    right = rotate_right_bits(x, n)
    not_g = (~g) & mask
    a = (left & not_g) | (right & g)
    b = (right & not_g) | (left & g)

    x_next = x ^ (left & right) ^ (g & a)
    g_next = g ^ x ^ (left & right) ^ (g & b)
    return x_next & mask, g_next & mask


def simulate_fixed(x: np.ndarray, n: int, rounds: int) -> np.ndarray:
    y = x.copy()
    for _ in range(rounds):
        y = fixed_step_vector(y, n)
    return y


def simulate_dynamic(x: np.ndarray, n: int, rounds: int) -> Tuple[np.ndarray, np.ndarray]:
    y = x.copy()
    g = np.zeros_like(x, dtype=np.uint64)
    for _ in range(rounds):
        y, g = dynamic_step_vector(y, g, n)
    return y, g


def summarize_outputs(outputs: np.ndarray, model: str, n: int, rounds: int) -> OutputMetrics:
    """Compute exact multiplicity statistics over the supplied complete domain."""
    _, counts = np.unique(outputs, return_counts=True)
    counts = counts.astype(np.int64, copy=False)
    sum_squares = int(np.sum(counts * counts, dtype=np.int64))
    domain_size = int(outputs.size)
    h2 = 2 * n - math.log2(sum_squares)
    return OutputMetrics(
        model=model,
        n=n,
        rounds=rounds,
        domain_size=domain_size,
        distinct_outputs=int(counts.size),
        max_preimage_multiplicity=int(counts.max()),
        collision_entropy_bits=h2,
        collision_sum_squares=sum_squares,
    )


def exhaustive_abc(n: int, rounds: int | None = None) -> Dict[str, OutputMetrics]:
    """Exhaustively evaluate A/B/C over all x in {0,1}^n.

    A: fixed topology (g is fixed at 0); output x_T.
    B: dynamic topology; output pair (x_T, g_T).
    C: same dynamic system; output x_T only (g_T erased).
    Initial topology state is g_0 = 0^n for B and C.
    """
    if not 1 <= n <= 31:
        raise ValueError("n must be in [1, 31] for the uint64 implementation")
    if rounds is None:
        rounds = n
    if rounds < 0:
        raise ValueError("rounds must be nonnegative")

    domain = np.arange(1 << n, dtype=np.uint64)
    out_a = simulate_fixed(domain, n, rounds)
    out_b_x, out_b_g = simulate_dynamic(domain, n, rounds)
    out_b = out_b_x | (out_b_g << np.uint64(n))
    out_c = out_b_x

    return {
        "A": summarize_outputs(out_a, "A", n, rounds),
        "B": summarize_outputs(out_b, "B", n, rounds),
        "C": summarize_outputs(out_c, "C", n, rounds),
    }


def full_transition_injectivity(n: int) -> Tuple[int, int, int]:
    """Exhaustively test F:(x,g)->(x',g') over all 2^(2n) states.

    Returns (state_count, distinct_outputs, maximum_fibre_size).
    Limited to n<=9 by default because the state space is 2^(2n).
    """
    if not 1 <= n <= 15:
        raise ValueError("n must be in [1, 15]; exhaustive state space is 2^(2n)")
    state_count = 1 << (2 * n)
    states = np.arange(state_count, dtype=np.uint64)
    mask = np.uint64(bit_mask(n))
    x = states & mask
    g = (states >> np.uint64(n)) & mask
    x_next, g_next = dynamic_step_vector(x, g, n)
    encoded = x_next | (g_next << np.uint64(n))
    _, counts = np.unique(encoded, return_counts=True)
    return state_count, int(counts.size), int(counts.max())
