#!/usr/bin/env python3
"""Stage 9I.1 independent cryptanalytic audit of the documented Stage 9I v2 model.

This is a clean-room reproduction of the model in the assistant's prior
logistic_branching_experiment_v2.py. It is NOT an execution of the user's
Windows project. It tests a structural meet-in-the-middle attack that applies
when each initial particle evolves independently and the total output is the
multiset union / sum of per-particle outputs.

Python 3.10+, standard library only.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from math import log2
from random import Random
from time import perf_counter
from pathlib import Path
import csv
import json
import platform
import statistics
import sys
import tracemalloc

OUT = Path(__file__).resolve().parent

# -------------------------
# Exact model reconstruction
# -------------------------

@dataclass(frozen=True, order=True)
class Edge:
    edge_id: int
    destination: int

State = tuple[int, int, int]  # (vertex, logistic fixed-point X, accumulated decay)
Signature = tuple[tuple[int, ...], ...]


def logistic_fixed(x: int, p: int, a: int = 4, b: int = 1) -> int:
    Q = 1 << p
    if not 0 <= x <= Q:
        raise ValueError("X out of range")
    if b <= 0 or a < 0 or a > 4 * b:
        raise ValueError("require 0 <= a/b <= 4")
    return (a * x * (Q - x)) // (b * Q)


def neighbours(vertex: int, N: int, geometry: str) -> list[Edge]:
    lane, u = divmod(vertex, N)
    if geometry == "mobius":
        fwd = (u + 1, lane) if u < N - 1 else (0, 1 - lane)
        bwd = (u - 1, lane) if u > 0 else (N - 1, 1 - lane)
        rung = (u, 1 - lane)
        enc = lambda z: z[0] + N * z[1]
        return [Edge(0, enc(fwd)), Edge(1, enc(bwd)), Edge(2, enc(rung))]
    if geometry == "simple_cycle":
        V = 2 * N
        return [Edge(0, (vertex + 1) % V), Edge(1, (vertex - 1) % V)]
    if geometry == "circulant3":
        V = 2 * N
        return [Edge(0, (vertex + 1) % V), Edge(1, (vertex + 2) % V), Edge(2, (vertex + 4) % V)]
    raise ValueError(geometry)


def route_offset(src: int, dst: int, edge_id: int, Q: int) -> int:
    return (1 + 17 * dst + 29 * src + 13 * edge_id) % (Q + 1)


def edge_cost(src: int, dst: int, edge_id: int) -> int:
    return 1 + ((3 * src + 5 * dst + 7 * edge_id) % 5)


def advance_child(state: State, edge: Edge, N: int, p: int,
                  a: int, b: int) -> State:
    src, X, decay = state
    Q = 1 << p
    shifted = (X + route_offset(src, edge.destination, edge.edge_id, Q)) % (Q + 1)
    X_next = logistic_fixed(shifted, p, a, b)
    return (edge.destination, X_next,
            decay + edge_cost(src, edge.destination, edge.edge_id))


def run_one_particle(initial: State, N: int, T: int, p: int,
                     theta_num: int, theta_den: int, decay_limit: int,
                     geometry: str, a: int = 4, b: int = 1) -> Counter:
    """Exact per-particle descendant multiset using state aggregation."""
    Q = 1 << p
    pop = Counter([initial])
    for _ in range(T):
        nxt = Counter()
        for state, mult in pop.items():
            for edge in neighbours(state[0], N, geometry):
                child = advance_child(state, edge, N, p, a, b)
                _, Xc, dc = child
                if Xc * theta_den < theta_num * Q:
                    continue
                if dc >= decay_limit:
                    continue
                nxt[child] += mult
        pop = nxt
        if not pop:
            break
    return pop


def run_pair_direct(initial_pair: tuple[State, State], N: int, T: int, p: int,
                    theta_num: int, theta_den: int, decay_limit: int,
                    geometry: str, a: int = 4, b: int = 1) -> Counter:
    """Joint execution reference. Under this model no particle interacts with another."""
    total = Counter()
    for s in initial_pair:
        total.update(run_one_particle(s, N, T, p, theta_num, theta_den,
                                     decay_limit, geometry, a, b))
    return total


def canonical_multiset(c: Counter) -> tuple[tuple[int, int, int, int], ...]:
    return tuple(sorted((v, x, d, m) for (v, x, d), m in c.items() if m))


def compact_vector(c: Counter, N: int, mod_q: int = 257) -> tuple[int, ...]:
    """Additive fixed-size statistics for one particle's final descendant multiset.

    Vector layout:
      count, sum(vertex), sum(X), sum(decay), lane0 count, lane1 count,
      sum(X^2), sum(decay^2), sum(vertex*X), sum(vertex^2),
      mod-count buckets for vertex mod 7 (7 values).
    Every coordinate is additive across independent initial particles.
    """
    rows = []
    count = sum(c.values())
    sum_v = sum(v * m for (v, x, d), m in c.items())
    sum_x = sum(x * m for (v, x, d), m in c.items())
    sum_d = sum(d * m for (v, x, d), m in c.items())
    lane0 = sum(m for (v, x, d), m in c.items() if v < N)
    lane1 = count - lane0
    sum_x2 = sum(x * x * m for (v, x, d), m in c.items())
    sum_d2 = sum(d * d * m for (v, x, d), m in c.items())
    sum_vx = sum(v * x * m for (v, x, d), m in c.items())
    sum_v2 = sum(v * v * m for (v, x, d), m in c.items())
    buckets = [0] * 7
    for (v, x, d), m in c.items():
        buckets[v % 7] += m
    return tuple([count, sum_v, sum_x, sum_d, lane0, lane1,
                  sum_x2, sum_d2, sum_vx, sum_v2] + buckets)


def add_vec(a: tuple[int, ...], b: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(x + y for x, y in zip(a, b))


def sub_vec(a: tuple[int, ...], b: tuple[int, ...]) -> tuple[int, ...] | None:
    out = tuple(x - y for x, y in zip(a, b))
    # All vector fields are nonnegative counts/sums in this model.
    if any(x < 0 for x in out):
        return None
    return out


def sub_multiset(target: tuple[tuple[int, int, int, int], ...],
                 part: tuple[tuple[int, int, int, int], ...]) -> tuple[tuple[int, int, int, int], ...] | None:
    c = Counter({(v, x, d): m for v, x, d, m in target})
    for v, x, d, m in part:
        c[(v, x, d)] -= m
        if c[(v, x, d)] < 0:
            return None
    return tuple(sorted((v, x, d, m) for (v, x, d), m in c.items() if m))


def source_states(N: int, p: int) -> list[State]:
    Q = 1 << p
    return [(v, X, 0) for v in range(2 * N) for X in range(Q + 1)]

# -------------------------
# Meet-in-the-middle attack
# -------------------------

def build_single_source_table(states: list[State], **model):
    """Precompute each one-particle output once. A pair output is their sum/union."""
    full_map: dict[tuple, list[State]] = defaultdict(list)
    compact_maps: dict[str, dict[tuple, list[State]]] = {
        name: defaultdict(list) for name in (
            "survivor_count", "sum_vertex", "sum_X", "sum_decay",
            "orientation_counts", "polynomial_moments", "modular_vector", "all_stats")
    }
    per_source = {}
    start = perf_counter()
    total_unique_single_states = 0
    total_descendant_multiplicity = 0
    for s in states:
        c = run_one_particle(s, **model)
        total_unique_single_states += len(c)
        total_descendant_multiplicity += sum(c.values())
        fsig = canonical_multiset(c)
        vec = compact_vector(c, model["N"])
        per_source[s] = (fsig, vec)
        full_map[fsig].append(s)
        # Coordinates in compact vector are independently useful outputs.
        compact_maps["all_stats"][vec].append(s)
        compact_maps["survivor_count"][(vec[0],)].append(s)
        compact_maps["sum_vertex"][(vec[1],)].append(s)
        compact_maps["sum_X"][(vec[2],)].append(s)
        compact_maps["sum_decay"][(vec[3],)].append(s)
        compact_maps["orientation_counts"][(vec[4], vec[5])].append(s)
        compact_maps["polynomial_moments"][(vec[6], vec[7], vec[8], vec[9])].append(s)
        compact_maps["modular_vector"][tuple(vec[10:])].append(s)
    elapsed = perf_counter() - start
    return {
        "per_source": per_source,
        "full_map": dict(full_map),
        "compact_maps": {k: dict(v) for k, v in compact_maps.items()},
        "precompute_seconds": elapsed,
        "total_unique_single_states_across_sources": total_unique_single_states,
        "total_descendant_multiplicity_across_sources": total_descendant_multiplicity,
    }


def attack_full_output(target: tuple, table: dict, states: list[State]):
    """Exact meet-in-the-middle decomposition of target multiset into two source outputs."""
    per = table["per_source"]
    full_map = table["full_map"]
    start = perf_counter()
    candidates_examined = 0
    decompositions = 0
    first_solution = None
    for s1 in states:
        candidates_examined += 1
        sig1, _ = per[s1]
        need = sub_multiset(target, sig1)
        if need is None:
            continue
        seconds = full_map.get(need, ())
        if seconds:
            decompositions += len(seconds)
            if first_solution is None:
                first_solution = (s1, seconds[0])
    return {
        "success": first_solution is not None,
        "candidate_first_components_examined": candidates_examined,
        "ordered_preimage_decompositions": decompositions,
        "first_preimage": [list(first_solution[0]), list(first_solution[1])] if first_solution else None,
        "seconds": perf_counter() - start,
    }


def attack_additive_output(target: tuple[int, ...], output_name: str,
                           table: dict, states: list[State]):
    """Exact complement lookup for an additive compact observation."""
    per = table["per_source"]
    dct = table["compact_maps"][output_name]
    start = perf_counter()
    examined = 0
    decompositions = 0
    first_solution = None
    for s1 in states:
        examined += 1
        _, vec = per[s1]
        if output_name == "survivor_count":
            piece = (vec[0],)
        elif output_name == "sum_vertex":
            piece = (vec[1],)
        elif output_name == "sum_X":
            piece = (vec[2],)
        elif output_name == "sum_decay":
            piece = (vec[3],)
        elif output_name == "orientation_counts":
            piece = (vec[4], vec[5])
        elif output_name == "polynomial_moments":
            piece = (vec[6], vec[7], vec[8], vec[9])
        elif output_name == "modular_vector":
            piece = tuple(vec[10:])
        elif output_name == "all_stats":
            piece = vec
        else:
            raise KeyError(output_name)
        need = sub_vec(target, piece)
        if need is None:
            continue
        seconds = dct.get(need, ())
        if seconds:
            decompositions += len(seconds)
            if first_solution is None:
                first_solution = (s1, seconds[0])
    return {
        "success": first_solution is not None,
        "candidate_first_components_examined": examined,
        "ordered_preimage_decompositions": decompositions,
        "first_preimage": [list(first_solution[0]), list(first_solution[1])] if first_solution else None,
        "seconds": perf_counter() - start,
    }

# -------------------------
# Logistic predecessor diagnostics
# -------------------------

def logistic_preimage_stats(p: int, a: int = 4, b: int = 1) -> dict:
    Q = 1 << p
    indegree = [0] * (Q + 1)
    for x in range(Q + 1):
        indegree[logistic_fixed(x, p, a, b)] += 1
    hist = Counter(indegree)
    max_indeg = max(indegree)
    return {
        "p": p,
        "domain_size": Q + 1,
        "distinct_image_count": sum(1 for d in indegree if d > 0),
        "max_predecessors_for_one_output": max_indeg,
        "outputs_with_0_predecessors": sum(1 for d in indegree if d == 0),
        "indegree_histogram_over_outputs": {str(k): v for k, v in sorted(hist.items())},
    }

# -------------------------
# Exhaustive small-domain verification
# -------------------------

def merge_multiset_signatures(a: tuple, b: tuple) -> tuple:
    c = Counter({(v, x, d): m for v, x, d, m in a})
    for v, x, d, m in b:
        c[(v, x, d)] += m
    return tuple(sorted((v, x, d, m) for (v, x, d), m in c.items() if m))


def exhaustive_small_domain_audit() -> dict:
    """Exhaust all 72^2 ordered inputs for N=4,p=3,T=4 and verify MITM counts."""
    N, T, p = 4, 4, 3
    model = dict(N=N, T=T, p=p, a=4, b=1,
                 theta_num=1, theta_den=2, decay_limit=11)
    states = source_states(N, p)
    M = len(states)
    results = {}
    for geometry in ("mobius", "simple_cycle", "circulant3"):
        table = build_single_source_table(states, **model, geometry=geometry)
        per = table["per_source"]
        full_counts = Counter()
        stat_counts = Counter()
        count_counts = Counter()
        for s1 in states:
            sig1, vec1 = per[s1]
            for s2 in states:
                sig2, vec2 = per[s2]
                full_counts[merge_multiset_signatures(sig1, sig2)] += 1
                stat_counts[add_vec(vec1, vec2)] += 1
                count_counts[(vec1[0] + vec2[0],)] += 1

        audit_rows = []
        for name, count_map, attack_fn in (
            ("full", full_counts, lambda key: attack_full_output(key, table, states)),
            ("all_stats", stat_counts, lambda key: attack_additive_output(key, "all_stats", table, states)),
            ("count", count_counts, lambda key: attack_additive_output(key, "survivor_count", table, states)),
        ):
            success = 0
            count_match = 0
            checked = 0
            for key, expected_count in count_map.items():
                result = attack_fn(key)
                checked += 1
                if result["success"]:
                    success += 1
                if result["ordered_preimage_decompositions"] == expected_count:
                    count_match += 1
            vals = list(count_map.values())
            audit_rows.append({
                "output": name,
                "total_ordered_inputs": M * M,
                "distinct_outputs": len(count_map),
                "max_preimages": max(vals),
                "mean_preimages": statistics.mean(vals),
                "distinct_outputs_tested_for_any_preimage": checked,
                "any_preimage_successes": success,
                "mitm_preimage_count_matches_exhaustive": count_match,
                "all_outputs_attacked": success == checked,
                "all_preimage_counts_exact": count_match == checked,
            })
        results[geometry] = {
            "N": N, "T": T, "p": p,
            "one_particle_domain": M,
            "ordered_pair_domain": M * M,
            "all_outputs": audit_rows,
        }
    return results


# -------------------------
# Run reproducible attack campaign
# -------------------------

def run_campaign():
    seed = 20261214
    rng = Random(seed)
    N, T, p = 12, 6, 8
    a, b = 4, 1
    theta_num, theta_den = 1, 2
    decay_limit = 16
    states = source_states(N, p)
    M = len(states)
    input_domain_ordered = M * M
    input_bits = 2 * log2(M)
    model = dict(N=N, T=T, p=p, a=a, b=b,
                 theta_num=theta_num, theta_den=theta_den,
                 decay_limit=decay_limit)

    report = {
        "title": "Stage 9I.1 independent any-preimage attack audit",
        "scope_note": (
            "Clean-room attack audit of the assistant's documented Stage 9I v2 model. "
            "It is not an execution of the user's Windows code. The main structural attack "
            "requires independent per-particle evolution: no particle-particle interaction "
            "changes another particle's future. Verify this condition in the project code."
        ),
        "configuration": {
            "N": N, "T": T, "logistic_precision_bits": p,
            "r": "4/1", "theta": f"{theta_num}/{theta_den}",
            "decay_limit": decay_limit,
            "initial_particles": 2,
            "one_particle_state_count": M,
            "ordered_two_particle_input_count": input_domain_ordered,
            "unordered_two_particle_multiset_input_count": M * (M + 1) // 2,
            "unordered_two_particle_multiset_input_bits": log2(M * (M + 1) // 2),
            "one_particle_input_bits": log2(M),
            "two_particle_input_bits": input_bits,
            "seed": seed,
            "initial_state": "Two independently uniform ordered choices (vertex, X, decay=0); forward population treats them as a multiset.",
        },
        "model_equations": {
            "logistic_fixed": "X_next = floor(4*X*(Q-X)/Q), Q=2^p",
            "route_offset": "(1 + 17*destination + 29*source + 13*edge_id) mod (Q+1)",
            "child_logistic_input": "(X + route_offset) mod (Q+1)",
            "edge_cost": "1 + ((3*source + 5*destination + 7*edge_id) mod 5)",
            "decay": "d_next = d + edge_cost",
            "survival": "keep iff X_next/Q >= 1/2 and d_next < 16",
            "per_particle_state": "(vertex, X, accumulated_decay)",
            "per_particle_update": "Each particle branches along all outgoing graph edges; no cross-particle interaction is applied in this implementation.",
        },
        "graphs": {},
        "logistic_preimage_stats": [logistic_preimage_stats(pp) for pp in (8, 12, 16)],
        "attack_interpretation": {},
        "limitations": [],
    }

    # Confirm independent decomposition against a direct joint execution.
    parity = []
    for geometry in ("mobius", "simple_cycle", "circulant3"):
        for _ in range(12):
            pair = (states[rng.randrange(M)], states[rng.randrange(M)])
            per_union = run_one_particle(pair[0], **model, geometry=geometry)
            per_union.update(run_one_particle(pair[1], **model, geometry=geometry))
            direct = run_pair_direct(pair, **model, geometry=geometry)
            parity.append({"geometry": geometry, "match": canonical_multiset(per_union) == canonical_multiset(direct)})
    report["independent_decomposition_validation"] = {
        "cases": len(parity), "all_exact_matches": all(x["match"] for x in parity),
        "details": parity,
        "mathematical_identity": "F({s1,s2}) = F1(s1) multiset-union F1(s2), because each particle evolves independently under the public transition rules.",
    }

    # Full single-particle table and MITM attacks for each graph.
    target_trials = 32
    summary_rows = []
    for geometry in ("mobius", "simple_cycle", "circulant3"):
        tracemalloc.start()
        t0 = perf_counter()
        table = build_single_source_table(states, **model, geometry=geometry)
        build_seconds = perf_counter() - t0
        current_mem, peak_mem = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        sample_targets = []
        for j in range(target_trials):
            pair = (states[rng.randrange(M)], states[rng.randrange(M)])
            full_target_counter = run_pair_direct(pair, **model, geometry=geometry)
            full_target = canonical_multiset(full_target_counter)
            vec1 = table["per_source"][pair[0]][1]
            vec2 = table["per_source"][pair[1]][1]
            target_compact = add_vec(vec1, vec2)

            full_attack = attack_full_output(full_target, table, states)
            # One combined all-statistics vector gives a strictest compact-output attack.
            all_stats_attack = attack_additive_output(
                target_compact, "all_stats", table, states)
            # A scalar survivor-count-only attack.
            count_attack = attack_additive_output((target_compact[0],), "survivor_count", table, states)

            # Verify each returned witness against the actual forward map.
            verifications = {}
            for name, result in (("full", full_attack),
                                 ("all_stats", all_stats_attack),
                                 ("count", count_attack)):
                if result["first_preimage"] is None:
                    verifications[name] = False
                else:
                    cand = tuple(tuple(int(z) for z in s) for s in result["first_preimage"])
                    actual = run_pair_direct(cand, **model, geometry=geometry)
                    if name == "full":
                        verifications[name] = canonical_multiset(actual) == full_target
                    elif name == "all_stats":
                        actual_vec = add_vec(
                            compact_vector(run_one_particle(cand[0], **model, geometry=geometry), N),
                            compact_vector(run_one_particle(cand[1], **model, geometry=geometry), N))
                        verifications[name] = actual_vec == target_compact
                    else:
                        actual_count = sum(actual.values())
                        verifications[name] = actual_count == target_compact[0]

            sample_targets.append({
                "trial": j,
                "target_full_unique_states": len(full_target),
                "target_final_particle_count": sum(row[3] for row in full_target),
                "full_output_attack": {**full_attack, "verified": verifications["full"]},
                "all_statistics_vector_attack": {**all_stats_attack, "verified": verifications["all_stats"]},
                "survivor_count_only_attack": {**count_attack, "verified": verifications["count"]},
                "original_ordered_input": [list(pair[0]), list(pair[1])],
                "target_is_empty_population": len(full_target) == 0,
                "full_output_uniform_random_guess_probability": full_attack["ordered_preimage_decompositions"] / input_domain_ordered,
                "full_output_expected_uniform_random_guesses": input_domain_ordered / full_attack["ordered_preimage_decompositions"] if full_attack["ordered_preimage_decompositions"] else None,
                "all_stats_uniform_random_guess_probability": all_stats_attack["ordered_preimage_decompositions"] / input_domain_ordered,
                "count_uniform_random_guess_probability": count_attack["ordered_preimage_decompositions"] / input_domain_ordered,
            })

        # Summarize all preimage decompositions for the sampled outputs.
        for output_kind in ("full", "all_stats", "count"):
            if output_kind == "full":
                attacks = [x["full_output_attack"] for x in sample_targets]
            elif output_kind == "all_stats":
                attacks = [x["all_statistics_vector_attack"] for x in sample_targets]
            else:
                attacks = [x["survivor_count_only_attack"] for x in sample_targets]
            summary_rows.append({
                "geometry": geometry,
                "output": output_kind,
                "targets": target_trials,
                "any_preimage_successes": sum(1 for arow in attacks if arow["success"] and arow["verified"]),
                "mean_first_components_examined": statistics.mean(arow["candidate_first_components_examined"] for arow in attacks),
                "max_first_components_examined": max(arow["candidate_first_components_examined"] for arow in attacks),
                "mean_ordered_preimage_decompositions": statistics.mean(arow["ordered_preimage_decompositions"] for arow in attacks),
                "max_ordered_preimage_decompositions": max(arow["ordered_preimage_decompositions"] for arow in attacks),
                "mean_attack_seconds": statistics.mean(arow["seconds"] for arow in attacks),
                "all_witnesses_verified": all(arow["verified"] for arow in attacks),
                "mean_uniform_random_guess_probability": statistics.mean(
                    arow["ordered_preimage_decompositions"] / input_domain_ordered for arow in attacks),
                "median_uniform_random_guess_probability": statistics.median(
                    arow["ordered_preimage_decompositions"] / input_domain_ordered for arow in attacks),
                "mean_expected_uniform_random_guesses": statistics.mean(
                    input_domain_ordered / arow["ordered_preimage_decompositions"]
                    for arow in attacks if arow["ordered_preimage_decompositions"]),
            })

        report["graphs"][geometry] = {
            "single_particle_table": {
                "entries": M,
                "precompute_seconds_reported_by_builder": table["precompute_seconds"],
                "precompute_seconds_including_tracemalloc": build_seconds,
                "peak_traced_memory_bytes": peak_mem,
                "mean_unique_final_states_per_single_particle": table["total_unique_single_states_across_sources"] / M,
                "mean_final_descendant_multiplicity_per_single_particle": table["total_descendant_multiplicity_across_sources"] / M,
                "distinct_single_particle_full_signatures": len(table["full_map"]),
                "distinct_single_particle_compact_vectors": len(table["compact_maps"]["modular_vector"]),
                "input_domain_per_particle": M,
                "ordered_pair_domain": M * M,
                "pair_input_entropy_bits_for_uniform_ordered_input": 2 * log2(M),
            },
            "sampled_target_attacks": sample_targets,
        }
        del table

    report["attack_summary"] = summary_rows
    report["exhaustive_small_domain_audit"] = exhaustive_small_domain_audit()
    report["attack_interpretation"] = {
        "structural_result": (
            "The implemented model evolves particles independently. Therefore the final population "
            "for two initial particles is the multiset union of their separate descendant populations. "
            "For additive compact outputs it is the sum of two per-particle output vectors. This permits "
            "a meet-in-the-middle any-preimage attack: precompute the one-particle map, then search for a "
            "complementary second component. For full-population output, subtract one candidate multiset "
            "from the target and look up the remainder."
        ),
        "complexity": (
            "Let M=2N(Q+1) be the number of possible one-particle initial states. The two-particle ordered "
            "input domain has M^2 elements. After a single-particle output table is built, each target can "
            "be decomposed in O(M) table lookups (plus signature work), rather than enumerating all M^2 pairs. "
            "This is a square-root/meet-in-the-middle reduction in the pair-domain size, not a polynomial-time "
            "attack in the input bit length when M is exponential in that length."
        ),
        "security_consequence": (
            "The tested toy parameter set is easily attacked. At cryptographic scale the O(M) attack is still "
            "exponential in log2(M), so this result alone does not prove the construction asymptotically broken. "
            "It does show that independent per-particle evolution exposes a separable structure and that any "
            "security estimate must account for meet-in-the-middle attacks."
        ),
        "model_scope": (
            "This attack applies only if particles do not interact with one another during evolution and the "
            "final output combines their descendant outputs by multiset union or an additive statistic. If the "
            "user's actual Stage 9I code includes genuine pairwise collisions that change future states, the "
            "factorization must be re-tested and may fail."
        ),
    }
    report["limitations"] = [
        "The independent prototype is a clean-room reproduction of the documented v2 model, not the user's Windows code.",
        "The experiment uses two initial particles and small/moderate parameters; no cryptographic security conclusion follows.",
        "The model's per-particle update has no cross-particle interaction. This is the precondition for the meet-in-the-middle factorization.",
        "The O(M) meet-in-the-middle query cost is exponential in log2(M), not polynomial in input bit length.",
        "A full-output signature can itself be large; the compact-vector attacks use fixed-dimensional additive statistics.",
        "The logistic fixed-point map and graph transition rules are public; no hidden randomness or secret parameters are assumed.",
    ]
    report["environment"] = {
        "python": sys.version,
        "platform": platform.platform(),
        "seed": seed,
    }
    return report


def main():
    start = perf_counter()
    report = run_campaign()
    report["total_runtime_seconds"] = perf_counter() - start
    json_path = OUT / "stage9i1_attack_results.json"
    json_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    # CSV summary.
    csv_path = OUT / "stage9i1_attack_summary.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        fields = list(report["attack_summary"][0].keys())
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(report["attack_summary"])

    # Markdown report.
    md = []
    c = report["configuration"]
    md.append("# Stage 9I.1 — Independent Logistic Branching Attack Audit\n\n")
    md.append("> **Scope:** This is an independent clean-room reproduction of the assistant's documented Stage 9I v2 model. It is not a run of the user's Windows implementation. The attack depends on independent per-particle evolution; check this precondition against the project code.\n\n")
    md.append("## 1. Configuration\n\n")
    md.append(f"- N = {c['N']}\n- T = {c['T']}\n- Logistic precision p = {c['logistic_precision_bits']} bits\n- r = {c['r']}\n- Logistic threshold = {c['theta']}\n- Decay limit D = {c['decay_limit']}\n- Initial particles = 2\n- One-particle input states M = {c['one_particle_state_count']:,}\n- Ordered pair input domain M² = {c['ordered_two_particle_input_count']:,}\n- Ordered pair input entropy = {c['two_particle_input_bits']:.4f} bits under uniform independent sampling\n\n")
    md.append("## 2. Exact model reconstructed\n\n")
    for k, v in report["model_equations"].items():
        md.append(f"- **{k}:** `{v}`\n")
    md.append("\n## 3. Key structural observation\n\n")
    md.append("In the reproduced implementation, a particle's next state depends only on its own current state and public graph rules. There is no interaction where one particle changes another particle's future. Therefore, for two initial particles s1 and s2, the final population satisfies:\n\n")
    md.append("```text\nF({s1,s2}) = F1(s1) multiset-union F1(s2)\n```\n\n")
    md.append("For additive compact observations g, this becomes:\n\n```text\nf({s1,s2}) = g(s1) + g(s2)\n```\n\n")
    md.append("This exposes an exact meet-in-the-middle any-preimage attack. Precompute the per-particle outputs for the M possible single-particle inputs. For a target pair output, scan candidate first components and look up the required complementary second component. For full-population output, subtract the candidate descendant multiset from the target and look up the remainder.\n\n")
    md.append("## 4. Independent decomposition validation\n\n")
    val = report["independent_decomposition_validation"]
    md.append(f"- Pair-vs-union checks: {val['cases']}\n- Exact matches: {val['all_exact_matches']}\n\n")
    md.append("## 5. Attack results\n\n")
    md.append("Each graph used a precomputed one-particle table and 32 sampled target observations at the larger configuration. An additional exhaustive N=4, p=3, T=4 audit tested every ordered two-particle input and every distinct output. A successful candidate was re-evaluated by the forward model.\n\n")
    md.append("| Graph | Output | Successful any-preimage attacks | Mean first components scanned | Mean ordered decompositions | Mean query time (s) | Mean random-guess success | Verified |\n|---|---|---:|---:|---:|---:|---:|---|\n")
    for r in report["attack_summary"]:
        md.append(f"| {r['geometry']} | {r['output']} | {r['any_preimage_successes']}/{r['targets']} | {r['mean_first_components_examined']:.0f} | {r['mean_ordered_preimage_decompositions']:.2f} | {r['mean_attack_seconds']:.6f} | {r['mean_uniform_random_guess_probability']:.6g} | {r['all_witnesses_verified']} |\n")
    md.append("\n## 6. Precomputation costs\n\n")
    md.append("| Graph | One-particle table entries | Precompute time incl. tracing (s) | Peak traced memory (MB) | Distinct single-particle full signatures |\n|---|---:|---:|---:|---:|\n")
    for g, gr in report["graphs"].items():
        tab = gr["single_particle_table"]
        md.append(f"| {g} | {tab['entries']} | {tab['precompute_seconds_including_tracemalloc']:.3f} | {tab['peak_traced_memory_bytes']/1e6:.2f} | {tab['distinct_single_particle_full_signatures']} |\n")
    md.append("\n## 7. Exhaustive small-domain verification\n\n")
    md.append("For N=4, p=3, T=4, every one of the 5,184 ordered two-particle inputs was enumerated. For every distinct target output, the meet-in-the-middle attack was run and its computed preimage count was compared with the exhaustive count.\n\n")
    md.append("| Graph | Output | Ordered inputs | Distinct outputs | Max preimages | Outputs attacked successfully | Exact preimage counts matched |\n|---|---|---:|---:|---:|---:|---:|\n")
    for g, gr in report["exhaustive_small_domain_audit"].items():
        for row in gr["all_outputs"]:
            md.append(f"| {g} | {row['output']} | {row['total_ordered_inputs']} | {row['distinct_outputs']} | {row['max_preimages']} | {row['any_preimage_successes']}/{row['distinct_outputs_tested_for_any_preimage']} | {row['mitm_preimage_count_matches_exhaustive']}/{row['distinct_outputs_tested_for_any_preimage']} |\n")
    md.append("\n## 8. Complexity interpretation\n\n")
    md.append("Let M=2N(Q+1) denote the single-particle input domain. The two-particle ordered input space has M² elements (or M(M+1)/2 unordered two-particle multisets, since the dynamics ignore initial ordering). The meet-in-the-middle attack has O(M) table entries and O(M) candidate-complement checks per target after precomputation, ignoring the cost of computing and storing each single-particle descendant signature. This is a square-root reduction relative to enumerating all M² pairs.\n\n")
    md.append("However, if M=2^s, then O(M)=O(2^s), which is exponential in the s-bit one-particle input length. Therefore this is not a polynomial-time attack in the security parameter. It is a structural generic attack that reduces the two-component search to one-component scale.\n\n")
    md.append("## 9. Logistic predecessor notes\n\n")
    md.append("For the real-valued r=4 logistic map, y=4x(1-x) has at most two real preimages in [0,1]: x=(1±sqrt(1-y))/2. The fixed-point integer implementation is a different finite map; its exact indegrees are reported in the JSON. Neither fact alone settles inversion of the full branching process.\n\n")
    md.append("## 10. Limitations and applicability\n\n")
    for item in report["limitations"]:
        md.append(f"- {item}\n")
    md.append("\n## 11. Classification\n\n")
    md.append("- **Selective logistic pruning:** demonstrated in the previous independent prototype.\n")
    md.append("- **Independent-particle separability:** verified for this reconstructed model.\n")
    md.append("- **Any-preimage attack at tested parameters:** successful via exact meet-in-the-middle lookup.\n")
    md.append("- **Asymptotic polynomial-time inversion:** not established; O(M) remains exponential in the one-particle input bit length.\n")
    md.append("- **Cryptographic hardness:** no evidence.\n")
    md.append("- **Quantum resistance:** not established.\n\n")
    md.append("## 12. Required check against the project implementation\n\n")
    md.append("Before applying this result to the user's Stage 9I code, inspect whether each particle evolves independently. If the implementation includes genuine pairwise collisions/interactions that alter future states, test whether the final output still decomposes as a multiset union of one-particle descendant outputs. If not, this particular meet-in-the-middle factorization does not directly apply.\n")
    (OUT / "stage9i1_attack_report.md").write_text("".join(md), encoding="utf-8")

    handoff = """# Stage 9I.1 handoff for the project LLM\n\nThis package contains an independent clean-room attack audit of the documented Stage 9I v2 model. It is not a run of the user's Windows implementation.\n\n## Most important finding\nThe reproduced model evolves each initial particle independently. The final two-particle output is the multiset union of the two per-particle descendant outputs; additive compact statistics are sums of per-particle statistics. This enables an exact meet-in-the-middle any-preimage attack: precompute each one-particle input's output, then find a complementary second output.\n\nThe attack reduces a two-particle domain of M^2 ordered inputs to O(M) candidate-complement checks after a one-particle table is built. This is a square-root reduction, not a polynomial-time attack in the one-particle bit length when M is exponential. Therefore it is a structural weakness and an important security-cost floor, but does not alone establish asymptotic breakage.\n\n## Mandatory verification in the project\n1. Inspect the actual Stage 9I source and confirm whether there are true cross-particle interactions.\n2. Verify whether a particle's future depends only on its own current state and public graph rules.\n3. If independent, implement this meet-in-the-middle attack against the exact project serializer and all output modes.\n4. If not independent, identify the coupling and derive a different attack model.\n5. Re-run candidate verification using the project's canonical state encoding.\n6. Do not call the system secure because the attack fails at larger sizes; compare all complexity to the formal input bit length.\n\n## Files\n- `stage9i1_attack_audit.py`: self-contained Python 3.10+ reproduction and attack.\n- `stage9i1_attack_results.json`: machine-readable results.\n- `stage9i1_attack_summary.csv`: attack comparison table.\n- `stage9i1_attack_report.md`: human-readable analysis.\n- `STAGE9I1_HANDOFF.md`: this context note.\n\nNo encryption, keys, random secret seeds, cryptographic hash, or quantum-resistance claim is introduced.\n"""
    (OUT / "STAGE9I1_HANDOFF.md").write_text(handoff, encoding="utf-8")

    print(json.dumps({
        "results_json": str(json_path),
        "report": str(OUT / "stage9i1_attack_report.md"),
        "summary_csv": str(csv_path),
        "runtime_seconds": report["total_runtime_seconds"],
        "summary": report["attack_summary"],
    }, indent=2))

if __name__ == "__main__":
    main()
