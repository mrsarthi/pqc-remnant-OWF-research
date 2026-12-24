#!/usr/bin/env python3
"""Independent Cryptographic Red-Team Audit of the Full Population Model.

Does NOT modify GPT's files or the original particle dynamics.
Saves raw JSON results under handoff/gemini_audit/data/redteam_results.json.
"""
from __future__ import annotations

import importlib.util
import json
import random
import sys
import time
import tracemalloc
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
GPT_AUDIT = ROOT / "handoff" / "gpt_experiment" / "population_audit"
OUT_DIR = Path(__file__).resolve().parents[1] / "data"
OUT_DIR.mkdir(parents=True, exist_ok=True)

spec = importlib.util.spec_from_file_location("model_source", GPT_AUDIT / "model_source.py")
model = importlib.util.module_from_spec(spec)
sys.modules["model_source"] = model
spec.loader.exec_module(model)

OFFSETS = [1, 3, 5]
EDGE_COSTS = [1, 2, 3]


def encode_counts(counts: dict) -> tuple:
    return tuple(sorted((tuple(k), int(v)) for k, v in counts.items() if v))


def initial_states(N: int, Q: int) -> list[tuple]:
    return [(u, s, z, 0) for u in range(N) for s in (-1, 1) for z in range(Q + 1)]


def pair_to_counts(pair: tuple | list) -> dict:
    c = {}
    for p in pair:
        c[p] = c.get(p, 0) + 1
    return c


