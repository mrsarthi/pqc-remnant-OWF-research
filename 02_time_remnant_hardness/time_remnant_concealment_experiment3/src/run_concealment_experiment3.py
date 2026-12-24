#!/usr/bin/env python3
"""Experiment 3: six-route signal concealment for the time-remnant proposal.

This is a controlled signal-layer simulation, not a cryptographic construction.
It models six apparent routes: five remnant routes plus one cover signal on the
original's genuine route. The original itself emits no observable signal.

The experiment compares missing-signal leakage, ideal exchangeable signals,
repeated-observation leakage, source-identity leakage, and route-geometry leakage.
"""
from __future__ import annotations

import json
import math
import platform
import statistics
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATA.mkdir(parents=True, exist_ok=True)
SEED = 20261219
N_ROUTES = 6
N_TRIALS = 10000


def wilson_interval(successes: int, n: int, z: float = 1.959963984540054):
    if n == 0:
        return [None, None]
    p = successes / n
    den = 1 + z*z/n
    centre = (p + z*z/(2*n)) / den
    half = z * math.sqrt((p*(1-p)/n) + (z*z/(4*n*n))) / den
    return [centre - half, centre + half]


def result_rate(successes: int, n: int):
    return {
        "successes": int(successes),
        "trials": int(n),
        "accuracy": successes / n if n else None,
        "wilson_95_ci": wilson_interval(successes, n),
    }


def test_missing_signal(rng: np.random.Generator):
    """Five visible signals, six publicly known routes, one silent route."""
    true_routes = rng.integers(0, N_ROUTES, size=N_TRIALS)
    # In every trial the attacker knows precisely one route has no signal.
    guessed_routes = true_routes.copy()
    successes = int(np.sum(guessed_routes == true_routes))
    return {
        "description": "Five signal-bearing routes out of six; the missing route is the original route.",
        "attacker": "Select the only route with no signal.",
        "result": result_rate(successes, N_TRIALS),
        "interpretation": "The missing-signal pattern identifies the genuine route perfectly.",
    }


def test_ideal_six_signal_control(rng: np.random.Generator):
    """All six routes have exchangeable signals from exactly the same distribution."""
    # All routes have exchangeable feature vectors. Give the attacker an
    # actual signal-only scoring rule: sum the six normalized features and
    # choose the route with the largest score. With iid, identically
    # distributed route vectors, every route is equally likely to win.
    hidden = rng.integers(0, N_ROUTES, size=N_TRIALS)
    observations = rng.normal(loc=0.0, scale=1.0, size=(N_TRIALS, N_ROUTES, 6))
    scores = observations.sum(axis=2)
    guesses = np.argmax(scores, axis=1)
    successes = int(np.sum(guesses == hidden))
    return {
        "description": "Six signals, including a cover signal on the original route; all route signals are IID from the same distribution.",
        "attacker": "Observe all six signal features, sum the six features per route, and choose the route with the largest score.",
        "signal_features": ["timing", "frequency", "intensity", "duration", "format", "noise"],
        "feature_distribution": "All six candidates: independent Normal(0, 1) per feature.",
        "result": result_rate(successes, N_TRIALS),
        "random_baseline": 1 / N_ROUTES,
        "interpretation": "Near-random success is expected. Under exact exchangeability, any route-symmetric signal classifier has the same success probability as random guessing.",
    }


def repeated_leakage_trial(rng, delta: float, checkpoints, n_trials: int = 400, max_obs: int = 10000):
    """Fixed hidden genuine route; same route has a small known mean shift.

    Every observation round contains one fresh signal for each of six routes.
    The genuine-route signal is N(delta,1); decoys are N(0,1). The attacker
    knows this signal model and accumulates log-likelihood scores. For equal
    unit variances, the log-likelihood ranking is equivalent to ranking
    cumulative sums of the feature values.
    """
    hidden = rng.integers(0, N_ROUTES, size=n_trials)
    cumulative = np.zeros((n_trials, N_ROUTES), dtype=np.float64)
    hits = {int(c): 0 for c in checkpoints}
    checkpoints_set = set(int(c) for c in checkpoints)
    # Process in chunks to keep memory use low.
    chunk = 250
    obs_done = 0
    while obs_done < max_obs:
        m = min(chunk, max_obs - obs_done)
        x = rng.normal(0.0, 1.0, size=(n_trials, m, N_ROUTES))
        # Add the same distributional offset to the hidden route for every
        # round; the individual observations themselves remain fresh.
        rows = np.arange(n_trials)[:, None]
        cols = hidden[:, None]
        x[rows, np.arange(m)[None, :], cols] += delta
        # Update each checkpoint crossed by this chunk, using round prefixes.
        old = obs_done
        for j in range(m):
            cumulative += x[:, j, :]
            t = old + j + 1
            if t in checkpoints_set:
                # Random tie-breaking for numerical ties.
                maxv = np.max(cumulative, axis=1)
                tied = np.isclose(cumulative, maxv[:, None], atol=1e-12, rtol=0)
                guesses = np.array([rng.choice(np.flatnonzero(row)) for row in tied])
                hits[t] = int(np.sum(guesses == hidden))
        obs_done += m
    return {str(c): result_rate(hits[int(c)], n_trials) for c in checkpoints}


