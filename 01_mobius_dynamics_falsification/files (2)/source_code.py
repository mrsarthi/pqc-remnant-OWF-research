"""
Compact Population + Particle Interaction v2
==============================================
Single self-contained source file combining:
  - core.py            : simulator (single-particle rule, pair rule, explicit sim, aggregate sim)
  - Experiment A        : exactness check (explicit vs aggregate)
  - Experiment B        : enormous identical population (symbolic, 2^16 .. 2^256)
  - Experiment C        : diverse initial population (1024 states)
  - Experiment D        : small inversion audit (N=4, Q=15)
  - Experiment E        : structural attack / any-preimage attack / recurrence analysis
  - Experiment F        : interacting vs independent-particle baseline

Run: python3 source_code.py [A|B|C|D|E|F|ALL]   (default: ALL)
Exact rules per spec — no modification to the mathematical model.
"""

"""
Compact Population + Particle Interaction v2 — core simulator.

Implements EXACTLY the spec in the prompt:
- Single-particle transition
- Pairwise interaction
- Explicit (per-particle) simulator
- Aggregate (state -> multiplicity) simulator with correct cross-state carry pairing

All arithmetic is exact integer arithmetic (Python ints are arbitrary precision).
No floating point is used anywhere in the transition rules.
"""

from collections import defaultdict


def L_Q(z, Q):
    """Discrete integer logistic map: floor(4*z*(Q-z)/Q)."""
    return (4 * z * (Q - z)) // Q