def run_random_guess_attack(
    ordered_inputs: list[tuple],
    output_map: dict[tuple, tuple],
    num_trials: int = 300,
    seed: int = 20261219,
) -> dict:
    rng = random.Random(seed)
    n_inputs = len(ordered_inputs)
    counts_by_out = Counter(output_map.values())
    n_outputs = len(counts_by_out)

    # Theoretical expected guesses (with replacement) for a uniformly chosen input x:
    # E[guesses] = sum_y P(y) * (1 / P(y)) = |Y| (number of distinct outputs)
    expected_with_replacement = float(n_outputs)

    guesses_list = []
    for _ in range(num_trials):
        challenge_x = ordered_inputs[rng.randrange(n_inputs)]
        target_y = output_map[challenge_x]
        guesses = 0
        while True:
            guesses += 1
            cand = ordered_inputs[rng.randrange(n_inputs)]
            if output_map[cand] == target_y:
                break
        guesses_list.append(guesses)

    guesses_sorted = sorted(guesses_list)
    mean_g = sum(guesses_list) / len(guesses_list)
    median_g = guesses_sorted[len(guesses_sorted) // 2]
    p95_g = guesses_sorted[int(0.95 * (len(guesses_sorted) - 1))]
    return {
        "num_trials": num_trials,
        "seed": seed,
        "predicted_expected_guesses_with_replacement": expected_with_replacement,
        "measured_mean_guesses": mean_g,
        "measured_median_guesses": median_g,
        "measured_p95_guesses": p95_g,
        "measured_min_guesses": guesses_sorted[0],
        "measured_max_guesses": guesses_sorted[-1],
    }


def audit_config(N: int, Q: int, D_MAX: int, T: int, verify_explicit: bool = True, num_rg_trials: int = 300) -> dict:
    params = (N, Q, D_MAX, OFFSETS, EDGE_COSTS)
    states = initial_states(N, Q)
    n_states = len(states)
    n_ordered = n_states * n_states
    n_unordered = n_states * (n_states + 1) // 2

    t0 = time.perf_counter()
    tracemalloc.start()

    # Use symmetry: explicit_step sorts by (u,s,z,d), so (a,b) and (b,a) are identical.
    unordered_outputs: dict[tuple, tuple] = {}
    ordered_outputs: dict[tuple, tuple] = {}
    explicit_matches = 0
    explicit_checks = 0
    midpoint_states = set()
    mid = T // 2

    for i, a in enumerate(states):
        for j in range(i, n_states):
            b = states[j]
            init_c = pair_to_counts((a, b))
            agg_out = encode_counts(model.run_aggregate(init_c, T, params)["final_counts"])
            unordered_outputs[(a, b)] = agg_out
            ordered_outputs[(a, b)] = agg_out
            if i != j:
                ordered_outputs[(b, a)] = agg_out

            mid_out = encode_counts(model.run_aggregate(init_c, mid, params)["final_counts"])
            midpoint_states.add(mid_out)

            if verify_explicit:
                exp_out = encode_counts(model.run_explicit([a, b], T, params)["final_counts"])
                explicit_checks += 1
                if exp_out == agg_out:
                    explicit_matches += 1

    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    elapsed = time.perf_counter() - t0

    groups = Counter(ordered_outputs.values())
    empty_key = tuple()
    empty_preimages = groups.get(empty_key, 0)
    sum_preimages = sum(groups.values())

    # Single forward simulation cost
    sample_pair = (states[0], states[-1])
    ft0 = time.perf_counter()
    for _ in range(50):
        model.run_aggregate(pair_to_counts(sample_pair), T, params)
    avg_forward_sec = (time.perf_counter() - ft0) / 50.0

    # Random-guess attack on ordered inputs
    ordered_list = list(ordered_outputs.keys())
    rg = run_random_guess_attack(ordered_list, ordered_outputs, num_trials=num_rg_trials)

    return {
        "N": N,
        "Q": Q,
        "D_MAX": D_MAX,
        "T": T,
        "initial_single_states": n_states,
        "ordered_inputs": n_ordered,
        "unordered_canonical_inputs": n_unordered,
        "distinct_outputs": len(groups),
        "empty_output_preimages": empty_preimages,
        "empty_output_fraction": empty_preimages / n_ordered,
        "sum_preimages": sum_preimages,
        "sum_matches_total": sum_preimages == n_ordered,
        "min_preimages": min(groups.values()),
        "max_preimages": max(groups.values()),
        "mean_preimages": n_ordered / len(groups),
        "top_5_output_preimage_counts": sorted(groups.values(), reverse=True)[:5],
        "midpoint_T": mid,
        "midpoint_distinct_states": len(midpoint_states),
        "explicit_vs_aggregate_checks": explicit_checks,
        "explicit_vs_aggregate_matches": explicit_matches,
        "all_explicit_match": explicit_checks == explicit_matches if verify_explicit else None,
        "canonical_sweep_seconds": elapsed,
        "peak_memory_bytes": peak_bytes,
        "avg_forward_seconds": avg_forward_sec,
        "random_guess_attack": rg,
    }


def main():
    # 1. Exact reproduction of GPT's 3 configurations
    gpt_configs = [
        (2, 7, 12, 2, True),
        (2, 7, 12, 3, True),
        (3, 7, 12, 2, True),
    ]
    # 2. Scaling configurations (higher T and higher N)
    scaling_configs = [
        (2, 7, 12, 4, False),
        (2, 7, 12, 6, False),
        (3, 7, 12, 3, False),
        (4, 7, 12, 2, False),
    ]

    results = {"gpt_reproduction": [], "scaling": []}
    for N, Q, D, T, verify in gpt_configs:
        print(f"Auditing GPT config N={N}, Q={Q}, D={D}, T={T}...")
        results["gpt_reproduction"].append(audit_config(N, Q, D, T, verify_explicit=verify, num_rg_trials=500))

    for N, Q, D, T, verify in scaling_configs:
        print(f"Auditing scaling config N={N}, Q={Q}, D={D}, T={T}...")
        results["scaling"].append(audit_config(N, Q, D, T, verify_explicit=verify, num_rg_trials=500))

    out_path = OUT_DIR / "redteam_results.json"
    out_path.write_text(json.dumps(results, indent=2), encoding="utf8")
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