def test_repeated_observations(rng: np.random.Generator):
    checkpoints = [1, 10, 100, 1000, 10000]
    trials = 400
    deltas = [0.0, 0.05, 0.1, 0.25, 0.5]
    out = {}
    for delta in deltas:
        out[str(delta)] = repeated_leakage_trial(
            rng, delta, checkpoints, n_trials=trials, max_obs=max(checkpoints)
        )
    return {
        "description": "The genuine route stays fixed across repeated executions; each route emits a fresh signal every execution.",
        "attacker": "Knows the signal model and accumulates a likelihood score for each route. Genuine signals have N(delta,1); decoy signals have N(0,1).",
        "trials_per_delta": trials,
        "observations_per_route": checkpoints,
        "results_by_mean_shift_delta": out,
        "interpretation": "At delta=0 the distributions are identical. Any persistent distributional difference accumulates across repeated observations and eventually identifies the genuine route.",
    }


def test_source_identity(rng: np.random.Generator):
    """One of five remnants produces two signals: its normal decoy + cover."""
    hidden = rng.integers(0, N_ROUTES, size=N_TRIALS)
    # Assign the five non-genuine route signals to five remnants. One remnant
    # also creates the cover signal on the genuine route. In the six routes,
    # the duplicated emitter therefore labels exactly {genuine, one decoy}.
    duplicate_partner = np.empty(N_TRIALS, dtype=int)
    for i, h in enumerate(hidden):
        duplicate_partner[i] = rng.choice([r for r in range(N_ROUTES) if r != h])

    # If stable source identity is public, the attacker sees which two routes
    # share an emitter. Exactly one of that pair is the cover route, but the
    # ID alone does not indicate which one. Randomly choose from the pair.
    guesses = np.empty(N_TRIALS, dtype=int)
    for i, (h, partner) in enumerate(zip(hidden, duplicate_partner)):
        guesses[i] = rng.choice([h, partner])
    visible_result = result_rate(int(np.sum(guesses == hidden)), N_TRIALS)

    # If source IDs are hidden and there are no stable source fingerprints,
    # the candidates remain exchangeable; a random route guess is optimal.
    guesses_hidden = rng.integers(0, N_ROUTES, size=N_TRIALS)
    hidden_result = result_rate(int(np.sum(guesses_hidden == hidden)), N_TRIALS)

    return {
        "description": "Five remnants create five decoy-route signals; one of those remnants also creates the cover signal on the genuine route.",
        "visible_persistent_source_ids": {
            "attacker": "Find the two routes emitted by the same remnant, then guess which member of that pair is the cover route.",
            "result": visible_result,
            "theoretical_success": 0.5,
        },
        "source_ids_anonymized_and_no_stable_fingerprint": {
            "attacker": "No emitter linkage is observable; choose uniformly among six routes.",
            "result": hidden_result,
            "theoretical_success": 1 / 6,
        },
        "interpretation": "Source anonymity matters. If one remnant emits both its normal route and the extra cover signal, stable emitter identity narrows the genuine route to a pair.",
    }



