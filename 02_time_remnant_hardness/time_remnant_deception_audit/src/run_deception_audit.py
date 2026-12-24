#!/usr/bin/env python3
"""Isolated experiment for the time-remnant fake-needle/deception hypothesis.

This deliberately does NOT implement the old particle dynamics or use a
cryptographic primitive. It tests information-theoretic properties of candidate
signals under several explicit observation models.
"""
from __future__ import annotations

import json
import math
import random
import statistics
from collections import Counter
from pathlib import Path
from typing import Any

SEED = 20261219
TRIALS = 20_000
M = 16                         # one genuine candidate + 15 decoys
DOMAIN_BITS = 256
SIGNAL_BITS = 32
OUT = Path(__file__).resolve().parents[1] / "data" / "results.json"


def rand_domain(rng: random.Random) -> int:
    return rng.getrandbits(DOMAIN_BITS)


def rank_metrics(coords: list[int], signals: list[int], genuine_index: int) -> dict[str, int | float]:
    """Simple content-only attackers; coordinate and signal features are separate."""
    max_signal = max(range(len(signals)), key=lambda i: signals[i])
    min_signal = min(range(len(signals)), key=lambda i: signals[i])
    min_coord = min(range(len(coords)), key=lambda i: coords[i])
    max_coord = max(range(len(coords)), key=lambda i: coords[i])
    return {
        "max_signal": int(max_signal == genuine_index),
        "min_signal": int(min_signal == genuine_index),
        "min_coordinate": int(min_coord == genuine_index),
        "max_coordinate": int(max_coord == genuine_index),
    }


def experiment_exchangeable_single_run(rng: random.Random) -> dict[str, Any]:
    """All candidates have iid coordinates/signals; genuine slot is uniform."""
    hits = Counter()
    for _ in range(TRIALS):
        coords = [rand_domain(rng) for _ in range(M)]
        signals = [rng.getrandbits(SIGNAL_BITS) for _ in range(M)]
        # Randomize which item is genuine only after generating iid records.
        genuine = rng.randrange(M)
        metrics = rank_metrics(coords, signals, genuine)
        for k, v in metrics.items():
            hits[k] += v
    expected = 1.0 / M
    return {
        "trials": TRIALS,
        "candidate_count": M,
        "coordinate_bits": DOMAIN_BITS,
        "signal_bits": SIGNAL_BITS,
        "theoretical_optimal_success_probability": expected,
        "attack_success_rates": {k: hits[k] / TRIALS for k in sorted(hits)},
        "interpretation": "With iid candidate records and a uniformly hidden genuine index, candidate contents carry no information about the genuine label. Any content-only strategy has success 1/M in expectation.",
    }


def experiment_independent_fresh_runs(rng: random.Random) -> dict[str, Any]:
    """Each run gets a fresh target, fresh decoys, and independent hidden index."""
    run_counts = [1, 2, 5, 10, 25]
    results = {}
    for r in run_counts:
        correct = 0
        total = 0
        for _ in range(TRIALS):
            # Attacker sees r independent batches. The genuine identity/index
            # is freshly sampled and unlinked in every batch.
            for _run in range(r):
                records = [rng.getrandbits(SIGNAL_BITS) for _ in range(M)]
                genuine = rng.randrange(M)
                guess = max(range(M), key=lambda i: records[i])
                correct += (guess == genuine)
                total += 1
        results[str(r)] = {
            "batches_observed": r,
            "per_batch_success_rate": correct / total,
            "theoretical_rate": 1.0 / M,
        }
    return {
        "candidate_count": M,
        "trials_per_setting": TRIALS,
        "results": results,
        "interpretation": "Repeated independent executions do not improve identification when the genuine index and all candidate records are freshly and independently sampled each time.",
    }


def experiment_stable_real_fresh_decoys(rng: random.Random) -> dict[str, Any]:
    """Same genuine coordinate recurs; decoy coordinates are fresh each run.

    The attack intersects the candidate-coordinate sets across runs. A unique
    intersection identifies the stable real coordinate.
    """
    run_counts = [1, 2, 3, 4, 8]
    results = {}
    trials = 5_000
    for r in run_counts:
        success = 0
        unique_intersection = 0
        for _ in range(trials):
            real = rand_domain(rng)
            batches: list[set[int]] = []
            for _run in range(r):
                decoys = set()
                while len(decoys) < M - 1:
                    x = rand_domain(rng)
                    if x != real:
                        decoys.add(x)
                batch = set(decoys)
                batch.add(real)
                batches.append(batch)
            common = set.intersection(*batches)
            if common == {real}:
                unique_intersection += 1
                success += 1
            elif real in common and len(common) > 1:
                # The attacker knows the true point is in the intersection,
                # but if ambiguous, chooses uniformly from it.
                success += 1 / len(common)
            else:
                # Should be impossible absent implementation error.
                raise AssertionError("stable genuine coordinate missing from intersection")
        results[str(r)] = {
            "batches_observed": r,
            "trials": trials,
            "intersection_unique_rate": unique_intersection / trials,
            "attacker_success_rate": success / trials,
            "theoretical_note": "For a 256-bit coordinate domain, accidental intersection of independently sampled decoys is negligible at these sample sizes; with >=2 batches the stable genuine coordinate is exposed by set intersection.",
        }
    return {
        "candidate_count": M,
        "coordinate_bits": DOMAIN_BITS,
        "results": results,
        "interpretation": "If the genuine destination remains fixed across executions while decoys are regenerated, repeated observations link the genuine point. Fresh decoys make the stable real point stand out rather than hide it.",
    }


