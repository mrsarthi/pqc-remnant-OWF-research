#!/usr/bin/env python3
"""Toy pilot for multi-Remnant time-lock scheduling and a tiny lattice map.

IMPORTANT: This is NOT PaperCraft, NOT the Agrawal-Malavolta-Zhang lattice TLP,
and NOT a cryptographic implementation. It tests two narrow questions:
  1) What happens to attacker wall-clock time when branch challenges are
     independent, shared, or serially dependent?
  2) What does exhaustive precomputation do to a deliberately tiny instance
     of the exact binary lattice sequential-map shape f_A(x)=-A*G^{-1}(x) mod q?

All numbers are toy work units. They are not seconds or security estimates.
"""
from __future__ import annotations

import json
import random
import time
from collections import Counter
from pathlib import Path

SEED = 20261222
N = 3
Q = 16
ELL = 4
M = N * ELL
T_MAP = 1000
BRANCH_COUNTS = (1, 2, 5, 10, 20)
DELAY_UNITS = 10_000
ISSUE_GAP = 100


def binary_gadget(x: tuple[int, ...]) -> tuple[int, ...]:
    """Flatten each coordinate's exact ELL-bit binary decomposition."""
    bits: list[int] = []
    for value in x:
        if not (0 <= value < Q):
            raise ValueError("state coordinate outside Z_Q")
        bits.extend((value >> j) & 1 for j in range(ELL))
    return tuple(bits)


def build_matrix(rng: random.Random) -> tuple[tuple[int, ...], ...]:
    return tuple(tuple(rng.randrange(Q) for _ in range(M)) for _ in range(N))


def f_A(x: tuple[int, ...], A: tuple[tuple[int, ...], ...]) -> tuple[int, ...]:
    """Toy exact-map shape: f_A(x) = -A G^{-1}(x) mod Q."""
    u = binary_gadget(x)
    return tuple((-sum(A[i][j] * u[j] for j in range(M))) % Q for i in range(N))


def encode_state(index: int) -> tuple[int, ...]:
    vals = []
    for _ in range(N):
        vals.append(index % Q)
        index //= Q
    return tuple(vals)


def state_index(x: tuple[int, ...]) -> int:
    out, mul = 0, 1
    for v in x:
        out += v * mul
        mul *= Q
    return out


def lattice_toy_experiment() -> dict:
    rng = random.Random(SEED)
    A = build_matrix(rng)
    domain_size = Q ** N
    start = time.perf_counter()
    next_state = [state_index(f_A(encode_state(i), A)) for i in range(domain_size)]
    map_build_seconds = time.perf_counter() - start

    # Functional-graph decomposition: compute cycle/tail metadata for all states.
    start = time.perf_counter()
    status = [0] * domain_size  # 0 unseen, 1 on current walk, 2 complete
    depth = [0] * domain_size
    entry = [0] * domain_size
    cycle_id = [-1] * domain_size
    cycle_pos = [0] * domain_size
    cycles: list[list[int]] = []

    for root in range(domain_size):
        if status[root] == 2:
            continue
        path: list[int] = []
        position: dict[int, int] = {}
        cur = root
        while status[cur] == 0 and cur not in position:
            position[cur] = len(path)
            path.append(cur)
            cur = next_state[cur]
        if cur in position:
            cstart = position[cur]
            cyc = path[cstart:]
            cid = len(cycles)
            cycles.append(cyc)
            for pos, node in enumerate(cyc):
                status[node] = 2
                depth[node] = 0
                entry[node] = node
                cycle_id[node] = cid
                cycle_pos[node] = pos
            prefix = path[:cstart]
        else:
            prefix = path
        # Back-propagate any path nodes not already assigned.
        for node in reversed(prefix):
            nxt = next_state[node]
            status[node] = 2
            depth[node] = depth[nxt] + 1
            entry[node] = entry[nxt]
            cycle_id[node] = cycle_id[nxt]
    decomp_seconds = time.perf_counter() - start

    def fast_forward(state: int, steps: int) -> int:
        # Advance through the tail, then use the cycle index.
        cur = state
        remaining = steps
        while remaining and depth[cur] > 0:
            cur = next_state[cur]
            remaining -= 1
        if remaining:
            cyc = cycles[cycle_id[cur]]
            cur = cyc[(cycle_pos[cur] + remaining) % len(cyc)]
        return cur

    # Select distinct branch seeds and compare identical vs distinct histories.
    branch_rng = random.Random(SEED + 1)
    branch_states = branch_rng.sample(range(domain_size), k=20)
    output_counts = Counter(fast_forward(s, T_MAP) for s in branch_states)
    same_input_output = fast_forward(branch_states[0], T_MAP)
    repeated_input_outputs = [fast_forward(branch_states[0], T_MAP) for _ in range(20)]

    # Direct iteration vs precomputed functional-graph evaluation.
    direct_start = time.perf_counter()
    direct_values = []
    for s in branch_states:
        cur = s
        for _ in range(T_MAP):
            cur = next_state[cur]
        direct_values.append(cur)
    direct_seconds = time.perf_counter() - direct_start

    fast_start = time.perf_counter()
    fast_values = [fast_forward(s, T_MAP) for s in branch_states]
    fast_seconds = time.perf_counter() - fast_start
    assert direct_values == fast_values
    assert len(set(repeated_input_outputs)) == 1

    return {
        "scope": "Tiny integer-ring analogue of f_A(x)=-A G^{-1}(x) mod q; not PaperCraft parameters or implementation.",
        "parameters": {"n": N, "q": Q, "ell": ELL, "m": M, "domain_size": domain_size, "T": T_MAP, "seed": SEED},
        "matrix_A": [list(row) for row in A],
        "map_table_build_seconds": map_build_seconds,
        "functional_graph_precompute_seconds": decomp_seconds,
        "functional_graph_cycle_count": len(cycles),
        "largest_cycle_length": max(map(len, cycles)),
        "sampled_distinct_branch_inputs": len(branch_states),
        "distinct_outputs_after_T": len(set(direct_values)),
        "output_collision_count_among_20": 20 - len(set(direct_values)),
        "same_input_reuse": {
            "number_of_puzzles_sharing_same_f_input": 20,
            "distinct_fT_outputs": len(set(repeated_input_outputs)),
            "interpretation": "The same public sequential-function input produces the same result; one evaluation can be reused if several puzzles depend on it."
        },
        "timing": {
            "direct_20_inputs_seconds": direct_seconds,
            "precomputed_20_inputs_seconds": fast_seconds,
            "precomputation_included_seconds": map_build_seconds + decomp_seconds,
            "outputs_match": True
        },
        "warning": "This tiny finite domain is exhaustively precomputable. It demonstrates why toy parameters cannot support a hardness claim."
    }


