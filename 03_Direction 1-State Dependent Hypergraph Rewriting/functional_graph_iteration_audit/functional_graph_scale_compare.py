#!/usr/bin/env python3
"""Compare exact-binary lattice maps against uniform random mappings.

For k=n*ell, the state space has N=2^k points. The script enumerates each
map exactly, computes complete functional-graph invariants in O(N), and
compares independently sampled A matrices with uniform random functions on
same-size domains.

Requires: numpy, numba.
"""
from __future__ import annotations
import argparse, json, math, os, time
from pathlib import Path
import numpy as np
from numba import njit


@njit(cache=True)
def build_lattice_map(n: int, ell: int, A: np.ndarray) -> np.ndarray:
    k = n * ell
    N = 1 << k
    q = 1 << ell
    out = np.empty(N, dtype=np.int32)
    for x in range(N):
        ycode = 0
        for r in range(n):
            acc = 0
            for i in range(n):
                base = i * ell
                for bit in range(ell):
                    bj = (x >> (base + bit)) & 1
                    if bj:
                        acc -= A[r, base + bit]
            acc &= (q - 1)
            ycode |= acc << (r * ell)
        out[x] = ycode
    return out


@njit(cache=True)
def graph_core(f: np.ndarray, sample_ids: np.ndarray, times: np.ndarray):
    N = len(f)
    indeg = np.zeros(N, dtype=np.int32)
    for u in range(N):
        indeg[f[u]] += 1

    # Preserve the ORIGINAL indegree distribution before Kahn peeling mutates it.
    indeg_hist = np.zeros(12, dtype=np.int64)  # 0..10, 11 means >=11
    indeg_sum = 0.0
    indeg_sq_sum = 0.0
    max_indeg = 0
    for u in range(N):
        d = indeg[u]
        indeg_sum += d
        indeg_sq_sum += d * d
        if d > max_indeg:
            max_indeg = d
        if d >= 11:
            indeg_hist[11] += 1
        else:
            indeg_hist[d] += 1

    queue = np.empty(N, dtype=np.int32)
    tail = 0
    for u in range(N):
        if indeg[u] == 0:
            queue[tail] = u
            tail += 1

    head = 0
    while head < tail:
        u = queue[head]
        head += 1
        v = f[u]
        indeg[v] -= 1
        if indeg[v] == 0:
            queue[tail] = v
            tail += 1

    cycle_nodes = N - tail
    comp = np.full(N, -1, dtype=np.int32)
    cycle_lens = np.zeros(cycle_nodes, dtype=np.int32)
    ncycles = 0
    for u in range(N):
        if indeg[u] > 0 and comp[u] == -1:
            v = u
            clen = 0
            while comp[v] == -1:
                comp[v] = ncycles
                clen += 1
                v = f[v]
            cycle_lens[ncycles] = clen
            ncycles += 1

    # Distance to cycle and weak-component labels for pruned tree vertices.
    dist = np.zeros(N, dtype=np.int32)
    for z in range(tail - 1, -1, -1):
        u = queue[z]
        v = f[u]
        dist[u] = dist[v] + 1
        comp[u] = comp[v]

    # Height of each reverse in-tree: longest path from a leaf to this node.
    height = np.zeros(N, dtype=np.int32)
    for z in range(tail):
        u = queue[z]
        v = f[u]
        h = height[u] + 1
        if h > height[v]:
            height[v] = h

    # Preimage-image profile: |f^t(domain)| = #cycle nodes + #tree nodes
    # whose reverse-tree height is at least t.
    hist = np.zeros(N + 1, dtype=np.int64)
    for z in range(tail):
        hist[height[queue[z]]] += 1
    suffix = np.zeros(N + 2, dtype=np.int64)
    for h in range(N, -1, -1):
        suffix[h] = suffix[h + 1] + hist[h]
    profile = np.empty(len(times), dtype=np.int64)
    for j in range(len(times)):
        t = times[j]
        if t == 0:
            profile[j] = N
        elif t > N:
            profile[j] = cycle_nodes
        else:
            profile[j] = cycle_nodes + suffix[t]

    comp_size = np.zeros(ncycles, dtype=np.int64)
    for u in range(N):
        comp_size[comp[u]] += 1

    max_cycle = 0
    sum_cycle = 0
    for j in range(ncycles):
        L = cycle_lens[j]
        sum_cycle += L
        if L > max_cycle:
            max_cycle = L
    max_comp = 0
    for j in range(ncycles):
        if comp_size[j] > max_comp:
            max_comp = comp_size[j]

    sample_tail = np.empty(len(sample_ids), dtype=np.int32)
    sample_cycle = np.empty(len(sample_ids), dtype=np.int32)
    for j in range(len(sample_ids)):
        u = sample_ids[j]
        sample_tail[j] = dist[u]
        sample_cycle[j] = cycle_lens[comp[u]]

    # Summary values, plus raw compact arrays for aggregate comparisons.
    summary = np.empty(12, dtype=np.float64)
    summary[0] = N
    summary[1] = (N - 0)  # image size at t=1 is separately in profile
    summary[2] = cycle_nodes
    summary[3] = ncycles
    summary[4] = max_cycle
    summary[5] = sum_cycle / max(1, ncycles)
    summary[6] = max_comp
    summary[7] = np.max(dist)
    summary[8] = np.mean(sample_tail)
    summary[9] = np.mean(sample_cycle)
    summary[10] = indeg_sq_sum / N - (indeg_sum / N) ** 2
    summary[11] = max_indeg
    return summary, profile, indeg_hist, cycle_lens[:ncycles].copy(), comp_size, sample_tail, sample_cycle


