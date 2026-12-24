#!/usr/bin/env python3
"""Attack the word-adjacency Hamiltonian-path relation in a fixed HRG reduction.

The cited HRG membership reduction defines items s_i=(u_i,u'_i), where u_i and
u'_i are equal-length binary strings, and declares an ordered adjacency i -> j
when u_i[l] == u'_j[l] for at least one coordinate l.

This script uses two sampling modes and then tries to recover ANY Hamiltonian
path. For L=1, it rejection-samples independent word pairs until the exact
Euler-trail condition holds. For L>=2, it samples independent random pairs
unconditionally; it does not filter samples based on attack success.

For L=1, the adjacency relation is exactly an Euler-trail problem on a
2-vertex directed multigraph: item i is an edge u'_i -> u_i. Hierholzer's
algorithm recovers a path in O(n).

For L>=2, we use a randomized insertion heuristic on the dense digraph. It is
an experimental heuristic, not a worst-case polynomial-time theorem.

This tests a natural random-input distribution for the reduction's semantic
Hamiltonian-path instance. It does not implement the entire grammar's graph
encoding, and it does not claim to cover every distribution induced by every
possible derivation sampler.
"""
from __future__ import annotations
import argparse
import csv
import time
from pathlib import Path
import numpy as np


def adjacency_matrix(U: np.ndarray, V: np.ndarray) -> np.ndarray:
    A = np.any(U[:, None, :] == V[None, :, :], axis=2)
    np.fill_diagonal(A, False)
    return A


def euler_trail_path(U: np.ndarray, V: np.ndarray):
    """Return item ordering whose successive items satisfy U[i]==V[j]."""
    n = len(U)
    # L=1. Each item i represents directed edge V[i] -> U[i].
    source = V[:, 0].astype(int)
    target = U[:, 0].astype(int)
    out = [[], []]
    bal = [0, 0]
    for edge_id, (s, t) in enumerate(zip(source, target)):
        out[s].append(edge_id)
        bal[s] += 1
        bal[t] -= 1

    if not (bal in ([0, 0], [1, -1], [-1, 1])):
        return None
    if bal == [1, -1]:
        start = 0
    elif bal == [-1, 1]:
        start = 1
    else:
        start = 0 if out[0] else 1

    # Hierholzer on the directed multigraph; each edge is a distinct item.
    stack_vertices = [start]
    stack_edges: list[int] = []
    reverse_edges: list[int] = []
    out_pos = [0, 0]
    while stack_vertices:
        v = stack_vertices[-1]
        if out_pos[v] < len(out[v]):
            e = out[v][out_pos[v]]
            out_pos[v] += 1
            stack_vertices.append(int(target[e]))
            stack_edges.append(e)
        else:
            stack_vertices.pop()
            if stack_edges:
                reverse_edges.append(stack_edges.pop())
    order = list(reversed(reverse_edges))
    if len(order) != n:
        return None
    # Verify exact adjacency relation.
    for a, b in zip(order, order[1:]):
        if U[a, 0] != V[b, 0]:
            return None
    return order


def insertion_path(A: np.ndarray, rng: np.random.Generator, max_restarts: int = 500):
    """Find a Hamiltonian path by randomized insertion; return path and attempts."""
    n = A.shape[0]
    for attempt in range(1, max_restarts + 1):
        perm = rng.permutation(n)
        a, b = int(perm[0]), int(perm[1])
        if not A[a, b]:
            if A[b, a]:
                a, b = b, a
            else:
                continue
        path = [a, b]
        success = True
        for raw in perm[2:]:
            v = int(raw)
            inserted = False
            if A[v, path[0]]:
                path.insert(0, v)
                inserted = True
            elif A[path[-1], v]:
                path.append(v)
                inserted = True
            else:
                gaps = list(range(1, len(path)))
                rng.shuffle(gaps)
                for i in gaps:
                    if A[path[i - 1], v] and A[v, path[i]]:
                        path.insert(i, v)
                        inserted = True
                        break
            if not inserted:
                success = False
                break
        if success and len(path) == n:
            return path, attempt
    return None, max_restarts


def sample_valid(U_rng, n: int, L: int, max_rejections: int = 100000):
    """Rejection sample strings whose adjacency digraph has a Hamilton path."""
    for rejected in range(max_rejections + 1):
        U = U_rng.integers(0, 2, size=(n, L), dtype=np.uint8)
        V = U_rng.integers(0, 2, size=(n, L), dtype=np.uint8)
        if L == 1:
            p = euler_trail_path(U, V)
            if p is not None:
                return U, V, rejected
        else:
            # For L>=2 do NOT condition the sample on the attack succeeding.
            # Return independent random pairs; the attacker is run only after
            # sampling in run(), so failures remain visible in the result file.
            return U, V, rejected
    raise RuntimeError("could not sample a valid instance within rejection budget")


def verify_path(A, path):
    return len(path) == A.shape[0] and len(set(path)) == A.shape[0] and all(A[a, b] for a, b in zip(path, path[1:]))


def run(output: Path, sizes, lengths, trials, seed):
    rows = []
    rng = np.random.default_rng(seed)
    for L in lengths:
        expected_p = 1.0 - 2.0 ** (-L)
        for n in sizes:
            for trial in range(trials):
                t0 = time.perf_counter()
                U, V, rejected = sample_valid(rng, n, L)
                A = adjacency_matrix(U, V)
                density = float(A.sum() / (n * (n - 1)))
                if L == 1:
                    t_attack = time.perf_counter()
                    path = euler_trail_path(U, V)
                    attempts = 1
                    attack_name = "Hierholzer-Euler-trail"
                else:
                    t_attack = time.perf_counter()
                    path, attempts = insertion_path(A, rng)
                    attack_name = "randomized-insertion-heuristic"
                attack_s = time.perf_counter() - t_attack
                total_s = time.perf_counter() - t0
                valid = path is not None and verify_path(A, path)
                rows.append({
                    "n": n, "string_length_L": L, "trial": trial,
                    "expected_edge_probability": expected_p,
                    "observed_directed_edge_density": density,
                    "rejected_samples_before_valid": rejected,
                    "attack": attack_name, "attack_attempts": attempts,
                    "attack_seconds": attack_s, "total_sample_plus_attack_seconds": total_s,
                    "path_found_and_verified": valid,
                })
                print(rows[-1], flush=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sizes", default="32,64,128,256")
    parser.add_argument("--lengths", default="1,2,3,4")
    parser.add_argument("--trials", type=int, default=10)
    parser.add_argument("--seed", type=int, default=2026122101)
    parser.add_argument("--output", default="data/hrg_word_adjacency_attack.csv")
    args = parser.parse_args()
    run(Path(args.output), [int(x) for x in args.sizes.split(",")],
        [int(x) for x in args.lengths.split(",")], args.trials, args.seed)
