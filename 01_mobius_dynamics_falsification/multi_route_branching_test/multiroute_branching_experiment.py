#!/usr/bin/env python3
"""Independent toy model for variable offspring and 1/2/4 initial particles.

This is a transparent research prototype, not a cryptographic construction.
The model is intentionally simple and deterministic so its structure can be attacked.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations_with_replacement
from math import log2
from pathlib import Path
import csv, json, random, statistics, time, tracemalloc

OUT = Path(__file__).resolve().parent

@dataclass(frozen=True, order=True)
class Particle:
    u: int
    side: int
    z: int
    decay: int

@dataclass(frozen=True)
class Config:
    N: int = 12
    Q: int = 255
    BMAX: int = 4
    T: int = 6
    DMAX: int = 12
    route_offsets: tuple = (1, 3, 5, 7)
    edge_costs: tuple = (1, 2, 3, 4)
    geometry: str = "mobius"


def logistic4_fixed(X: int, Q: int) -> int:
    """Fixed-point r=4 logistic map: floor(4 X (Q-X) / Q)."""
    if not (0 <= X <= Q):
        raise ValueError("logistic state outside [0,Q]")
    return (4 * X * (Q - X)) // Q


def offspring_count(p: Particle, cfg: Config) -> int:
    """State-dependent offspring count in {0,...,BMAX}."""
    return ((cfg.BMAX + 1) * p.z) // (cfg.Q + 1)


def move_vertex(u: int, side: int, offset: int, cfg: Config):
    raw = u + offset
    wraps = raw // cfg.N
    new_u = raw % cfg.N
    if cfg.geometry == "mobius":
        if wraps % 2:
            side = -side
    elif cfg.geometry == "cycle":
        side = 1  # orientation is ignored in the simple-cycle control
    else:
        raise ValueError(f"unknown geometry {cfg.geometry}")
    return new_u, side


def children_of(p: Particle, cfg: Config):
    b = offspring_count(p, cfg)
    out = []
    for j in range(b):
        off = cfg.route_offsets[j]
        u2, side2 = move_vertex(p.u, p.side, off, cfg)
        # Public deterministic route/state salt; no ancestry label is retained.
        side_salt = 13 if (cfg.geometry == "mobius" and p.side == -1) else 0
        z_pre = (p.z + (j + 1) * 29 + (p.u + 1) * 7 + side_salt) % (cfg.Q + 1)
        z2 = logistic4_fixed(z_pre, cfg.Q)
        inc = cfg.edge_costs[j] + (2 * z2) // cfg.Q
        d2 = p.decay + inc
        out.append(Particle(u2, side2, z2, d2))
    return out


def step_explicit(population, cfg: Config):
    generated = []
    for p in population:
        generated.extend(children_of(p, cfg))
    survived = [p for p in generated if p.decay <= cfg.DMAX]
    return generated, survived


def step_aggregated(pop: Counter, cfg: Config):
    generated = Counter()
    for p, mult in pop.items():
        for child in children_of(p, cfg):
            generated[child] += mult
    survived = Counter({p: c for p, c in generated.items() if p.decay <= cfg.DMAX})
    return generated, survived


def run_explicit(initial, cfg: Config, details=False):
    pop = list(initial)
    rows = []
    for t in range(cfg.T):
        generated, survived = step_explicit(pop, cfg)
        rows.append({
            "generation": t + 1,
            "before": len(pop),
            "generated": len(generated),
            "pruned": len(generated) - len(survived),
            "survivors": len(survived),
            "distinct_survivor_states": len(set(survived)),
        })
        pop = survived
    return (Counter(pop), rows) if details else Counter(pop)


def run_aggregated(initial, cfg: Config, details=False):
    pop = Counter(initial)
    rows = []
    for t in range(cfg.T):
        generated, survived = step_aggregated(pop, cfg)
        rows.append({
            "generation": t + 1,
            "before": sum(pop.values()),
            "unique_before": len(pop),
            "generated": sum(generated.values()),
            "unique_generated": len(generated),
            "pruned": sum(generated.values()) - sum(survived.values()),
            "survivors": sum(survived.values()),
            "distinct_survivor_states": len(survived),
        })
        pop = survived
    return (pop, rows) if details else pop


def sig(counter: Counter):
    return tuple(sorted((p.u, p.side, p.z, p.decay, c) for p, c in counter.items()))


def particle_universe(N=4, Q=15):
    return [Particle(u, side, z, 0) for u in range(N) for side in (-1, 1) for z in range(Q + 1)]


def multiset_subtract(target: Counter, part: Counter):
    out = target.copy()
    for k, v in part.items():
        if out[k] < v:
            return None
        out[k] -= v
        if out[k] == 0:
            del out[k]
    return out


def attack_k2(target_sig, single_outputs):
    """Exact any-preimage attack for two independent, unlabeled seed particles.
    Precompute each seed lineage; scan first seed and look up the remaining multiset.
    """
    target = Counter()
    for u, side, z, d, c in target_sig:
        target[Particle(u, side, z, d)] = c
    lookup = {}
    for seed, out in single_outputs.items():
        lookup[sig(out)] = seed
    for seed_a, out_a in single_outputs.items():
        rem = multiset_subtract(target, out_a)
        if rem is None:
            continue
        seed_b = lookup.get(sig(rem))
        if seed_b is not None:
            return (seed_a, seed_b)
    return None


def pair_signature(a, b):
    c = a.copy(); c.update(b)
    return sig(c)


def attack_k4(target_sig, single_outputs):
    """Exact meet-in-the-middle for four independent initial particles.
    Precompute all unordered pairs, then find two pair outputs whose multiset union is target.
    """
    target = Counter()
    for u, side, z, d, c in target_sig:
        target[Particle(u, side, z, d)] = c
    seeds = list(single_outputs)
    pair_lookup = {}
    for i, sa in enumerate(seeds):
        for sb in seeds[i:]:
            pair_lookup[pair_signature(single_outputs[sa], single_outputs[sb])] = (sa, sb)
    pair_items = list(pair_lookup.items())
    for s_pair, (sa, sb) in pair_items:
        part = Counter()
        for u, side, z, d, c in s_pair:
            part[Particle(u, side, z, d)] = c
        rem = multiset_subtract(target, part)
        if rem is None:
            continue
        other = pair_lookup.get(sig(rem))
        if other is not None:
            return (sa, sb, other[0], other[1]), len(pair_lookup)
    return None, len(pair_lookup)


def cycle_stats(Q=255):
    visited_global = set()
    periods = []
    transients = []
    for x in range(Q + 1):
        seen = {}
        y = x
        t = 0
        while y not in seen:
            seen[y] = t
            y = logistic4_fixed(y, Q)
            t += 1
        mu = seen[y]
        lam = t - seen[y]
        transients.append(mu)
        periods.append(lam)
    return {
        "Q": Q,
        "state_count": Q + 1,
        "max_transient": max(transients),
        "max_cycle": max(periods),
        "distinct_cycle_lengths": sorted(set(periods)),
        "mean_cycle_length_over_start_states": statistics.mean(periods),
    }


def run_population_trials():
    cfg_base = Config(N=12, Q=255, BMAX=4, T=6, DMAX=12)
    rng = random.Random(20261214)
    rows = []
    for geometry in ("mobius", "cycle"):
        for k0 in (1, 2, 4):
            totals = []
            final_counts = []
            pruned_counts = []
            unique_counts = []
            for _ in range(100):
                initial = [Particle(rng.randrange(cfg_base.N), rng.choice((-1, 1)) if geometry == "mobius" else 1, rng.randrange(1, cfg_base.Q), 0) for _ in range(k0)]
                c = Config(**{**cfg_base.__dict__, "geometry": geometry})
                _, history = run_explicit(initial, c, details=True)
                totals.append(max(r["generated"] for r in history) if history else 0)
                final_counts.append(history[-1]["survivors"] if history else len(initial))
                pruned_counts.append(sum(r["pruned"] for r in history))
                unique_counts.append(history[-1]["distinct_survivor_states"] if history else k0)
            rows.append({
                "geometry": geometry,
                "initial_particles": k0,
                "trials": 100,
                "mean_max_generation_generated": statistics.mean(totals),
                "mean_final_survivors": statistics.mean(final_counts),
                "mean_total_pruned": statistics.mean(pruned_counts),
                "mean_distinct_final_states": statistics.mean(unique_counts),
                "final_survivors_min": min(final_counts),
                "final_survivors_max": max(final_counts),
                "empty_final_population_trials": sum(x == 0 for x in final_counts),
            })
    return rows


def run_threshold_sweep():
    rng = random.Random(20261215)
    init_states = particle_universe(8, 63)
    thresholds = [4, 6, 8, 10, 12, 16, 20, 28]
    rows = []
    for D in thresholds:
        cfg = Config(N=8, Q=63, BMAX=4, T=5, DMAX=D, geometry="mobius")
        vals = []
        for _ in range(80):
            initial = [Particle(rng.randrange(8), rng.choice((-1, 1)), rng.randrange(1, 63), 0)]
            _, hist = run_explicit(initial, cfg, details=True)
            vals.append((sum(r["pruned"] for r in hist), hist[-1]["survivors"], hist[-1]["distinct_survivor_states"]))
        rows.append({
            "decay_threshold": D,
            "trials": len(vals),
            "mean_total_pruned": statistics.mean(x[0] for x in vals),
            "mean_final_survivors": statistics.mean(x[1] for x in vals),
            "mean_distinct_final_states": statistics.mean(x[2] for x in vals),
            "selective_pruning_trials": sum(x[0] > 0 and x[1] > 0 for x in vals),
            "empty_trials": sum(x[1] == 0 for x in vals),
        })
    return rows


def run_small_any_preimage_audit():
    # Tiny finite domain for exact enumeration; independent lineages intentionally expose decomposition.
    N, Q, T, BMAX, DMAX = 4, 15, 4, 3, 9
    cfg = Config(N=N, Q=Q, BMAX=BMAX, T=T, DMAX=DMAX, route_offsets=(1, 2, 3), edge_costs=(1, 2, 3), geometry="mobius")
    universe = particle_universe(N, Q)
    single_outputs = {s: run_aggregated([s], cfg) for s in universe}
    sig_counts = Counter(sig(x) for x in single_outputs.values())
    # Sample two/four-particle targets, then perform exact MITM attacks.
    rng = random.Random(919191)
    two_results = []
    for trial in range(30):
        seeds = [rng.choice(universe), rng.choice(universe)]
        target = run_aggregated(seeds, cfg)
        result = attack_k2(sig(target), single_outputs)
        verified = result is not None and sig(run_aggregated(result, cfg)) == sig(target)
        two_results.append({"trial": trial, "attack_found": result is not None, "verified": verified})
    four_results = []
    for trial in range(20):
        seeds = [rng.choice(universe) for _ in range(4)]
        target = run_aggregated(seeds, cfg)
        result, pair_count = attack_k4(sig(target), single_outputs)
        verified = result is not None and sig(run_aggregated(result, cfg)) == sig(target)
        four_results.append({"trial": trial, "attack_found": result is not None, "verified": verified, "pair_signatures_precomputed": pair_count})
    return {
        "parameters": {"N": N, "Q": Q, "T": T, "BMAX": BMAX, "DMAX": DMAX, "initial_particle_state_count": len(universe)},
        "single_particle_output_diversity": {
            "distinct_outputs": len(sig_counts),
            "total_inputs": len(universe),
            "max_preimages_per_output": max(sig_counts.values()),
            "mean_preimages_per_output": statistics.mean(sig_counts.values()),
        },
        "two_particle_mitm": {
            "trials": len(two_results),
            "successes": sum(x["verified"] for x in two_results),
            "success_rate": sum(x["verified"] for x in two_results) / len(two_results),
            "precomputation_entries": len(single_outputs),
            "per_target_scan_bound": len(single_outputs),
        },
        "four_particle_mitm": {
            "trials": len(four_results),
            "successes": sum(x["verified"] for x in four_results),
            "success_rate": sum(x["verified"] for x in four_results) / len(four_results),
            "pair_combinations_examined": len(universe) * (len(universe) + 1) // 2,
            "distinct_pair_signatures_stored": len({pair_signature(single_outputs[sa], single_outputs[sb]) for i, sa in enumerate(universe) for sb in universe[i:]}),
        },
        "all_two_particle_trials": two_results,
        "all_four_particle_trials": four_results,
    }


def verify_explicit_aggregated():
    rng = random.Random(123456)
    checks = 0
    for geometry in ("mobius", "cycle"):
        for N in (4, 8, 12):
            for T in (2, 3, 4):
                cfg = Config(N=N, Q=63, BMAX=4, T=T, DMAX=10, geometry=geometry)
                for _ in range(20):
                    initial = [Particle(rng.randrange(N), rng.choice((-1, 1)) if geometry == "mobius" else 1, rng.randrange(1, 63), 0) for _ in range(rng.choice((1, 2, 4)))]
                    ex = run_explicit(initial, cfg)
                    ag = run_aggregated(initial, cfg)
                    assert sig(ex) == sig(ag), (geometry, N, T, initial)
                    checks += 1
    return checks


def main():
    t0 = time.perf_counter()
    checks = verify_explicit_aggregated()
    population = run_population_trials()
    threshold = run_threshold_sweep()
    attack = run_small_any_preimage_audit()
    cycles = cycle_stats(255)
    elapsed = time.perf_counter() - t0
    result = {
        "title": "Independent variable-offspring and starting-population experiment",
        "scope_note": "Independent reconstruction from the documented concept; not a direct execution or verification of the user's Windows Stage 9I code.",
        "model": {
            "graph": "discrete Mobius strip with canonical state (u,side), plus simple-cycle control",
            "branching": "offspring_count = floor((BMAX+1)*logistic_state/(Q+1)), between 0 and BMAX",
            "routes": "first b outgoing offsets from [1,3,5,7] (or [1,2,3] in tiny exhaustive audit)",
            "logistic": "integer fixed-point r=4: z_next=floor(4*z*(Q-z)/Q)",
            "route_salt": "z_pre=(z+(j+1)*29+(u+1)*7+(0 if side=+1 else 13)) mod (Q+1)",
            "decay": "d_child=d_parent+edge_cost[j]+floor(2*z_child/Q)",
            "pruning": "remove child if d_child > DMAX",
            "interaction": "lineages evolve independently; no cross-particle interaction",
            "history": "no ancestry identifiers retained in physical state",
        },
        "aggregation_equivalence_checks": checks,
        "fixed_point_logistic_cycle_analysis": cycles,
        "population_trials": population,
        "threshold_sweep": threshold,
        "small_any_preimage_audit": attack,
        "elapsed_seconds": elapsed,
        "interpretation": [
            "State-dependent reproduction is operational: offspring count varies with current logistic state.",
            "One-, two- and four-seed runs can be compared under the same per-particle transition.",
            "The model is separable across initial particles; the multiseed output is a multiset union of independent lineages.",
            "A meet-in-the-middle decomposition is therefore available for small finite input domains.",
            "This does not establish a general polynomial-time attack for large security parameters.",
            "No cryptographic hardness or quantum resistance is established.",
        ],
    }
    (OUT / "multi_route_branching_results.json").write_text(json.dumps(result, indent=2))
    with (OUT / "population_scaling.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(population[0].keys()))
        w.writeheader(); w.writerows(population)
    with (OUT / "threshold_sweep.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(threshold[0].keys()))
        w.writeheader(); w.writerows(threshold)
    print(json.dumps({
        "aggregation_checks": checks,
        "population_trials": population,
        "threshold_sweep": threshold,
        "small_any_preimage_audit": attack,
        "logistic_cycles": cycles,
        "elapsed_seconds": elapsed,
    }, indent=2))

if __name__ == "__main__":
    main()