def test_fingerprint_leakage(rng: np.random.Generator):
    """Persistent emitter fingerprints can reveal which two routes share a remnant."""
    trials = 5000
    dims = 8
    noise_levels = [0.05, 0.2, 0.5, 1.0, 2.0]
    results = {}
    for noise in noise_levels:
        hidden = rng.integers(0, N_ROUTES, size=trials)
        partner = np.empty(trials, dtype=int)
        guesses = np.empty(trials, dtype=int)
        for i, h in enumerate(hidden):
            partner[i] = rng.choice([r for r in range(N_ROUTES) if r != h])
            # Five remnant identities. One emitter supplies both the cover
            # signal on the genuine route and its normal decoy signal.
            remnant_ids = [0, 1, 2, 3, 4]
            duplicated_emitter = int(rng.integers(0, 5))
            route_emitters = {}
            remaining = [e for e in remnant_ids if e != duplicated_emitter]
            other_routes = [r for r in range(N_ROUTES) if r not in (h, partner[i])]
            route_emitters[h] = duplicated_emitter  # cover signal
            route_emitters[partner[i]] = duplicated_emitter  # same remnant's own route
            for r, e in zip(other_routes, remaining):
                route_emitters[r] = e
            latent = rng.normal(0.0, 1.0, size=(5, dims))
            obs = np.empty((N_ROUTES, dims))
            for r in range(N_ROUTES):
                obs[r] = latent[route_emitters[r]] + rng.normal(0.0, noise, size=dims)
            # Attacker's clustering attack: identify the closest signal pair,
            # infer that it came from the same remnant, then guess which one
            # of that pair is the cover.
            distances = np.sum((obs[:, None, :] - obs[None, :, :])**2, axis=2)
            distances[np.diag_indices(N_ROUTES)] = np.inf
            a, b = np.unravel_index(np.argmin(distances), distances.shape)
            guesses[i] = rng.choice([a, b])
        results[str(noise)] = result_rate(int(np.sum(guesses == hidden)), trials)
    return {
        "description": "A remnant emits both its ordinary decoy-route signal and the cover signal on the genuine route. The emitter has a persistent multi-feature fingerprint with per-signal Gaussian noise.",
        "attacker": "Cluster the six signal fingerprints, identify the closest pair as likely coming from the same remnant, then guess which member is the cover.",
        "trials_per_noise_level": trials,
        "fingerprint_dimensions": dims,
        "per_signal_noise_standard_deviation": results,
        "interpretation": "Even without an explicit source-ID field, stable signal fingerprints can reveal that two routes share an emitter, potentially narrowing the genuine route to a pair.",
    }


def test_geometry_leakage(rng: np.random.Generator):
    """If the destination and trajectories are public, signals are irrelevant."""
    hidden = rng.integers(0, N_ROUTES, size=N_TRIALS)
    # In this control the route-to-destination mapping is publicly visible and
    # exactly one route reaches the known destination.
    guesses = hidden.copy()
    return {
        "description": "The destination and complete route geometry are public, and exactly one trajectory reaches the destination.",
        "attacker": "Compute which route reaches the publicly specified destination.",
        "result": result_rate(int(np.sum(guesses == hidden)), N_TRIALS),
        "interpretation": "Signal concealment cannot hide the original if public trajectory geometry already reveals it.",
    }


def main():
    start = time.time()
    rng = np.random.default_rng(SEED)
    results = {
        "experiment": "Time-remnant concealment experiment 3",
        "seed": SEED,
        "routes": N_ROUTES,
        "trials": N_TRIALS,
        "environment": {
            "python": sys.version.split()[0],
            "platform": platform.platform(),
            "numpy": np.__version__,
        },
        "tests": {
            "A_five_signals_six_routes": test_missing_signal(rng),
            "B_six_exchangeable_signals": test_ideal_six_signal_control(rng),
            "C_repeated_observation_leakage": test_repeated_observations(rng),
            "D_source_identity_leakage": test_source_identity(rng),
            "E_stable_fingerprint_leakage": test_fingerprint_leakage(rng),
            "F_public_geometry_leakage": test_geometry_leakage(rng),
        },
        "limitations": [
            "This is an abstract statistical signal simulation, not a physical attacker simulation.",
            "The ideal six-signal control assumes exact equality of observable distributions; it does not show the particle system can implement that equality.",
            "The repeated-observation attacker is informed of the leakage model and uses a likelihood score; results are for this specified Gaussian model.",
            "The source-identity test assumes exactly one remnant emits both its ordinary decoy signal and the cover signal.",
            "The public-geometry test assumes the destination and route mapping are fully observable.",
            "No cryptographic primitive or post-quantum security claim is involved.",
        ],
    }
    results["runtime_seconds"] = time.time() - start
    out = DATA / "results.json"
    out.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))
    print(f"\nWrote {out}")


if __name__ == "__main__":
    main()