def single_particle_children(u, s, z, d, N, Q, D_MAX, OFFSETS, EDGE_COSTS):
    """Return (children, num_discarded) from the single-particle rule."""
    b = min(2, (2 * z) // (Q + 1))
    children = []
    discarded = 0
    for j in range(b):
        u_ = (u + OFFSETS[j]) % N
        z_ = L_Q((z + 23 * (j + 1) + 5 * (u + 1)) % (Q + 1), Q)
        s_ = s
        d_ = d + EDGE_COSTS[j] + (z_ % 2)
        if d_ <= D_MAX:
            children.append((u_, s_, z_, d_))
        else:
            discarded += 1
    return children, discarded


def pair_children(u, s1, z1, d1, s2, z2, d2, N, Q, D_MAX, OFFSETS, EDGE_COSTS):
    """Return (children, num_discarded) from the pair interaction rule."""
    ind1 = 1 if s1 < 0 else 0
    ind2 = 1 if s2 < 0 else 0
    m = (z1 + 5 * z2 + 11 * (u + 1) + 7 * ind1 + 13 * ind2) % (Q + 1)
    z0 = L_Q(m, Q)
    d0 = max(d1, d2) + 1
    b = min(2, (3 * z0) // (Q + 1))
    children = []
    discarded = 0
    for j in range(b):
        u_ = (u + OFFSETS[j]) % N
        s_ = -1 if (z0 + j + u) % 2 == 1 else 1
        z_ = L_Q((z0 + 19 * (j + 1) + 7 * (u + 1)) % (Q + 1), Q)
        d_ = d0 + (z_ % 3)
        if d_ <= D_MAX:
            children.append((u_, s_, z_, d_))
        else:
            discarded += 1
    return children, discarded


# ---------------------------------------------------------------------------
# Explicit (per-particle) simulator
# ---------------------------------------------------------------------------

def explicit_step(particles, params, stats=None):
    """
    particles: list of (u,s,z,d) tuples (individual particles, duplicates allowed)
    Returns the next generation's particle list.
    """
    N, Q, D_MAX, OFFSETS, EDGE_COSTS = params
    by_pos = defaultdict(list)
    for p in particles:
        by_pos[p[0]].append(p)

    next_gen = []
    pair_interactions = 0
    discarded = 0

    for u in sorted(by_pos.keys()):
        group = sorted(by_pos[u], key=lambda p: (p[0], p[1], p[2], p[3]))
        i = 0
        n = len(group)
        while i + 1 < n:
            P1 = group[i]
            P2 = group[i + 1]
            kids, disc = pair_children(u, P1[1], P1[2], P1[3], P2[1], P2[2], P2[3],
                                        N, Q, D_MAX, OFFSETS, EDGE_COSTS)
            pair_interactions += 1
            discarded += disc
            next_gen.extend(kids)
            i += 2
        if i < n:
            # unpaired leftover -> single-particle rule
            P = group[i]
            kids, disc = single_particle_children(P[0], P[1], P[2], P[3],
                                                   N, Q, D_MAX, OFFSETS, EDGE_COSTS)
            discarded += disc
            next_gen.extend(kids)

    if stats is not None:
        stats["pair_interactions"] = stats.get("pair_interactions", 0) + pair_interactions
        stats["discarded"] = stats.get("discarded", 0) + discarded

    return next_gen


def run_explicit(initial_particles, generations, params):
    particles = list(initial_particles)
    history = [len(particles)]
    peak = len(particles)
    total_pair_interactions = 0
    total_discarded = 0
    for g in range(generations):
        stats = {}
        particles = explicit_step(particles, params, stats)
        total_pair_interactions += stats.get("pair_interactions", 0)
        total_discarded += stats.get("discarded", 0)
        history.append(len(particles))
        peak = max(peak, len(particles))
    final_counts = defaultdict(int)
    for p in particles:
        final_counts[p] += 1
    return {
        "final_counts": dict(final_counts),
        "final_population": len(particles),
        "peak_population": peak,
        "population_history": history,
        "pair_interactions": total_pair_interactions,
        "discarded": total_discarded,
    }


# ---------------------------------------------------------------------------
# Aggregate (state -> multiplicity) simulator
# ---------------------------------------------------------------------------

def aggregate_step(state_counts, params, stats=None):
    """
    state_counts: dict {(u,s,z,d): multiplicity (int, arbitrary precision)}
    Returns the next generation's state_counts dict.

    Implements the EXACT carry-based pairing spec:
      - sort distinct states within each position lexicographically
      - track a carry (0 or 1 leftover particle + its state) across the
        sorted sequence of distinct states
      - a carry pairs with ONE copy of the next distinct state (cross-state pair)
      - remaining identical copies pair among themselves (same-state pairs)
      - a trailing carry at the end of the position undergoes the
        single-particle rule
    """
    N, Q, D_MAX, OFFSETS, EDGE_COSTS = params

    by_pos = defaultdict(dict)
    for state, cnt in state_counts.items():
        if cnt:
            by_pos[state[0]][state] = cnt

    next_counts = defaultdict(int)
    total_pairs = 0
    total_discarded = 0  # number of DISTINCT discard *events* weighted by multiplicity

    for u in sorted(by_pos.keys()):
        states_here = sorted(by_pos[u].keys(), key=lambda s: (s[0], s[1], s[2], s[3]))
        carry = None  # None, or a state tuple representing one leftover particle
        for state in states_here:
            cnt = by_pos[u][state]
            if carry is not None:
                # cross-state pair: carry (P1) with one copy of `state` (P2)
                P1 = carry
                P2 = state
                kids, disc = pair_children(u, P1[1], P1[2], P1[3], P2[1], P2[2], P2[3],
                                            N, Q, D_MAX, OFFSETS, EDGE_COSTS)
                total_pairs += 1
                total_discarded += disc
                for k in kids:
                    next_counts[k] += 1
                cnt -= 1  # one copy consumed by the cross pair
                carry = None

            # same-state pairs among the remaining `cnt` copies
            num_pairs = cnt // 2
            leftover = cnt % 2
            if num_pairs > 0:
                kids, disc = pair_children(u, state[1], state[2], state[3],
                                            state[1], state[2], state[3],
                                            N, Q, D_MAX, OFFSETS, EDGE_COSTS)
                total_pairs += num_pairs
                total_discarded += disc * num_pairs
                for k in kids:
                    next_counts[k] += num_pairs
            if leftover:
                carry = state
            # else carry stays None

        if carry is not None:
            # trailing leftover at end of this position -> single-particle rule
            kids, disc = single_particle_children(carry[0], carry[1], carry[2], carry[3],
                                                   N, Q, D_MAX, OFFSETS, EDGE_COSTS)
            total_discarded += disc
            for k in kids:
                next_counts[k] += 1

    if stats is not None:
        stats["pair_interactions"] = stats.get("pair_interactions", 0) + total_pairs
        stats["discarded"] = stats.get("discarded", 0) + total_discarded

    return dict(next_counts)


def run_aggregate(initial_state_counts, generations, params):
    state_counts = dict(initial_state_counts)

    def total_pop(sc):
        return sum(sc.values())

    history = [total_pop(state_counts)]
    peak = total_pop(state_counts)
    distinct_history = [len(state_counts)]
    peak_distinct = len(state_counts)
    total_pairs = 0
    total_discarded = 0

    for g in range(generations):
        stats = {}
        state_counts = aggregate_step(state_counts, params, stats)
        total_pairs += stats.get("pair_interactions", 0)
        total_discarded += stats.get("discarded", 0)
        pop = total_pop(state_counts)
        history.append(pop)
        peak = max(peak, pop)
        distinct_history.append(len(state_counts))
        peak_distinct = max(peak_distinct, len(state_counts))

    return {
        "final_counts": state_counts,
        "final_population": total_pop(state_counts),
        "peak_population": peak,
        "population_history": history,
        "final_distinct_states": len(state_counts),
        "peak_distinct_states": peak_distinct,
        "distinct_history": distinct_history,
        "pair_interactions": total_pairs,
        "discarded": total_discarded,
    }

# ============================================================
# Experiment runner functions (import-safe; guarded by __main__)
# ============================================================

import csv
import time
import json
from collections import defaultdict

N_BIG, Q_BIG, D_MAX_BIG = 8, 63, 24
OFFSETS = [1, 3, 5]
EDGE_COSTS = [1, 2, 3]
PARAMS_BIG = (N_BIG, Q_BIG, D_MAX_BIG, OFFSETS, EDGE_COSTS)

N_SMALL, Q_SMALL = 4, 15
PARAMS_SMALL = (N_SMALL, Q_SMALL, D_MAX_BIG, OFFSETS, EDGE_COSTS)

P0 = (0, 1, 13, 0)


def experiment_a(out_dir="."):
    GENERATIONS = 8
    X_LIST = [8, 16, 32, 64, 128, 256, 512]
    rows = []
    all_match = True
    for X in X_LIST:
        exp_result = run_explicit([P0] * X, GENERATIONS, PARAMS_BIG)
        agg_result = run_aggregate({P0: X}, GENERATIONS, PARAMS_BIG)
        match = (exp_result["final_counts"] == agg_result["final_counts"])
        all_match = all_match and match
        rows.append({
            "initial_population": X,
            "final_population_explicit": exp_result["final_population"],
            "final_population_aggregate": agg_result["final_population"],
            "peak_population_explicit": exp_result["peak_population"],
            "peak_population_aggregate": agg_result["peak_population"],
            "final_distinct_states": agg_result["final_distinct_states"],
            "peak_distinct_states": agg_result["peak_distinct_states"],
            "exact_match": match,
        })
    with open(f"{out_dir}/exactness.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    return {"rows": rows, "all_match": all_match}


def experiment_b(out_dir="."):
    GENERATIONS = 12
    K_LIST = [16, 32, 64, 128, 192, 256]
    rows = []
    for k in K_LIST:
        X = 2 ** k
        t0 = time.time()
        result = run_aggregate({P0: X}, GENERATIONS, PARAMS_BIG)
        t1 = time.time()
        rows.append({
            "k": k, "initial_population": str(X),
            "final_population": str(result["final_population"]),
            "peak_population": str(result["peak_population"]),
            "initial_distinct_states": 1,
            "final_distinct_states": result["final_distinct_states"],
            "peak_distinct_states": result["peak_distinct_states"],
            "pair_interactions": str(result["pair_interactions"]),
            "discarded_children": str(result["discarded"]),
            "runtime_seconds": round(t1 - t0, 4),
        })
    with open(f"{out_dir}/scaling.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    return {"rows": rows}


def experiment_c(out_dir="."):
    GENERATIONS = 12
    K_LIST = [16, 32, 64, 128, 192, 256]
    all_states = [(u, s, z, 0) for u in range(N_BIG) for s in (-1, 1) for z in range(Q_BIG + 1)]
    rows = []
    for k in K_LIST:
        X = 2 ** k
        base, rem = X // 1024, X % 1024
        initial = {st: base + (1 if i < rem else 0) for i, st in enumerate(all_states)}
        t0 = time.time()
        result = run_aggregate(initial, GENERATIONS, PARAMS_BIG)
        t1 = time.time()
        rows.append({
            "k": k, "total_population": str(X),
            "initial_distinct_states": len(initial),
            "final_distinct_states": result["final_distinct_states"],
            "peak_distinct_states": result["peak_distinct_states"],
            "pair_interactions": str(result["pair_interactions"]),
            "discarded_children": str(result["discarded"]),
            "runtime_seconds": round(t1 - t0, 4),
        })
    with open(f"{out_dir}/spread.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    return {"rows": rows}


def experiment_d(out_dir="."):
    GENERATIONS = 6
    initial_states = [(u, s, z, 0) for u in range(N_SMALL) for s in (-1, 1) for z in range(Q_SMALL + 1)]
    output_to_inputs = defaultdict(list)
    rows = []
    for init_state in initial_states:
        result = run_aggregate({init_state: 1}, GENERATIONS, PARAMS_SMALL)
        canon = tuple(sorted(result["final_counts"].items()))
        output_to_inputs[canon].append(init_state)
        rows.append({
            "initial_state": init_state,
            "final_population": result["final_population"],
            "final_distinct_states": result["final_distinct_states"],
        })
    preimage_counts = [len(v) for v in output_to_inputs.values()]
    summary = {
        "num_inputs": len(initial_states),
        "num_distinct_outputs": len(output_to_inputs),
        "max_preimages": max(preimage_counts),
        "avg_preimages": sum(preimage_counts) / len(preimage_counts),
        "outputs_with_multiple_preimages": sum(1 for c in preimage_counts if c > 1),
    }
    with open(f"{out_dir}/tiny_inversion.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    return summary


def experiment_e():
    """Structural analysis + concrete any-preimage brute-force attack."""
    initial_states = [(u, s, z, 0) for u in range(N_SMALL) for s in (-1, 1) for z in range(Q_SMALL + 1)]

    def canon(sc):
        return tuple(sorted(sc.items()))

    def brute_force_any_preimage(target_canon, generations, domain):
        for st in domain:
            r = run_aggregate({st: 1}, generations, PARAMS_SMALL)
            if canon(r["final_counts"]) == target_canon:
                return st
        return None

    # Attack 1: degenerate (extinction) output at generations=6
    target6 = canon(run_aggregate({initial_states[0]: 1}, 6, PARAMS_SMALL)["final_counts"])
    found6 = brute_force_any_preimage(target6, 6, initial_states)

    # Attack 2: non-degenerate output at generations=4
    out_map = defaultdict(list)
    for st in initial_states:
        r = run_aggregate({st: 1}, 4, PARAMS_SMALL)
        out_map[canon(r["final_counts"])].append(st)
    target4, true_preimages4 = min(out_map.items(), key=lambda kv: len(kv[1]))
    found4 = brute_force_any_preimage(target4, 4, initial_states)

    max_b_single = {Q: max(min(2, (2 * z) // (Q + 1)) for z in range(Q + 1)) for Q in (Q_SMALL, Q_BIG)}
    max_b_pair = {Q: max(min(2, (3 * z0) // (Q + 1)) for z0 in range(Q + 1)) for Q in (Q_SMALL, Q_BIG)}

    return {
        "attack1_degenerate_target": target6,
        "attack1_found_preimage": found6,
        "attack1_cost_evaluations": len(initial_states),
        "attack2_target_true_preimage_count": len(true_preimages4),
        "attack2_found_preimage": found4,
        "attack2_found_is_true_preimage": found4 in true_preimages4,
        "max_single_particle_offspring": max_b_single,
        "max_pair_offspring": max_b_pair,
    }


def experiment_f():
    """Independent-particle baseline (no pairing) vs interacting aggregate."""
    def run_independent(initial_state_counts, generations, params):
        N, Q, D_MAX, OFFS, ECOSTS = params
        state_counts = dict(initial_state_counts)
        history = [sum(state_counts.values())]
        for g in range(generations):
            next_counts = {}
            for state, cnt in state_counts.items():
                kids, _ = single_particle_children(state[0], state[1], state[2], state[3],
                                                     N, Q, D_MAX, OFFS, ECOSTS)
                for k in kids:
                    next_counts[k] = next_counts.get(k, 0) + cnt
            state_counts = next_counts
            history.append(sum(state_counts.values()))
        return {"final_counts": state_counts, "final_population": sum(state_counts.values()),
                "final_distinct_states": len(state_counts), "population_history": history}

    results = {}
    for k in [16, 64, 256]:
        X = 2 ** k
        interacting = run_aggregate({P0: X}, 12, PARAMS_BIG)
        independent = run_independent({P0: X}, 12, PARAMS_BIG)
        results[k] = {
            "interacting_final_population_bits": interacting["final_population"].bit_length(),
            "independent_final_population_bits": independent["final_population"].bit_length() if independent["final_population"] else 0,
            "interacting_history": interacting["population_history"],
            "independent_history": independent["population_history"],
            "same_final_state_set": set(interacting["final_counts"]) == set(independent["final_counts"]),
        }
    return results


if __name__ == "__main__":
    import sys
    which = sys.argv[1] if len(sys.argv) > 1 else "ALL"
    out = {}
    if which in ("A", "ALL"):
        out["A"] = experiment_a()
        print("A done:", out["A"]["all_match"])
    if which in ("B", "ALL"):
        out["B"] = experiment_b()
        print("B done")
    if which in ("C", "ALL"):
        out["C"] = experiment_c()
        print("C done")
    if which in ("D", "ALL"):
        out["D"] = experiment_d()
        print("D done:", out["D"])
    if which in ("E", "ALL"):
        out["E"] = experiment_e()
        print("E done")
    if which in ("F", "ALL"):
        out["F"] = experiment_f()
        print("F done")
    with open("interacting_compact_v2_results.json", "w") as f:
        def default(o):
            return str(o)
        json.dump(out, f, indent=2, default=default)
