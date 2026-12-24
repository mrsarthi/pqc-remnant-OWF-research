#!/usr/bin/env python3
"""Time-remnant diversion architecture: six-route diagnostic.

This is a toy geometric/attacker-policy experiment, not a cryptographic
construction. It preserves the proposed story: a speedster travels along a
false trail B while creating five sequential remnants; after deployment the
original takes A and the five remnants take B,C,D,E,F.

No particle transition law is imported from compact-population-v2 because
that model does not represent protected-original/decoy roles.
"""
from __future__ import annotations
import json
import math
import random
from pathlib import Path
from statistics import mean

SEED = 20261219
TRIALS = 100_000
START = (0.0, 0.0, 0.0)
FORK = (5.0, 0.0, 0.0)
DESTINATION = (2.0, 3.0, 4.0)


def lerp(a, b, t):
    return tuple((1-t)*x + t*y for x, y in zip(a, b))


def dist(a, b):
    return math.sqrt(sum((x-y)**2 for x, y in zip(a,b)))


def make_route(start, end, bend, steps=12):
    """Quadratic Bezier polyline, used only to illustrate distinct routes."""
    out=[]
    for i in range(steps+1):
        t=i/steps
        p=tuple((1-t)**2*start[j] + 2*(1-t)*t*bend[j] + t*t*end[j] for j in range(3))
        out.append(tuple(round(v,6) for v in p))
    return out


def build_example(seed=SEED):
    rng=random.Random(seed)
    # False trail B, followed by the speedster during remnant deployment.
    false_trail=[lerp(START,FORK,i/12) for i in range(13)]
    # Five remnants are born successively along the false trail. The creation
    # chain is O -> R1 -> R2 -> ... -> R5; each parent remains active.
    creation=[]
    for i in range(1,6):
        creation.append({
            "remnant": f"R{i}",
            "creator": "Original" if i==1 else f"R{i-1}",
            "birth_time": i,
            "birth_position": tuple(round(v,6) for v in lerp(START,FORK,i/6)),
        })
    # By the time deployment completes, older remnants have travelled farther
    # along the common B trail. Each takes its next route from its own current
    # location; the original reaches the fork and turns onto A.
    release_positions={
        f"R{i}": tuple(round(v,6) for v in lerp(START,FORK, 1-(i-1)/6))
        for i in range(1,6)
    }
    # After deployment: Original takes A; R1 continues B; R2..R5 take C..F.
    endpoints={
        "Original/A": DESTINATION,
        "R1/B": (-4.0, 1.0, 2.0),
        "R2/C": (1.0, 7.0, -2.0),
        "R3/D": (8.0, -3.0, 1.0),
        "R4/E": (-5.0, -4.0, 5.0),
        "R5/F": (7.0, 6.0, -4.0),
    }
    routes={"Original/A": make_route(FORK, DESTINATION, (5.5,1.5,2.0))}
    for idx, name in enumerate(["R1/B","R2/C","R3/D","R4/E","R5/F"], start=1):
        end=endpoints[name]
        route_start=release_positions[f"R{idx}"]
        bend=tuple((route_start[j]+end[j])/2 + rng.uniform(-1.5,1.5) for j in range(3))
        routes[name]=make_route(route_start,end,bend)
    return {
        "start": START,
        "common_false_trail_B": false_trail,
        "destination": DESTINATION,
        "creation_chain": creation,
        "release_positions": {"Original": FORK, **release_positions},
        "routes_after_divergence": routes,
        "route_endpoints": {k:v for k,v in endpoints.items()},
        "note": "Illustrative geometry only; attacker outcome depends on information/pursuit model.",
    }


def wilson(successes, n, z=1.959963984540054):
    p=successes/n
    den=1+z*z/n
    center=(p+z*z/(2*n))/den
    half=z*math.sqrt((p*(1-p)+z*z/(4*n))/n)/den
    return [center-half, center+half]