def quantile(a, p):
    return float(np.quantile(a, p)) if len(a) else 0.0


def run_one(f, label, rng, times, sample_count):
    N = len(f)
    sample_ids = rng.integers(0, N, size=sample_count, dtype=np.int64)
    t0 = time.perf_counter()
    core = graph_core(f, sample_ids, times.astype(np.int64))
    elapsed = time.perf_counter() - t0
    s, prof, ih, cyc, comps, st, sc = core
    return {
        "label": label,
        "N": N,
        "image_ratio": float(prof[1] / N) if len(prof) > 1 and times[1] == 1 else float(np.count_nonzero(ih[1:]) / N),
        "cycle_node_ratio": float(s[2] / N),
        "cycle_nodes": int(s[2]),
        "num_cycles": int(s[3]),
        "max_cycle": int(s[4]),
        "mean_cycle_length_across_cycles": float(s[5]),
        "max_component_size": int(s[6]),
        "max_tail": int(s[7]),
        "sample_tail_mean": float(s[8]),
        "sample_tail_median": quantile(st, .5),
        "sample_tail_q90": quantile(st, .9),
        "sample_cycle_mean": float(s[9]),
        "sample_cycle_median": quantile(sc, .5),
        "sample_cycle_q90": quantile(sc, .9),
        "indegree_variance": float(s[10]),
        "max_indegree": int(s[11]),
        "indegree_hist_0_to_10_plus": [int(x) for x in ih],
        "image_profile": {str(int(t)): int(v) for t, v in zip(times, prof)},
        "cycle_length_summary": {
            "count": int(len(cyc)), "median": quantile(cyc, .5),
            "q90": quantile(cyc, .9), "max": int(cyc.max()) if len(cyc) else 0
        },
        "component_size_summary": {
            "count": int(len(comps)), "median": quantile(comps, .5),
            "q90": quantile(comps, .9), "max": int(comps.max()) if len(comps) else 0
        },
        "graph_stats_seconds": elapsed,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--outdir", default="functional_graph_scale_results")
    ap.add_argument("--matrix-reps", type=int, default=3)
    ap.add_argument("--random-reps", type=int, default=5)
    ap.add_argument("--sample-count", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=20261224)
    ap.add_argument("--ks", default="16,18,20,22")
    args = ap.parse_args()

    outdir = Path(args.outdir); outdir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(args.seed)
    times = np.array([0,1,2,4,8,16,32,64,128,256,512,1024,2048,4096,8192,16384,32768,65536], dtype=np.int64)
    # Several decompositions of each k test whether the graph statistics
    # depend on the (n,ell) factorization, not just the total state width.
    decomps = {
        16: [(4,4),(2,8),(8,2),(16,1)],
        18: [(3,6),(6,3),(9,2),(2,9)],
        20: [(4,5),(5,4),(10,2),(2,10)],
        22: [(11,2),(2,11)],
    }
    # k=22 has a 1x22 setting too, but omit it from the default campaign to
    # keep coefficients and parameter regimes representative.
    decomps[22] = [(11,2),(2,11)]
    all_rows = []
    started = time.perf_counter()
    for k in [int(x) for x in args.ks.split(",") if x.strip()]:
        N = 1 << k
        if N >= 1 << 31:
            raise ValueError("N must fit the int32 state representation")
        pairs = decomps.get(k)
        if not pairs:
            raise ValueError(f"No decompositions configured for k={k}")
        print(f"\n=== k={k}, N={N:,} ===", flush=True)

        # Uniform random mappings, matched to exactly the same domain size.
        for j in range(args.random_reps):
            f = rng.integers(0, N, size=N, dtype=np.int32)
            row = run_one(f, f"random_k{k}_rep{j}", rng, times, args.sample_count)
            row.update({"kind":"random_mapping", "k":k, "n":None, "ell":None, "rep":j})
            all_rows.append(row)
            del f
            print(f"random {j+1}/{args.random_reps}: image={row['image_ratio']:.5f} cycles={row['num_cycles']} tailmax={row['max_tail']}", flush=True)

        for n, ell in pairs:
            for j in range(args.matrix_reps):
                q = 1 << ell
                A = rng.integers(0, q, size=(n, n*ell), dtype=np.int64)
                t0 = time.perf_counter()
                f = build_lattice_map(n, ell, A)
                build_sec = time.perf_counter() - t0
                row = run_one(f, f"lattice_k{k}_n{n}_ell{ell}_rep{j}", rng, times, args.sample_count)
                row.update({"kind":"lattice_map", "k":k, "n":n, "ell":ell, "rep":j,
                            "map_build_seconds":build_sec})
                all_rows.append(row)
                del f, A
                print(f"lattice ({n},{ell}) {j+1}/{args.matrix_reps}: image={row['image_ratio']:.5f} cycles={row['num_cycles']} tailmax={row['max_tail']} build={build_sec:.2f}s", flush=True)

        # Save incrementally, so long campaigns remain recoverable.
        with open(outdir / "scale_results_partial.json", "w") as w:
            json.dump(all_rows, w, indent=2)

    # Aggregated summaries by k and kind.
    summaries = []
    for k in sorted(set(r["k"] for r in all_rows)):
        for kind in ["random_mapping", "lattice_map"]:
            group = [r for r in all_rows if r["k"] == k and r["kind"] == kind]
            if not group: continue
            fields = ["image_ratio","cycle_node_ratio","num_cycles","max_cycle",
                      "max_tail","sample_tail_mean","sample_cycle_mean",
                      "indegree_variance","max_indegree"]
            srow = {"k":k,"N":1<<k,"kind":kind,"instances":len(group)}
            for fld in fields:
                vals = np.array([g[fld] for g in group],dtype=float)
                srow[fld+"_mean"] = float(vals.mean())
                srow[fld+"_sd_across_instances"] = float(vals.std(ddof=1)) if len(vals)>1 else 0.0
            for t in times:
                vals = np.array([g["image_profile"][str(int(t))] / (1<<k) for g in group])
                srow[f"image_ratio_t{int(t)}_mean"] = float(vals.mean())
                srow[f"image_ratio_t{int(t)}_sd"] = float(vals.std(ddof=1)) if len(vals)>1 else 0.0
            hist = np.sum(np.array([g["indegree_hist_0_to_10_plus"] for g in group],dtype=np.int64),axis=0)
            srow["pooled_indegree_hist_0_to_10_plus"] = [int(x) for x in hist]
            summaries.append(srow)

    report_json = {"metadata": {
        "date":"2026-12-24", "seed":args.seed, "matrix_reps":args.matrix_reps,
        "random_reps":args.random_reps, "sample_count_per_map":args.sample_count,
        "ks":[int(x) for x in args.ks.split(",") if x.strip()],
        "times":times.tolist(), "method":"full exact functional graph enumeration",
        "warning":"These are finite sampled maps; random-mapping similarity is not a sequentiality proof."
    }, "summaries":summaries, "instances":all_rows}
    with open(outdir / "scale_results.json", "w") as w:
        json.dump(report_json, w, indent=2)
    print(f"\nCompleted {len(all_rows)} graphs in {time.perf_counter()-started:.1f}s")
    print(json.dumps(summaries, indent=2))

if __name__ == "__main__":
    main()
