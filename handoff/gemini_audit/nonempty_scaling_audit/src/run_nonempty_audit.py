#!/usr/bin/env python3
"""Non-empty output analysis, scaling, history-uniqueness instrumentation, and attack comparison.

Does NOT modify model_source.py or GPT's files.
Saves raw results to handoff/gemini_audit/nonempty_scaling_audit/data/results.json.
"""
from __future__ import annotations

import importlib.util
import json
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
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


def pair_to_counts(pair: tuple) -> dict:
    c = {}
    for p in pair:
        c[p] = c.get(p, 0) + 1
    return c


def random_guess_nonempty(
    all_canonical: list[tuple],
    output_map: dict[tuple, tuple],
    nonempty_inputs: list[tuple],
    num_trials: int = 500,
    seed: int = 20261219,
) -> dict:
    rng = random.Random(seed)
    n_all = len(all_canonical)
    n_ne = len(nonempty_inputs)
    ne_counts = Counter(output_map[x] for x in nonempty_inputs)
    # If attacker guesses uniformly from ALL canonical inputs:
    # P(hit y) = |f^-1(y)| / n_all; E[guesses | y from NE] = (n_all / n_ne) * |Y_nonempty|
    expected_from_all = (n_all / n_ne) * len(ne_counts) if n_ne else None

    guesses_all = []
    for _ in range(num_trials):
        cx = nonempty_inputs[rng.randrange(n_ne)]
        ty = output_map[cx]
        g = 0
        while True:
            g += 1
            cand = all_canonical[rng.randrange(n_all)]
            if output_map[cand] == ty:
                break
        guesses_all.append(g)

    s = sorted(guesses_all)
    return {
        "num_trials": num_trials,
        "seed": seed,
        "predicted_expected_guesses_from_all": expected_from_all,
        "measured_mean": sum(s) / len(s),
        "measured_median": s[len(s) // 2],
        "measured_p90": s[int(0.90 * (len(s) - 1))],
        "measured_p99": s[int(0.99 * (len(s) - 1))],
        "measured_min": s[0],
        "measured_max": s[-1],
    }


def analyze_config(N: int, Q: int, D_MAX: int, T: int, num_trials: int = 500) -> dict:
    params = (N, Q, D_MAX, OFFSETS, EDGE_COSTS)
    states = initial_states(N, Q)
    n_states = len(states)
    n_ordered = n_states * n_states
    canonical = []
    output_map = {}
    nonempty_inputs = []

    t0 = time.perf_counter()
    for i, a in enumerate(states):
        for j in range(i, n_states):
            b = states[j]
            pair = (a, b)
            canonical.append(pair)
            out = encode_counts(model.run_aggregate(pair_to_counts(pair), T, params)["final_counts"])
            output_map[pair] = out
            if out:
                nonempty_inputs.append(pair)
    sweep_sec = time.perf_counter() - t0

    all_groups = Counter(output_map.values())
    ne_groups = Counter(output_map[p] for p in nonempty_inputs)
    ne_pre_counts = sorted(ne_groups.values())

    # Random-guess attack on non-empty targets (sampling from full canonical domain)
    rg_ne = random_guess_nonempty(canonical, output_map, nonempty_inputs, num_trials=num_trials)

    # Canonical exhaustive average cost for non-empty target (first match in canonical order)
    first_pos = {}
    for idx, p in enumerate(canonical, start=1):
        y = output_map[p]
        if y and y not in first_pos:
            first_pos[y] = idx
    exh_costs = [first_pos[output_map[p]] for p in nonempty_inputs]
    exh_mean = sum(exh_costs) / len(exh_costs) if exh_costs else None

    return {
        "N": N,
        "Q": Q,
        "D_MAX": D_MAX,
        "T": T,
        "single_states": n_states,
        "ordered_inputs": n_ordered,
        "canonical_unordered_inputs": len(canonical),
        "nonempty_canonical_inputs": len(nonempty_inputs),
        "nonempty_fraction": len(nonempty_inputs) / len(canonical),
        "distinct_total_outputs": len(all_groups),
        "distinct_nonempty_outputs": len(ne_groups),
        "ne_min_preimages_canonical": ne_pre_counts[0] if ne_pre_counts else 0,
        "ne_max_preimages_canonical": ne_pre_counts[-1] if ne_pre_counts else 0,
        "ne_mean_preimages_canonical": (len(nonempty_inputs) / len(ne_groups)) if ne_groups else 0,
        "canonical_sweep_seconds": sweep_sec,
        "exhaustive_mean_checks_nonempty": exh_mean,
        "random_guess_nonempty": rg_ne,
    }


def ancestry_experiment(N: int, Q: int, D_MAX: int, T: int, num_samples: int = 200, seed: int = 20261219) -> dict:
    """Instrument exact explicit_step rules externally to track particle histories without modifying model_source."""
    rng = random.Random(seed)
    states = initial_states(N, Q)

    total_final_particles = 0
    total_unique_final_states = 0
    colliding_state_instances = 0
    distinct_histories_collapsed = 0

    for _ in range(num_samples):
        a = states[rng.randrange(len(states))]
        b = states[rng.randrange(len(states))]
        # Each particle is (state, ancestry_tuple)
        particles = [(a, (("init0", a),)), (b, (("init1", b),))]
        for gen in range(T):
            by_pos = defaultdict(list)
            for item in particles:
                by_pos[item[0][0]].append(item)
            nxt = []
            for u in sorted(by_pos.keys()):
                grp = sorted(by_pos[u], key=lambda item: item[0])
                i = 0
                n = len(grp)
                while i + 1 < n:
                    p1, h1 = grp[i]
                    p2, h2 = grp[i + 1]
                    kids, _ = model.pair_children(u, p1[1], p1[2], p1[3], p2[1], p2[2], p2[3],
                                                  N, Q, D_MAX, OFFSETS, EDGE_COSTS)
                    for j, kid in enumerate(kids):
                        nxt.append((kid, (gen, "pair", j, h1, h2)))
                    i += 2
                if i < n:
                    p, h = grp[i]
                    kids, _ = model.single_particle_children(p[0], p[1], p[2], p[3],
                                                             N, Q, D_MAX, OFFSETS, EDGE_COSTS)
                    for j, kid in enumerate(kids):
                        nxt.append((kid, (gen, "single", j, h)))
            particles = nxt

        if not particles:
            continue
        by_state = defaultdict(set)
        for st, hist in particles:
            by_state[st].add(hist)
        total_final_particles += len(particles)
        total_unique_final_states += len(by_state)
        for st, hset in by_state.items():
            if len(hset) > 1:
                colliding_state_instances += 1
                distinct_histories_collapsed += len(hset)

    return {
        "N": N, "Q": Q, "D_MAX": D_MAX, "T": T,
        "num_samples": num_samples,
        "total_final_particles": total_final_particles,
        "total_unique_final_states": total_unique_final_states,
        "colliding_state_instances": colliding_state_instances,
        "distinct_histories_collapsed": distinct_histories_collapsed,
        "collision_rate_among_final_states": (colliding_state_instances / total_unique_final_states) if total_unique_final_states else 0.0,
    }


def main():
    configs = [
        (2, 7, 12, 2),
        (2, 7, 12, 3),
        (3, 7, 12, 2),
        (4, 7, 12, 2),
        (2, 15, 12, 2),
        (3, 15, 12, 2),
    ]
    exp124 = []
    for cfg in configs:
        print(f"Running non-empty & scaling analysis for N={cfg[0]}, Q={cfg[1]}, D={cfg[2]}, T={cfg[3]}...")
        exp124.append(analyze_config(*cfg, num_trials=500))

    print("Running Experiment 3: ancestry / history-uniqueness instrumentation...")
    ancestry = [
        ancestry_experiment(2, 7, 12, 2, num_samples=500),
        ancestry_experiment(3, 7, 12, 2, num_samples=500),
        ancestry_experiment(4, 15, 12, 3, num_samples=500),
    ]

    payload = {"nonempty_scaling_and_attacks": exp124, "ancestry_uniqueness": ancestry}
    out_path = OUT_DIR / "results.json"
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf8")
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