def run_trials(trials=TRIALS, seed=SEED):
    rng=random.Random(seed)
    outcomes={
        "full_information_destination_known": 0,
        "six_tracks_hidden_destination_five_distinct_attackers": 0,
        "six_tracks_hidden_destination_five_independent_attackers": 0,
        "only_five_decoy_signals_visible": 0,
        "strongest_five_decoy_signals_naive_pursuers": 0,
        "strongest_five_decoy_signals_informed_adversary": 0,
    }
    total_wraiths_chasing_original={k:0 for k in outcomes}
    for _ in range(trials):
        # 1. Public coordinates + public destination: A is exactly the route
        # whose endpoint equals D. Every capable wraith selects A.
        chosen=["Original/A"]*5
        outcomes["full_information_destination_known"] += int("Original/A" not in chosen)
        total_wraiths_chasing_original["full_information_destination_known"] += chosen.count("Original/A")

        # 2. Six observationally exchangeable tracks; five attackers choose
        # five different tracks. Escape iff the original is the omitted track.
        chosen=rng.sample(["Original/A","R1/B","R2/C","R3/D","R4/E","R5/F"],5)
        outcomes["six_tracks_hidden_destination_five_distinct_attackers"] += int("Original/A" not in chosen)
        total_wraiths_chasing_original["six_tracks_hidden_destination_five_distinct_attackers"] += chosen.count("Original/A")

        # 3. Five attackers choose independently among six tracks.
        chosen=[rng.choice(["Original/A","R1/B","R2/C","R3/D","R4/E","R5/F"]) for _ in range(5)]
        outcomes["six_tracks_hidden_destination_five_independent_attackers"] += int("Original/A" not in chosen)
        total_wraiths_chasing_original["six_tracks_hidden_destination_five_independent_attackers"] += chosen.count("Original/A")

        # 4. Only the five decoy beacons are observable. This is an explicit
        # strong assumption: original's trail is undetectable by the attacker.
        chosen=["R1/B","R2/C","R3/D","R4/E","R5/F"]
        outcomes["only_five_decoy_signals_visible"] += int("Original/A" not in chosen)
        total_wraiths_chasing_original["only_five_decoy_signals_visible"] += chosen.count("Original/A")

        # 5. Decoys emit stronger lures; naive signal-followers chase the five
        # loudest tracks. They all follow decoys, but their rule is exploitable.
        chosen=["R1/B","R2/C","R3/D","R4/E","R5/F"]
        outcomes["strongest_five_decoy_signals_naive_pursuers"] += int("Original/A" not in chosen)
        total_wraiths_chasing_original["strongest_five_decoy_signals_naive_pursuers"] += chosen.count("Original/A")

        # 6. An informed adversary knows loud = decoy and chooses the quiet
        # candidate. This demonstrates policy inversion, not cryptanalysis.
        chosen=["Original/A"]*5
        outcomes["strongest_five_decoy_signals_informed_adversary"] += int("Original/A" not in chosen)
        total_wraiths_chasing_original["strongest_five_decoy_signals_informed_adversary"] += chosen.count("Original/A")

    rows={}
    for name, successes in outcomes.items():
        rows[name]={
            "trials":trials,
            "original_escape_successes":successes,
            "original_escape_rate":successes/trials,
            "wilson_95_ci":wilson(successes,trials),
            "mean_wraiths_chasing_original":total_wraiths_chasing_original[name]/trials,
        }
    return rows


def repeated_execution_diagnostic(trials=20_000, seed=SEED+1):
    """Fresh geometry each run; compare observable threat models.

    If destination is public, fresh decoy endpoints don't hide A. If every
    candidate is exchangeable and destination is hidden, each run remains a
    fresh 5-of-6 assignment with 1/6 escape chance.
    """
    rng=random.Random(seed)
    known_target_correct=0
    hidden_target_escape=0
    for i in range(trials):
        _=build_example(seed=rng.randrange(2**32)) # new routes/decoy geometry
        # Public target always identifies the route ending at D.
        known_target_correct += 1
        # With no stable IDs or leakage, random distinct assignment repeats
        # the one-in-six probability on each independent execution.
        chosen=rng.sample(range(6),5)
        hidden_target_escape += int(0 not in chosen) # index 0 is original
    return {
        "trials":trials,
        "fresh_decoys_public_destination":{
            "original_identification_rate":known_target_correct/trials,
            "interpretation":"New fake endpoints do not conceal a fixed, publicly known destination."
        },
        "fresh_exchangeable_routes_hidden_destination":{
            "original_escape_rate":hidden_target_escape/trials,
            "theoretical_rate":1/6,
            "interpretation":"Independent rerandomization prevents simple persistent-ID learning, but does not improve the per-run 5-of-6 selection probability."
        }
    }


def main():
    root=Path(__file__).resolve().parents[1]
    example=build_example()
    results={
        "experiment":"Six-route time-remnant diversion diagnostic",
        "seed":SEED,
        "assumptions":{
            "one_original":1,
            "remnants":5,
            "wraiths":5,
            "creation":"Original creates R1; R1 creates R2; ...; R4 creates R5. Each creator remains active.",
            "divergence":"Original takes A to D=(2,3,4); R1 continues B; R2..R5 take C..F.",
            "dynamics":"Illustrative 3D route geometry only; not the prior compact-population-v2 equations.",
        },
        "attacker_policy_results":run_trials(),
        "repeated_execution":repeated_execution_diagnostic(),
        "example_geometry":example,
        "analytical_probabilities":{
            "five_distinct_attackers_choose_five_of_six_uniformly":1/6,
            "five_independent_attackers_choose_uniformly_with_replacement":(5/6)**5,
            "public_destination_and_exact_route_coordinates":0.0,
            "only_five_decoy_signals_observable_assumption":1.0,
        },
        "limitations":[
            "This measures route selection under stated attacker policies, not a cryptographic hardness problem.",
            "The 100% decoy-only result assumes the original leaves no observable trail and the attacker has no independent sensor or public destination clue.",
            "If the destination and route coordinates are public, the genuine route is trivially identifiable.",
            "A realistic pursuer behavior model and a defined signal-generation mechanism are still needed.",
            "No claim of computational or post-quantum security is made."
        ]
    }
    (root/"data"/"results.json").write_text(json.dumps(results,indent=2))
    (root/"data"/"example_routes.json").write_text(json.dumps(example,indent=2))
    print(json.dumps({"attacker_policy_results":results["attacker_policy_results"],"repeated_execution":results["repeated_execution"]},indent=2))

if __name__=="__main__":
    main()