def schedule_experiment() -> dict:
    """Abstract work scheduler: one puzzle costs DELAY_UNITS sequential work."""
    rows = []
    for count in BRANCH_COUNTS:
        issue_times = [i * ISSUE_GAP for i in range(count)]
        independent_workers = count  # attacker has one worker/pursuer per Remnant
        # Every independent challenge is solved by its assigned worker.
        independent_finish = max(t + DELAY_UNITS for t in issue_times)

        # One shared sequential-function input: compute the common chain once.
        shared_finish = DELAY_UNITS

        # One worker total, independent challenges scheduled FIFO.
        one_worker_finish = 0
        for issue in issue_times:
            start = max(issue, one_worker_finish)
            one_worker_finish = start + DELAY_UNITS

        # Nested/serial construction: puzzle i+1 is unavailable until i solves.
        nested_finish = 0
        for _ in range(count):
            nested_finish += DELAY_UNITS

        rows.append({
            "remnants": count,
            "independent_challenges_with_one_worker_per_remnant": {
                "workers": independent_workers,
                "all_futures_recovered_at_work_time": independent_finish,
                "work_units_total": count * DELAY_UNITS,
            },
            "same_shared_challenge_reused": {
                "distinct_sequential_evaluations": 1,
                "all_futures_recovered_at_work_time": shared_finish,
                "work_units_total": DELAY_UNITS,
            },
            "independent_challenges_one_worker_total": {
                "workers": 1,
                "all_futures_recovered_at_work_time": one_worker_finish,
                "work_units_total": count * DELAY_UNITS,
            },
            "nested_serial_dependency": {
                "workers_available": independent_workers,
                "all_futures_recovered_at_work_time": nested_finish,
                "work_units_total": count * DELAY_UNITS,
                "assumption": "Each next challenge is cryptographically unavailable until the previous one is solved. This is a design hypothesis, not guaranteed by a standard TLP.",
            },
        })
    return {
        "scope": "Abstract scheduling model. Work units are sequential iterations, not seconds or cryptographic benchmarks.",
        "assumptions": {
            "delay_per_challenge": DELAY_UNITS,
            "issue_gap": ISSUE_GAP,
            "attacker_workers": "one worker per Remnant for independent challenges",
            "all_workers_perfect": True,
        },
        "results": rows,
        "interpretation": [
            "Independent challenges do not multiply wall-clock delay when the attacker can assign one worker to each Remnant.",
            "A shared challenge input is worse: one solved chain can be reused across all dependent futures.",
            "A genuinely nested dependency creates serial delay, even with many workers, but the cryptographic construction must enforce that the next challenge is unavailable before the prior unlock.",
            "Sequential delay alone does not stop an attacker from following a currently observable particle; route/signaling leakage is a separate problem."
        ]
    }


def main() -> None:
    result = {
        "experiment": "Multi-Remnant TLP scheduling and tiny lattice-map pilot",
        "seed": SEED,
        "lattice_sequential_map_toy": lattice_toy_experiment(),
        "multi_remnant_scheduling": schedule_experiment(),
        "overall_limitations": [
            "No PaperCraft VDF proof system was implemented.",
            "No Agrawal-Malavolta-Zhang succinct randomized encoding or circular-LWE TLP was implemented.",
            "The tiny lattice map is exhaustively enumerable and has no cryptographic significance.",
            "The scheduling model tests parallelism/reuse logic only; it does not model physical pursuit or prove TLP security.",
            "The nested dependency is a proposed architecture that needs a formal composition and multi-instance security proof."
        ]
    }
    out = Path(__file__).with_name("remnant_tlp_multibranch_pilot_results.json")
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "lattice_toy": result["lattice_sequential_map_toy"],
        "schedule": result["multi_remnant_scheduling"],
        "results_file": str(out)
    }, indent=2))


if __name__ == "__main__":
    main()
