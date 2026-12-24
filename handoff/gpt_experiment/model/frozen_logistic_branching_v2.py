#!/usr/bin/env python3
"""Independent toy experiment for logistic-map-driven graph branching/pruning.

This is a clean-room prototype based on the user's described Stage 9I rules.
It is NOT a verification of the user's separate Windows implementation.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal, getcontext
from fractions import Fraction
from math import log, log2
from random import Random
from typing import Dict, Iterable, List, Tuple
import json
import platform
import statistics
import time
import tracemalloc

# -----------------------------
# Exact fixed-point logistic map
# -----------------------------

def logistic_fixed(x: int, p: int, a: int, b: int) -> int:
    """floor((a/b) * x*(Q-x)/Q), where Q=2**p and 0<=x<=Q."""
    Q = 1 << p
    if not (0 <= x <= Q):
        raise ValueError("x outside fixed-point interval")
    if a < 0 or b <= 0 or a > 4 * b:
        raise ValueError("Require 0 <= a/b <= 4")
    return (a * x * (Q - x)) // (b * Q)


def functional_graph_stats(p: int, a: int, b: int) -> dict:
    """Exhaustive functional graph analysis for fixed-point logistic map."""
    Q = 1 << p
    size = Q + 1
    nxt = [logistic_fixed(x, p, a, b) for x in range(size)]
    indeg = [0] * size
    for y in nxt:
        indeg[y] += 1
    indeg_hist = Counter(indeg)
    max_indeg = max(indeg)
    distinct_images = len(set(nxt))

    # Kahn peeling isolates all directed cycle vertices in a functional graph.
    work = indeg[:]
    queue = [i for i, d in enumerate(work) if d == 0]
    head = 0
    while head < len(queue):
        u = queue[head]
        head += 1
        v = nxt[u]
        work[v] -= 1
        if work[v] == 0:
            queue.append(v)
    on_cycle = [work[i] > 0 for i in range(size)]

    seen = [False] * size
    cycle_lengths = []
    for i in range(size):
        if on_cycle[i] and not seen[i]:
            cur = i
            length = 0
            while not seen[cur]:
                seen[cur] = True
                length += 1
                cur = nxt[cur]
            cycle_lengths.append(length)

    # Exact max transient by memoized path walks.
    transient = [-1] * size
    for i in range(size):
        if on_cycle[i]:
            transient[i] = 0
    for i in range(size):
        if transient[i] >= 0:
            continue
        path = []
        pos = {}
        cur = i
        while transient[cur] < 0 and cur not in pos:
            pos[cur] = len(path)
            path.append(cur)
            cur = nxt[cur]
        if transient[cur] >= 0:
            base = transient[cur]
            for node in reversed(path):
                base += 1
                transient[node] = base
        else:
            cyc_start = pos[cur]
            cycle_len = len(path) - cyc_start
            for node in path[cyc_start:]:
                transient[node] = 0
            base = 0
            for node in reversed(path[:cyc_start]):
                base += 1
                transient[node] = base
    return {
        "p": p, "Q": Q, "domain_size": size,
        "distinct_images": distinct_images,
        "max_indegree": max_indeg,
        "indegree_histogram": {str(k): v for k, v in sorted(indeg_hist.items())},
        "cycle_count": len(cycle_lengths),
        "cycle_lengths": sorted(cycle_lengths),
        "max_cycle_length": max(cycle_lengths, default=0),
        "max_transient_length": max(transient, default=0),
        "periodic_fraction": sum(on_cycle) / size,
    }


def sampled_cycle_stats(p: int, a: int, b: int, seed: int = 1234,
                        samples: int = 300, step_cap: int = 200_000) -> dict:
    """Sampled cycle detection for larger fixed-point domains (not exhaustive)."""
    Q = 1 << p
    rng = Random(seed)
    transients, periods, capped = [], [], 0
    for _ in range(samples):
        x0 = rng.randrange(Q + 1)
        seen = {}
        x = x0
        t = 0
        while x not in seen and t < step_cap:
            seen[x] = t
            x = logistic_fixed(x, p, a, b)
            t += 1
        if x in seen:
            transients.append(seen[x])
            periods.append(t - seen[x])
        else:
            capped += 1
    return {
        "p": p, "samples": samples, "step_cap": step_cap,
        "capped_without_cycle": capped,
        "transient_min": min(transients) if transients else None,
        "transient_median": statistics.median(transients) if transients else None,
        "transient_max": max(transients) if transients else None,
        "period_min": min(periods) if periods else None,
        "period_median": statistics.median(periods) if periods else None,
        "period_max": max(periods) if periods else None,
    }

# -----------------------------
# Graph definitions
# -----------------------------

@dataclass(frozen=True)
class Edge:
    edge_id: int
    destination: int


def mobius_neighbours(vertex: int, N: int) -> List[Edge]:
    """Discrete 2xN Mobius ladder: forward, backward (twisted at seam), rung."""
    lane = vertex // N
    u = vertex % N
    # lane 0 means +1; lane 1 means -1
    fwd = (u + 1, lane) if u < N - 1 else (0, 1 - lane)
    bwd = (u - 1, lane) if u > 0 else (N - 1, 1 - lane)
    rung = (u, 1 - lane)
    encode = lambda pair: pair[0] + N * pair[1]
    return [Edge(0, encode(fwd)), Edge(1, encode(bwd)), Edge(2, encode(rung))]


def simple_cycle_neighbours(vertex: int, N: int) -> List[Edge]:
    """True simple directed cycle with two outgoing choices: forward/backward."""
    V = 2 * N
    return [Edge(0, (vertex + 1) % V),
            Edge(1, (vertex - 1) % V)]


def degree_matched_circulant_neighbours(vertex: int, N: int) -> List[Edge]:
    """A separate 3-out directed circulant control, not graph-isomorphic to Mobius ladder by construction."""
    V = 2 * N
    return [Edge(0, (vertex + 1) % V),
            Edge(1, (vertex + 2) % V),
            Edge(2, (vertex + 4) % V)]

# State key: (vertex, logistic_fixed_value, accumulated_decay)
State = Tuple[int, int, int]
Population = Dict[State, int]


def route_offset(src: int, dst: int, edge_id: int, Q: int) -> int:
    # Public deterministic edge-dependent offset; deliberately not a history ID.
    return (1 + 17 * dst + 29 * src + 13 * edge_id) % (Q + 1)


def edge_cost(src: int, dst: int, edge_id: int) -> int:
    # Public nonuniform positive integer cost.
    return 1 + ((3 * src + 5 * dst + 7 * edge_id) % 5)


def advance_child(state: State, edge: Edge, p: int, a: int, b: int) -> State:
    src, X, decay = state
    Q = 1 << p
    delta = route_offset(src, edge.destination, edge.edge_id, Q)
    shifted = (X + delta) % (Q + 1)
    X_next = logistic_fixed(shifted, p, a, b)
    d_next = decay + edge_cost(src, edge.destination, edge.edge_id)
    return (edge.destination, X_next, d_next)


def run_population(initial: Iterable[State], N: int, T: int, p: int,
                   a: int, b: int, theta_num: int, theta_den: int,
                   decay_limit: int, geometry: str,
                   aggregate: bool = True) -> dict:
    """Run all-route branching; pruning after logistic update and decay update.

    Keep child iff X/Q >= theta_num/theta_den AND decay < decay_limit.
    Population multiplicities are preserved.
    """
    Q = 1 << p
    if geometry == "mobius":
        neighbours = lambda v: mobius_neighbours(v, N)
    elif geometry == "simple_cycle":
        neighbours = lambda v: simple_cycle_neighbours(v, N)
    elif geometry == "circulant3":
        neighbours = lambda v: degree_matched_circulant_neighbours(v, N)
    else:
        raise ValueError(geometry)

    pop: Population = Counter(initial)
    generation_log = []
    for t in range(1, T + 1):
        pre_branch_count = sum(pop.values())
        children: Population = Counter()
        generated = 0
        pruned_logistic = 0
        pruned_decay = 0
        for state, mult in pop.items():
            for edge in neighbours(state[0]):
                child = advance_child(state, edge, p, a, b)
                generated += mult
                Xc = child[1]
                dc = child[2]
                if Xc * theta_den < theta_num * Q:
                    pruned_logistic += mult
                    continue
                if dc >= decay_limit:
                    pruned_decay += mult
                    continue
                children[child] += mult
        pop = children
        generation_log.append({
            "generation": t,
            "population_before_branching": pre_branch_count,
            "generated_children": generated,
            "population_after_pruning": sum(pop.values()),
            "unique_states_after_pruning": len(pop),
            "pruned_by_logistic": pruned_logistic,
            "pruned_by_decay": pruned_decay,
            "pruned_total": pruned_logistic + pruned_decay,
            "min_decay": min((s[2] for s in pop), default=None),
            "max_decay": max((s[2] for s in pop), default=None),
            "min_X": min((s[1] for s in pop), default=None),
            "max_X": max((s[1] for s in pop), default=None),
        })
        if not pop:
            # Further generations remain empty.
            break
    final_population = sorted((list(s) + [m] for s, m in pop.items()))
    return {
        "final_population": final_population,
        "final_particle_count": sum(pop.values()),
        "final_unique_state_count": len(pop),
        "generation_log": generation_log,
    }


def explicit_run(initial: Iterable[State], N: int, T: int, p: int,
                 a: int, b: int, theta_num: int, theta_den: int,
                 decay_limit: int, geometry: str) -> dict:
    """Explicit multiset list reference implementation."""
    Q = 1 << p
    if geometry == "mobius":
        neighbours = mobius_neighbours
    elif geometry == "simple_cycle":
        neighbours = simple_cycle_neighbours
    elif geometry == "circulant3":
        neighbours = degree_matched_circulant_neighbours
    else:
        raise ValueError(geometry)
    particles = list(initial)
    logs = []
    for t in range(1, T + 1):
        before = len(particles)
        next_particles = []
        gen = 0
        pl = pd = 0
        for state in particles:
            for edge in neighbours(state[0], N):
                gen += 1
                child = advance_child(state, edge, p, a, b)
                if child[1] * theta_den < theta_num * Q:
                    pl += 1
                    continue
                if child[2] >= decay_limit:
                    pd += 1
                    continue
                next_particles.append(child)
        particles = next_particles
        logs.append({
            "generation": t,
            "population_before_branching": before,
            "generated_children": gen,
            "population_after_pruning": len(particles),
            "pruned_by_logistic": pl,
            "pruned_by_decay": pd,
            "pruned_total": pl + pd,
        })
        if not particles:
            break
    counter = Counter(particles)
    return {
        "final_population": sorted((list(s) + [m] for s, m in counter.items())),
        "final_particle_count": len(particles),
        "final_unique_state_count": len(counter),
        "generation_log": logs,
    }


def sample_initial_population(N: int, p: int, rng: Random) -> List[State]:
    Q = 1 << p
    return [
        (rng.randrange(2 * N), rng.randrange(Q + 1), 0),
        (rng.randrange(2 * N), rng.randrange(Q + 1), 0),
    ]


def summarize_pruning_runs(geometry: str, N: int, T: int, p: int,
                           a: int, b: int, theta_num: int, theta_den: int,
                           decay_limit: int, trials: int = 80, seed: int = 20261214) -> dict:
    rng = Random(seed)
    survivor_counts = []
    pruned_counts = []
    selective_runs = 0
    empty_runs = 0
    any_pruning_runs = 0
    avg_unique = []
    per_gen = [Counter() for _ in range(T)]
    for _ in range(trials):
        initial = sample_initial_population(N, p, rng)
        out = run_population(initial, N, T, p, a, b, theta_num, theta_den,
                             decay_limit, geometry, aggregate=True)
        survivor_counts.append(out["final_particle_count"])
        avg_unique.append(out["final_unique_state_count"])
        if out["final_particle_count"] == 0:
            empty_runs += 1
        total_pruned = sum(g["pruned_total"] for g in out["generation_log"])
        if total_pruned:
            any_pruning_runs += 1
        if any(g["pruned_total"] > 0 and g["population_after_pruning"] > 0
               for g in out["generation_log"]):
            selective_runs += 1
        pruned_counts.append(total_pruned)
        for g in out["generation_log"]:
            idx = g["generation"] - 1
            per_gen[idx]["runs"] += 1
            per_gen[idx]["generated"] += g["generated_children"]
            per_gen[idx]["survivors"] += g["population_after_pruning"]
            per_gen[idx]["pruned"] += g["pruned_total"]
    return {
        "geometry": geometry,
        "N": N, "T": T, "p": p, "r": f"{a}/{b}",
        "theta": f"{theta_num}/{theta_den}",
        "decay_limit": decay_limit,
        "trials": trials,
        "mean_final_particles": statistics.mean(survivor_counts),
        "median_final_particles": statistics.median(survivor_counts),
        "max_final_particles": max(survivor_counts),
        "empty_population_trials": empty_runs,
        "trials_with_any_pruning": any_pruning_runs,
        "trials_with_selective_pruning": selective_runs,
        "mean_total_pruned": statistics.mean(pruned_counts),
        "mean_final_unique_states": statistics.mean(avg_unique),
        "per_generation_means": [
            {
                "generation": i + 1,
                "mean_generated": per_gen[i]["generated"] / per_gen[i]["runs"] if per_gen[i]["runs"] else 0,
                "mean_survivors": per_gen[i]["survivors"] / per_gen[i]["runs"] if per_gen[i]["runs"] else 0,
                "mean_pruned": per_gen[i]["pruned"] / per_gen[i]["runs"] if per_gen[i]["runs"] else 0,
            } for i in range(T)
        ],
    }

# -----------------------------
# Exact and numerical diagnostics
# -----------------------------

def rational_growth(r: Fraction, x0: Fraction, steps: int = 16) -> list:
    x = x0
    rows = []
    for t in range(steps + 1):
        rows.append({
            "t": t,
            "numerator_bits": x.numerator.bit_length(),
            "denominator_bits": x.denominator.bit_length(),
            "value_decimal": str(Decimal(x.numerator) / Decimal(x.denominator)),
        })
        x = r * x * (1 - x)
    return rows


def lyapunov_estimate(r: float, x0: float, steps: int = 100_000, burn: int = 1_000) -> float:
    x = x0
    total = 0.0
    count = 0
    for t in range(steps + burn):
        deriv = abs(r * (1.0 - 2.0 * x))
        x = r * x * (1.0 - x)
        if t >= burn:
            if deriv == 0:
                return float("-inf")
            total += log(deriv)
            count += 1
    return total / count


def compact_output(population: List[List[int]]) -> dict:
    # Rows: [vertex, X, decay, multiplicity]
    count = sum(row[3] for row in population)
    return {
        "particle_count": count,
        "unique_state_count": len(population),
        "sum_vertex": sum(row[0] * row[3] for row in population),
        "sum_X": sum(row[1] * row[3] for row in population),
        "sum_decay": sum(row[2] * row[3] for row in population),
        "orientation_counts": None,  # orientation is encoded in vertex for graph-specific decoding
    }


def main() -> None:
    getcontext().prec = 80
    started = time.perf_counter()
    report = {
        "title": "Independent v2 logistic-map-driven multi-route branching/pruning prototype",
        "date": "2026-12-14",
        "scope_note": "Clean-room model based on the user-shared Stage 9I specification; not a run of the user's Windows implementation.",
        "model": {
            "graphs": {
                "mobius": "2xN Mobius ladder: forward, backward with side flip at seam, and transverse rung",
                "simple_cycle": "2N-cycle with forward/backward routes (out-degree 2)",
            "circulant3": "2N-vertex directed circulant control with +1,+2,+4 routes (out-degree 3)",
            },
            "initial_population": 2,
            "branching": "every particle creates one child per outgoing edge (degree 3)",
            "route_offset": "(1 + 17*destination + 29*source + 13*edge_id) mod (Q+1)",
            "logistic_fixed_point": "floor(a*X*(Q-X)/(b*Q)), Q=2^p",
            "edge_cost": "1 + ((3*source + 5*destination + 7*edge_id) mod 5)",
            "decay": "integer accumulated edge cost",
            "pruning": "keep iff X/Q >= theta and accumulated_decay < D",
            "population_semantics": "multiset; aggregation key is (vertex, X, decay), multiplicities preserved",
        },
    }

    # Logistic map state-space diagnostics.
    regimes = [(2.8, 14, 5), (3.2, 16, 5), (4.0, 4, 1)]
    regime_rows = []
    for r_float, a, b in regimes:
        row = {"r": r_float, "a": a, "b": b,
               "lyapunov_estimate_double": lyapunov_estimate(r_float, 0.123456789),
               "known_mathematical_regime": {
                   2.8: "stable fixed point for the standard logistic map",
                   3.2: "stable period-2 regime for the standard logistic map",
                   4.0: "chaotic reference case; typical Lyapunov exponent ln(2)"
               }[r_float]}
        row["fixed_point_graph_p8"] = functional_graph_stats(8, a, b)
        row["fixed_point_graph_p12"] = functional_graph_stats(12, a, b)
        regime_rows.append(row)
    report["logistic_diagnostics"] = regime_rows

    # Sample larger precision cycles for r=4, not exhaustive.
    report["sampled_large_precision_cycles_r4"] = [
        sampled_cycle_stats(p, 4, 1, seed=20261214 + p, samples=250, step_cap=100_000)
        for p in (16, 24, 32)
    ]

    # Exact rational arithmetic growth for r=4, x0=1/3.
    report["exact_rational_growth_r4_x0_1_3"] = rational_growth(Fraction(4, 1), Fraction(1, 3), steps=18)
    report["r4_math_facts"] = {
        "identity": "If x=sin(pi*u)^2, then 4x(1-x)=sin(2*pi*u)^2.",
        "inverse": "x_prev=(1 ± sqrt(1-y))/2; at most two real predecessors in [0,1].",
        "meaning": "The r=4 real logistic map has an explicit two-branch inverse; chaos alone is not one-wayness."
    }

    # Fixed threshold sweep on a small but nontrivial experiment, across both graph controls.
    N, T, p = 12, 6, 8
    sweep = []
    # r=4 fixed-point map, thresholds and decay limits deliberately span empty/selective/no-prune regions.
    for geometry in ("mobius", "simple_cycle", "circulant3"):
        for theta_num, theta_den in ((0, 1), (1, 4), (1, 2), (3, 4)):
            for D in (8, 12, 16, 24):
                sweep.append(summarize_pruning_runs(
                    geometry, N, T, p, 4, 1, theta_num, theta_den, D,
                    trials=80, seed=20261214 + theta_num * 100 + D + {"mobius": 0, "simple_cycle": 10000, "circulant3": 20000}[geometry]
                ))
    report["threshold_sweep"] = sweep

    # Compare r regimes with a configuration selected a priori (not optimised on outcome).
    regime_sweep = []
    for geometry in ("mobius", "simple_cycle", "circulant3"):
        for r_float, a, b in regimes:
            for theta_num, theta_den, D in ((1, 2, 16), (1, 4, 16), (3, 4, 16)):
                regime_sweep.append(summarize_pruning_runs(
                    geometry, N, T, p, a, b, theta_num, theta_den, D,
                    trials=80, seed=777 + a * 13 + theta_num * 19 + D + {"mobius": 0, "simple_cycle": 9000, "circulant3": 18000}[geometry]
                ))
    report["regime_comparison"] = regime_sweep

    # Explicit vs aggregated exact equality on reproducible small cases.
    rng = Random(987654321)
    parity_checks = []
    for geometry in ("mobius", "simple_cycle", "circulant3"):
        for p_small in (4, 6, 8):
            for case in range(20):
                initial = sample_initial_population(N=6, p=p_small, rng=rng)
                kwargs = dict(N=6, T=5, p=p_small, a=4, b=1,
                              theta_num=1, theta_den=2, decay_limit=13,
                              geometry=geometry)
                agg = run_population(initial, aggregate=True, **kwargs)
                exp = explicit_run(initial, **kwargs)
                parity_checks.append({
                    "geometry": geometry, "p": p_small, "case": case,
                    "identical_final_population": agg["final_population"] == exp["final_population"],
                    "identical_final_particle_count": agg["final_particle_count"] == exp["final_particle_count"],
                })
    report["explicit_aggregation_validation"] = {
        "cases": len(parity_checks),
        "all_exact_matches": all(x["identical_final_population"] and x["identical_final_particle_count"] for x in parity_checks),
        "details": parity_checks,
    }

    # Small input sensitivity and output distribution audit.
    # N=4 -> 8 vertices; p=3 -> 9 logistic states. Two ordered initial particles => 72^2=5184 inputs.
    small_outputs = {}
    N_small, p_small, T_small = 4, 3, 4
    Q_small = 1 << p_small
    for geometry in ("mobius", "simple_cycle", "circulant3"):
        output_counts = Counter()
        full_counts = Counter()
        total_inputs = (2 * N_small * (Q_small + 1)) ** 2
        for v1 in range(2 * N_small):
            for X1 in range(Q_small + 1):
                for v2 in range(2 * N_small):
                    for X2 in range(Q_small + 1):
                        initial = [(v1, X1, 0), (v2, X2, 0)]
                        out = run_population(initial, N_small, T_small, p_small,
                                             4, 1, 1, 2, 11, geometry)
                        stats = compact_output(out["final_population"])
                        key = (stats["particle_count"], stats["unique_state_count"],
                               stats["sum_vertex"], stats["sum_X"], stats["sum_decay"])
                        output_counts[key] += 1
                        full_counts[tuple(tuple(row) for row in out["final_population"])] += 1
        vals = list(output_counts.values())
        full_vals = list(full_counts.values())
        small_outputs[geometry] = {
            "N": N_small, "p": p_small, "T": T_small,
            "initial_particle_state_count": 2 * N_small * (Q_small + 1),
            "ordered_two_particle_inputs": total_inputs,
            "distinct_compact_outputs": len(output_counts),
            "max_compact_output_preimages": max(vals),
            "mean_compact_output_preimages": statistics.mean(vals),
            "distinct_full_population_outputs": len(full_counts),
            "max_full_population_preimages": max(full_vals),
            "min_entropy_uniform_input_bits": 2 * log2(2 * N_small * (Q_small + 1)),
        }
    report["small_input_distribution_audit"] = small_outputs

    report["complexity_notes"] = {
        "explicit_tree": "With branching degree d and no pruning, raw histories grow as P0*d^T; explicit evaluation is exponential in T when T scales with lambda.",
        "aggregated_dp": "Exact aggregation costs at least the number of reachable (vertex, X, decay) states times outgoing degree; polynomial scaling has not been established.",
        "fixed_point_logistic": "For each fixed p the map is a finite deterministic function and therefore eventually periodic. This does not imply that its cycle is easy to compute for all parameterizations, but the chosen logistic recurrence is explicit and has direct structure.",
        "r4_inverse": "The real r=4 logistic map has a direct two-branch inverse; a single observed logistic value does not hide a difficult inverse.",
        "security": "No cryptographic hardness or quantum resistance is established by this experiment."
    }

    report["runtime_seconds_total"] = time.perf_counter() - started

    out_json = "/mnt/data/logistic_branching_sandbox/logistic_branching_results_v2.json"
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    # Human-readable report.
    md = []
    md.append("# Independent Logistic-Map Branching/Pruning Experiment\n")
    md.append("## Scope and caveat\n")
    md.append("This is a clean-room prototype based on the Stage 9I specification shared in the conversation. It is not a run of the user's Windows code and does not verify that implementation.\n")
    md.append("## Model used\n")
    md.append("- Two initial particles.\n- Each particle branches along all three outgoing edges of a discrete 2xN graph.\n- Möbius graph: forward, backward (with a side flip at the seam), and transverse rung.\n- Cycle control: 2N-cycle with forward, backward, and opposite-vertex chord.\n- Each route applies a public deterministic offset to the fixed-point logistic state, then the logistic map.\n- Integer edge cost accumulates as decay.\n- A particle survives iff `X/Q >= theta` and `decay < D`.\n- Aggregation key is `(vertex, X, decay)` and multiplicity is preserved.\n")
    md.append("## Logistic-map diagnostics\n")
    md.append("| r | Lyapunov estimate (double diagnostic) | p=8 max cycle | p=8 max transient | p=12 max cycle | p=12 max transient |\n|---:|---:|---:|---:|---:|---:|\n")
    for row in regime_rows:
        md.append(f"| {row['r']} | {row['lyapunov_estimate_double']:.6f} | {row['fixed_point_graph_p8']['max_cycle_length']} | {row['fixed_point_graph_p8']['max_transient_length']} | {row['fixed_point_graph_p12']['max_cycle_length']} | {row['fixed_point_graph_p12']['max_transient_length']} |\n")
    md.append("\nLyapunov values are numerical diagnostics for the real-valued map, not a security metric. Finite fixed-point maps are finite-state and ultimately periodic.\n")
    md.append("## Threshold sweep summary\n")
    md.append("80 independently sampled two-particle initial populations per setting; N=12, T=6, p=8. Simple-cycle has out-degree 2; the other two controls have out-degree 3.\n")
    md.append("| Graph | theta | D | Mean final particles | Empty trials | Selective-pruning trials | Mean pruned |\n|---|---:|---:|---:|---:|---:|---:|\n")
    for row in report["threshold_sweep"]:
        md.append(f"| {row['geometry']} | {row['theta']} | {row['decay_limit']} | {row['mean_final_particles']:.2f} | {row['empty_population_trials']}/80 | {row['trials_with_selective_pruning']}/80 | {row['mean_total_pruned']:.2f} |\n")
    md.append("\n## r-regime comparison\n")
    md.append("| Graph | r | theta | D | Mean final particles | Empty trials | Selective-pruning trials |\n|---|---:|---:|---:|---:|---:|---:|\n")
    for row in report["regime_comparison"]:
        md.append(f"| {row['geometry']} | {row['r']} | {row['theta']} | {row['decay_limit']} | {row['mean_final_particles']:.2f} | {row['empty_population_trials']}/80 | {row['trials_with_selective_pruning']}/80 |\n")
    md.append("\n## Explicit versus aggregated validation\n")
    md.append(f"- Cases checked: {report['explicit_aggregation_validation']['cases']}\n- Exact matches: {report['explicit_aggregation_validation']['all_exact_matches']}\n")
    md.append("\n## Small exhaustive output-distribution audit\n")
    md.append("| Graph | Initial inputs | Distinct compact outputs | Max compact preimages | Distinct full outputs | Max full preimages |\n|---|---:|---:|---:|---:|---:|\n")
    for g, row in small_outputs.items():
        md.append(f"| {g} | {row['ordered_two_particle_inputs']} | {row['distinct_compact_outputs']} | {row['max_compact_output_preimages']} | {row['distinct_full_population_outputs']} | {row['max_full_population_preimages']} |\n")
    md.append("\n## Interpretation\n")
    md.append("1. The logistic map can produce different survival patterns when route offsets and nonuniform edge costs are used; this avoids the earlier uniform-decay/all-or-nothing pruning defect in this independent model.\n")
    md.append("2. Chaos is a property of the real-valued logistic map at appropriate parameters. A fixed-point implementation is a finite deterministic map and eventually cycles.\n")
    md.append("3. At r=4, the real logistic map has an explicit two-branch inverse. It is not a one-way function by itself.\n")
    md.append("4. Compact aggregate outputs are lossy by design. Their many-to-one nature does not establish computational hardness.\n")
    md.append("5. Exact state aggregation is correct for the independent-particle model tested because future evolution depends only on `(vertex, X, decay)`. If future pairwise collisions or population-wide interactions are added, this key may be insufficient.\n")
    md.append("6. The current experiment does not establish a polynomial-time compact forward algorithm for exponentially many branches, nor any-preimage hardness.\n")
    md.append("7. The v2 controls distinguish a true simple cycle from a degree-matched directed circulant graph. A graph-only encoding may discard the embedding/non-orientability data of the continuous Mobius strip; this experiment tests the graph model actually specified, not the full continuous topology.\n")
    md.append("\n## Final classification\n")
    md.append("- Logistic pruning behaviour: **mathematically interesting as a selective deterministic pruning mechanism**.\n")
    md.append("- Finite-precision logistic map: **finite-state and ultimately periodic**.\n")
    md.append("- Any-preimage hardness: **not established**.\n")
    md.append("- Quantum resistance: **not established**.\n")
    md.append("- Cryptographic candidate: **not yet**.\n")
    md.append("\nSee the JSON file for complete diagnostic tables and per-generation statistics.\n")
    out_md = "/mnt/data/logistic_branching_sandbox/logistic_branching_report_v2.md"
    with open(out_md, "w", encoding="utf-8") as f:
        f.write("".join(md))

    print(json.dumps({
        "json": out_json,
        "report": out_md,
        "runtime_seconds": report["runtime_seconds_total"],
        "aggregation_exact": report["explicit_aggregation_validation"]["all_exact_matches"],
        "logistic_diagnostics": [
            {"r": x["r"], "lyapunov": x["lyapunov_estimate_double"],
             "p8_max_cycle": x["fixed_point_graph_p8"]["max_cycle_length"],
             "p12_max_cycle": x["fixed_point_graph_p12"]["max_cycle_length"]}
            for x in regime_rows
        ],
        "threshold_rows": len(report["threshold_sweep"]),
        "output_audit": small_outputs,
    }, indent=2))

if __name__ == "__main__":
    main()
