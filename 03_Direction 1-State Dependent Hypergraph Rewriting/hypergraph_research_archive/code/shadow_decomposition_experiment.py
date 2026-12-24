from __future__ import annotations
import argparse, csv, itertools, random, time
from collections import defaultdict

import networkx as nx


def gen_linear_3hypergraph(n: int, m: int, seed: int):
    """Random-greedy simple 3-uniform hypergraph with pairwise linearity.

    Linear = no pair of vertices occurs in more than one hyperedge.
    This is a concrete sampling distribution for the experiment, not claimed uniform.
    """
    rng = random.Random(seed)
    edges = []
    edge_set = set()
    used_pairs = set()
    attempts = 0
    max_attempts = 500 * m + 10000
    while len(edges) < m and attempts < max_attempts:
        attempts += 1
        e = tuple(sorted(rng.sample(range(n), 3)))
        if e in edge_set:
            continue
        pairs = [tuple(sorted(p)) for p in itertools.combinations(e, 2)]
        if any(p in used_pairs for p in pairs):
            continue
        edges.append(e)
        edge_set.add(e)
        used_pairs.update(pairs)
    if len(edges) != m:
        raise RuntimeError(f"could not generate m={m} linear triples; got {len(edges)}")
    return sorted(edges), attempts


def shadow_graph(n: int, hyperedges):
    G = nx.Graph()
    G.add_nodes_from(range(n))
    for a, b, c in hyperedges:
        G.add_edges_from(((a, b), (a, c), (b, c)))
    return G


def triangle_index(G):
    triangles = []
    edge_to_triangles = defaultdict(list)
    for tri in nx.enumerate_all_cliques(G):
        if len(tri) > 3:
            break
        if len(tri) != 3:
            continue
        t = tuple(sorted(tuple(sorted(e)) for e in itertools.combinations(tri, 2)))
        idx = len(triangles)
        triangles.append(t)
        for e in t:
            edge_to_triangles[e].append(idx)
    return triangles, edge_to_triangles


def exact_cover_solver(G, seed: int, timeout: float):
    """Any-solution exact triangle decomposition via Algorithm-X-style branching."""
    rng = random.Random(seed)
    start = time.perf_counter()
    edges = [tuple(sorted(e)) for e in G.edges()]
    if len(edges) % 3:
        return False, 0, time.perf_counter() - start, 0, "divisibility"
    triangles, edge_to_triangles = triangle_index(G)
    uncovered = set(edges)
    nodes = 0

    def rec():
        nonlocal nodes
        nodes += 1
        if time.perf_counter() - start >= timeout:
            raise TimeoutError
        if not uncovered:
            return True
        candidates = list(uncovered)
        rng.shuffle(candidates)
        best = None
        for e in candidates:
            opts = [
                ti for ti in edge_to_triangles[e]
                if all(x in uncovered for x in triangles[ti])
            ]
            if not opts:
                return False
            if best is None or len(opts) < len(best[1]):
                best = (e, opts)
                if len(opts) == 1:
                    break
        _, opts = best
        rng.shuffle(opts)
        for ti in opts:
            chosen = triangles[ti]
            for e in chosen:
                uncovered.remove(e)
            if rec():
                return True
            for e in chosen:
                uncovered.add(e)
        return False

    try:
        ok = rec()
        return ok, nodes, time.perf_counter() - start, len(triangles), "solved" if ok else "unsat"
    except TimeoutError:
        return None, nodes, time.perf_counter() - start, len(triangles), "timeout"


def random_greedy_solver(G, seed: int, trials: int, timeout: float):
    rng = random.Random(seed)
    start = time.perf_counter()
    edges = [tuple(sorted(e)) for e in G.edges()]
    triangles, edge_to_triangles = triangle_index(G)
    for trial in range(1, trials + 1):
        if time.perf_counter() - start >= timeout:
            break
        uncovered = set(edges)
        while uncovered:
            if time.perf_counter() - start >= timeout:
                return False, trial, time.perf_counter() - start
            e = rng.choice(tuple(uncovered))
            opts = [
                ti for ti in edge_to_triangles[e]
                if all(x in uncovered for x in triangles[ti])
            ]
            if not opts:
                break
            chosen = triangles[rng.choice(opts)]
            for x in chosen:
                uncovered.remove(x)
        if not uncovered:
            return True, trial, time.perf_counter() - start
    return False, trial, time.perf_counter() - start


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/shadow_decomposition_results.csv")
    ap.add_argument("--timeout", type=float, default=2.0)
    ap.add_argument("--random-trials", type=int, default=100)
    args = ap.parse_args()

    rows = []
    ns = [40, 50, 60, 80]
    degrees = [3, 6, 9, 12]  # hypergraph degree; shadow graph degree = 2d
    seeds = [0, 1, 2, 3, 4]
    for d in degrees:
        for n in ns:
            if (n * d) % 3:
                continue
            m = n * d // 3
            for seed in seeds:
                hg, gen_attempts = gen_linear_3hypergraph(n, m, seed=100000 + 1000*d + 10*n + seed)
                G = shadow_graph(n, hg)
                ok, nodes, elapsed, tri_count, status = exact_cover_solver(
                    G, seed=seed, timeout=args.timeout
                )
                rg_ok, rg_trials, rg_elapsed = random_greedy_solver(
                    G, seed=900000 + seed, trials=args.random_trials, timeout=args.timeout
                )
                rows.append({
                    "n": n,
                    "hypergraph_degree": d,
                    "shadow_graph_degree": 2*d,
                    "hyperedges": m,
                    "shadow_edges": G.number_of_edges(),
                    "triangles_in_shadow": tri_count,
                    "generator_attempts": gen_attempts,
                    "exact_status": status,
                    "exact_nodes": nodes,
                    "exact_time_s": elapsed,
                    "random_greedy_success": int(rg_ok),
                    "random_greedy_trials": rg_trials,
                    "random_greedy_time_s": rg_elapsed,
                })

    with open(args.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} rows to {args.out}")


if __name__ == "__main__":
    main()