def experiment_public_verifier() -> dict[str, Any]:
    """A public predicate accepts exactly the genuine item: scan the list."""
    trials = 5_000
    rng = random.Random(SEED + 91)
    guesses = []
    for _ in range(trials):
        genuine = rng.randrange(M)
        # Candidate list is public. A public, efficient verifier returns true
        # exactly for the genuine candidate.
        order = list(range(M))
        rng.shuffle(order)
        checks = 0
        for candidate in order:
            checks += 1
            if candidate == genuine:  # abstraction of public Verify(candidate)
                break
        guesses.append(checks)
    return {
        "candidate_count": M,
        "trials": trials,
        "mean_verifier_calls": statistics.mean(guesses),
        "median_verifier_calls": statistics.median(guesses),
        "theoretical_mean": (M + 1) / 2,
        "worst_case_calls": M,
        "interpretation": "If an efficient public test accepts exactly the genuine candidate and rejects decoys, an attacker can apply the same test to the visible candidate list. Deception then costs at most M verifier calls, not an exponential search.",
    }


def experiment_private_verifier(rng: random.Random) -> dict[str, Any]:
    """No public distinguishing information; only a trusted holder knows label."""
    correct = 0
    for _ in range(TRIALS):
        # All visible records are iid and private validity is not observable.
        _records = [rng.getrandbits(SIGNAL_BITS) for _ in range(M)]
        genuine = rng.randrange(M)
        guess = rng.randrange(M)
        correct += (guess == genuine)
    return {
        "candidate_count": M,
        "trials": TRIALS,
        "attacker_success_rate": correct / TRIALS,
        "theoretical_rate": 1.0 / M,
        "interpretation": "A private verifier can preserve ambiguity for outsiders, but it changes the trust model: outsiders cannot publicly verify the genuine candidate. This is secret-key authentication/authorization territory, not a public verification solution by itself.",
    }


def experiment_leaky_signal(rng: random.Random) -> dict[str, Any]:
    """Illustrate that a small stable signal bias can be accumulated.

    Each candidate has 64 binary signal features. For the genuine candidate,
    each bit is 1 with p=0.60; for decoys p=0.50. Attacker ranks by number of 1s.
    This is not a cryptographic primitive; it is a leakage stress test.
    """
    trials = 10_000
    feature_counts = [8, 32, 64, 128, 256]
    results = {}
    for f in feature_counts:
        hits = 0
        for _ in range(trials):
            genuine = rng.randrange(M)
            scores = []
            for i in range(M):
                p = 0.60 if i == genuine else 0.50
                score = sum(1 for _ in range(f) if rng.random() < p)
                scores.append(score)
            best = max(scores)
            tied = [i for i, score in enumerate(scores) if score == best]
            guess = rng.choice(tied)
            hits += (guess == genuine)
        results[str(f)] = {
            "signal_features": f,
            "trials": trials,
            "success_rate": hits / trials,
            "random_baseline": 1.0 / M,
        }
    return {
        "candidate_count": M,
        "genuine_feature_bias": 0.60,
        "decoy_feature_bias": 0.50,
        "results": results,
        "interpretation": "Even a modest statistical difference between genuine and fake signals can accumulate over more observations and give an attacker a distinguishing advantage.",
    }


def main() -> None:
    rng = random.Random(SEED)
    result = {
        "experiment": "time-remnant deceptive-signal feasibility audit",
        "seed": SEED,
        "scope": "Isolated output/deception-layer model; not integrated with the original particle dynamics.",
        "parameters": {
            "candidate_count": M,
            "decoys_per_execution": M - 1,
            "coordinate_bits": DOMAIN_BITS,
            "signal_bits": SIGNAL_BITS,
        },
        "experiments": {
            "exchangeable_single_run": experiment_exchangeable_single_run(rng),
            "independent_fresh_runs": experiment_independent_fresh_runs(rng),
            "stable_real_fresh_decoys": experiment_stable_real_fresh_decoys(rng),
            "public_verifier": experiment_public_verifier(),
            "private_verifier": experiment_private_verifier(rng),
            "leaky_signal": experiment_leaky_signal(rng),
        },
        "limits": [
            "The simulation uses ordinary pseudorandom sampling, not a cryptographic generator.",
            "No original particle transition, interaction, pruning, or key-generation code was available in this sandbox run.",
            "The ideal indistinguishability result follows from the explicit exchangeability assumption; finite simulation cannot prove cryptographic indistinguishability.",
            "This experiment does not propose or validate a secure signature scheme.",
        ],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(OUT),
        "experiments": list(result["experiments"].keys()),
        "stable_real_fresh_decoys": result["experiments"]["stable_real_fresh_decoys"]["results"],
        "public_verifier": result["experiments"]["public_verifier"],
        "leaky_signal": result["experiments"]["leaky_signal"]["results"],
    }, indent=2))


if __name__ == "__main__":
    main()
