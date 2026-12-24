#!/usr/bin/env python3
"""Small-scale planted regular 3-uniform exact-cover hypergraph experiment.

The planted assignment is a subset S of n/3 vertices. Every hyperedge contains
exactly one vertex from S and two from its complement. Every vertex has degree d.
We count satisfying assignments (exact covers) with a backtracking solver.

This is a diagnostic experiment only; it does not establish cryptographic hardness.
"""
from __future__ import annotations
import argparse
import csv
import json
import random
import time
from pathlib import Path
from typing import List, Tuple


def generate_instance(n: int, d: int, seed: int) -> tuple[list[tuple[int, int, int]], set[int]]:
    if n % 3:
        raise ValueError("n must be divisible by 3")
    if d < 2:
        raise ValueError("d must be >= 2 for the locked-factor-graph condition")
    rng = random.Random(seed)
    planted = set(rng.sample(range(n), n // 3))
    nonplanted = [v for v in range(n) if v not in planted]
    m = n * d // 3
    planted_stubs = [v for v in planted for _ in range(d)]
    other_stubs = [v for v in nonplanted for _ in range(d)]
    rng.shuffle(planted_stubs)

    # Pair non-planted stubs so no hyperedge contains a repeated vertex.
    for _ in range(10000):
        rng.shuffle(other_stubs)
        pairs = [(other_stubs[2*i], other_stubs[2*i+1]) for i in range(m)]
        if all(a != b for a, b in pairs):
            break
    else:
        raise RuntimeError("Could not pair stubs without repeated vertices")

    edges = [(planted_stubs[i], pairs[i][0], pairs[i][1]) for i in range(m)]
    # Reject duplicate hyperedges to keep the output a simple hypergraph.
    canonical = [tuple(sorted(e)) for e in edges]
    if len(set(canonical)) != len(canonical):
        # Re-sample recursively with deterministic seed advancement.
        return generate_instance(n, d, seed + 1)
    return canonical, planted


def count_exact_covers(n: int, edges: list[tuple[int, int, int]], cap: int = 2):
    """Return (solutions_found_up_to_cap, visited_nodes, first_solution).

    Search branches on the uncovered edge having the fewest currently legal
    vertices. Selecting vertex v covers every incident edge and excludes all
    other vertices in those edges.
    """
    m = len(edges)
    incident = [0] * n
    conflict = [0] * n
    edge_vertices = []
    for ei, edge in enumerate(edges):
        emask = 1 << ei
        edge_vertices.append(edge)
        for v in edge:
            incident[v] |= emask
            for u in edge:
                if u != v:
                    conflict[v] |= 1 << u

    edge_incident_vertices = [sum(1 << v for v in e) for e in edges]
    full_edges = (1 << m) - 1
    solutions = 0
    visited = 0
    first_solution = None

    def recurse(covered: int, allowed: int, chosen: tuple[int, ...]):
        nonlocal solutions, visited, first_solution
        if solutions >= cap:
            return
        visited += 1
        if covered == full_edges:
            solutions += 1
            if first_solution is None:
                first_solution = chosen
            return

        best_candidates = None
        best_count = n + 1
        remaining = full_edges ^ covered
        while remaining:
            low = remaining & -remaining
            ei = low.bit_length() - 1
            remaining ^= low
            candidates_mask = edge_incident_vertices[ei] & allowed
            c = candidates_mask.bit_count()
            if c == 0:
                return
            if c < best_count:
                best_count = c
                best_candidates = candidates_mask
                if c == 1:
                    break

        assert best_candidates is not None
        cm = best_candidates
        while cm and solutions < cap:
            low = cm & -cm
            cm ^= low
            v = low.bit_length() - 1
            recurse(covered | incident[v], allowed & ~conflict[v], chosen + (v,))

    recurse(0, (1 << n) - 1, ())
    return solutions, visited, first_solution


def run(output: Path, sizes: list[int], degrees: list[int], trials: int, cap: int):
    rows = []
    for n in sizes:
        for d in degrees:
            for trial in range(trials):
                seed = 20261221 + 100000*n + 1000*d + trial
                edges, planted = generate_instance(n, d, seed)
                start = time.perf_counter()
                count, nodes, solution = count_exact_covers(n, edges, cap=cap)
                elapsed = time.perf_counter() - start
                rows.append({
                    "n": n, "degree_d": d, "m_edges": len(edges),
                    "trial": trial, "seed": seed,
                    "solution_count_capped": count,
                    "count_cap": cap,
                    "unique_within_cap": count == 1,
                    "multiple_solutions_detected": count >= 2,
                    "search_nodes": nodes,
                    "search_seconds": round(elapsed, 6),
                    "planted_solution_verified": all(sum(v in e for v in planted) == 1 for e in edges),
                    "first_solution_equals_planted": solution is not None and set(solution) == planted,
                    "planted_solution": ",".join(map(str, sorted(planted))),
                    "hyperedges": ";".join(",".join(map(str,e)) for e in edges),
                })
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    summary = {}
    for n in sizes:
        for d in degrees:
            group = [r for r in rows if r["n"] == n and r["degree_d"] == d]
            summary[f"n={n},d={d}"] = {
                "trials": len(group),
                "unique_detected": sum(r["unique_within_cap"] for r in group),
                "multiple_detected": sum(r["multiple_solutions_detected"] for r in group),
                "median_search_nodes": sorted(r["search_nodes"] for r in group)[len(group)//2],
                "max_search_nodes": max(r["search_nodes"] for r in group),
                "median_seconds": sorted(r["search_seconds"] for r in group)[len(group)//2],
            }
    summary_path = output.with_suffix(".summary.json")
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return rows, summary


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--output", default="data/locked_exact_cover_results.csv")
    p.add_argument("--sizes", default="12,15,18,21,24")
    p.add_argument("--degrees", default="2,3,4")
    p.add_argument("--trials", type=int, default=10)
    p.add_argument("--cap", type=int, default=2)
    args = p.parse_args()
    rows, summary = run(Path(args.output), [int(x) for x in args.sizes.split(",")],
                        [int(x) for x in args.degrees.split(",")], args.trials, args.cap)
    print(json.dumps({"instances": len(rows), "summary": summary}, indent=2))

if __name__ == "__main__":
    main()
