#!/usr/bin/env python3
"""Planted 2-in-4 SAT on random 3-regular 4-uniform hypergraphs.

Each hyperedge must contain exactly two selected vertices. We generate a
3-regular factor graph conditioned on a hidden balanced assignment, so the
hidden assignment and its global complement are always solutions.

Attacks measured:
  * DPLL-style backtracking with exact cardinality propagation;
  * belief propagation (BP) from random message initializations.

This is a small empirical diagnostic of the specific quiet-planted locked-CSP
regime discussed by Zdeborova & Krzakala (2011), not a cryptographic proof.
"""
from __future__ import annotations
import argparse, csv, json, random, time
from pathlib import Path


def pair_stubs(stubs: list[int], rng: random.Random) -> list[tuple[int, int]]:
    m = len(stubs) // 2
    for _ in range(20000):
        rng.shuffle(stubs)
        pairs = [(stubs[2*i], stubs[2*i+1]) for i in range(m)]
        if all(a != b for a,b in pairs):
            return pairs
    raise RuntimeError("Could not make distinct-vertex pairs")


def generate_instance(n: int, degree: int, seed: int):
    if n % 4:
        raise ValueError("n must be divisible by 4")
    if degree < 2:
        raise ValueError("degree must be >= 2")
    rng = random.Random(seed)
    planted = set(rng.sample(range(n), n//2))
    unplanted = [v for v in range(n) if v not in planted]
    m = n * degree // 4
    ones_stubs = [v for v in planted for _ in range(degree)]
    zeros_stubs = [v for v in unplanted for _ in range(degree)]
    one_pairs = pair_stubs(ones_stubs, rng)
    zero_pairs = pair_stubs(zeros_stubs, rng)
    edges = [tuple(sorted(one_pairs[i] + zero_pairs[i])) for i in range(m)]
    if len(set(edges)) != len(edges):
        return generate_instance(n, degree, seed + 1)
    if any(len(set(e)) != 4 for e in edges):
        raise AssertionError("Repeated vertex inside an edge")
    assert all(sum(v in planted for v in e) == 2 for e in edges)
    degs = [sum(v in e for e in edges) for v in range(n)]
    assert all(d == degree for d in degs)
    return edges, planted


def dpll_count(n: int, edges: list[tuple[int,...]], cap: int=3, node_limit: int=2_000_000):
    """Count solutions up to cap with propagation for sum(edge vars)=2."""
    incident = [[] for _ in range(n)]
    for ei,e in enumerate(edges):
        for v in e: incident[v].append(ei)

    nodes = 0
    solutions = 0
    first = None
    hit_limit = False

    def propagate(a):
        # a is a list of -1,0,1. Repeat exact-cardinality implications.
        changed = True
        while changed:
            changed = False
            for e in edges:
                ones = sum(a[v] == 1 for v in e)
                unknown = [v for v in e if a[v] == -1]
                if ones > 2 or ones + len(unknown) < 2:
                    return False
                forced = 0 if ones == 2 else (1 if ones + len(unknown) == 2 else -1)
                if forced != -1:
                    for v in unknown:
                        a[v] = forced
                        changed = True
        return True

    def recurse(a):
        nonlocal nodes, solutions, first, hit_limit
        if solutions >= cap: return
        nodes += 1
        if nodes > node_limit:
            hit_limit = True
            return
        if not propagate(a): return
        unassigned = [v for v in range(n) if a[v] == -1]
        if not unassigned:
            solutions += 1
            if first is None: first = tuple(i for i,v in enumerate(a) if v == 1)
            return
        # Choose a variable in the tightest partially assigned constraint.
        best_v = None
        best_score = -1.0
        for e in edges:
            unknown = [v for v in e if a[v] == -1]
            if not unknown: continue
            ones = sum(a[v] == 1 for v in e)
            slack = len(unknown) - (2 - ones)
            score = 1.0 / (1 + max(0, slack))
            for v in unknown:
                if score > best_score:
                    best_score, best_v = score, v
        if best_v is None:
            return
        # Branch 0 first, then 1.
        for value in (0,1):
            b = a.copy(); b[best_v] = value
            recurse(b)
            if solutions >= cap or hit_limit: return

    recurse([-1]*n)
    return {"solutions_capped": solutions, "nodes": nodes, "hit_node_limit": hit_limit,
            "first_solution": None if first is None else ",".join(map(str, first))}


def bp_run(n: int, edges: list[tuple[int,...]], seed: int, max_iter: int=1000, damping: float=0.5):
    rng = random.Random(seed)
    # Directed variable-to-factor and factor-to-variable probabilities.
    v2f = {}
    f2v = {}
    incident = [[] for _ in range(n)]
    for a,e in enumerate(edges):
        for v in e:
            incident[v].append(a)
            v2f[(v,a)] = min(0.999, max(0.001, 0.5 + rng.uniform(-0.499,0.499)))
            f2v[(a,v)] = 0.5

    def prob_k(ps, k):
        dp = [1.0] + [0.0]*len(ps)
        for p in ps:
            for j in range(len(ps),0,-1):
                dp[j] = dp[j]*(1-p) + dp[j-1]*p
            dp[0] *= (1-p)
        return dp[k]

    converged = False
    for it in range(1, max_iter+1):
        new_f2v = {}
        maxdiff = 0.0
        for a,e in enumerate(edges):
            for v in e:
                ps = [v2f[(u,a)] for u in e if u != v]
                # If x_v=1, other three must contain exactly one 1;
                # if x_v=0, they must contain exactly two 1s.
                p1 = prob_k(ps, 1)
                p0 = prob_k(ps, 2)
                q = p1 / (p1 + p0) if p1+p0 else 0.5
                old = f2v[(a,v)]
                val = damping*old + (1-damping)*q
                new_f2v[(a,v)] = val
                maxdiff = max(maxdiff, abs(val-old))
        f2v = new_f2v
        new_v2f = {}
        for v in range(n):
            for a in incident[v]:
                odds1 = 1.0
                odds0 = 1.0
                for b in incident[v]:
                    if b == a: continue
                    q = min(1-1e-12, max(1e-12, f2v[(b,v)]))
                    odds1 *= q
                    odds0 *= (1-q)
                val = odds1/(odds1+odds0) if odds1+odds0 else 0.5
                old = v2f[(v,a)]
                new_v2f[(v,a)] = damping*old + (1-damping)*val
                maxdiff = max(maxdiff, abs(new_v2f[(v,a)]-old))
        v2f = new_v2f
        if maxdiff < 1e-9:
            converged = True
            break

    beliefs = []
    for v in range(n):
        o1 = 1.0; o0 = 1.0
        for a in incident[v]:
            q = min(1-1e-12, max(1e-12, f2v[(a,v)]))
            o1 *= q; o0 *= 1-q
        beliefs.append(o1/(o1+o0) if o1+o0 else 0.5)
    rounded = [1 if p >= 0.5 else 0 for p in beliefs]
    return {"iterations": it, "converged": converged,
            "rounded_valid": all(sum(rounded[v] for v in e)==2 for e in edges),
            "beliefs": beliefs, "rounded": rounded}


def run(output: Path, sizes: list[int], degrees: list[int], trials: int, node_limit: int):
    rows=[]
    for n in sizes:
        for degree in degrees:
            for trial in range(trials):
                seed=20261221+1000*n+100*degree+trial
                edges, planted=generate_instance(n,degree,seed)
                t0=time.perf_counter(); dpll=dpll_count(n,edges,cap=3,node_limit=node_limit); dtime=time.perf_counter()-t0
                bp=bp_run(n,edges,seed+500000)
                overlap=sum(bp["rounded"][v] == (1 if v in planted else 0) for v in range(n))/n
                mean_bias=sum(abs(2*p-1) for p in bp["beliefs"])/n
                rows.append({
                    "n":n,"degree":degree,"arity":4,"target_ones_per_edge":2,"m_edges":len(edges),
                    "trial":trial,"seed":seed,"dpll_solutions_capped":dpll["solutions_capped"],
                    "dpll_nodes":dpll["nodes"],"dpll_hit_node_limit":dpll["hit_node_limit"],
                    "dpll_seconds":round(dtime,6),"bp_iterations":bp["iterations"],
                    "bp_converged":bp["converged"],"bp_rounded_valid":bp["rounded_valid"],
                    "bp_mean_abs_bias":round(mean_bias,6),
                    "bp_overlap_with_planted_or_complement":round(max(overlap,1-overlap),6),
                    "planted":",".join(map(str,sorted(planted))),
                    "edges":";".join(",".join(map(str,e)) for e in edges),
                })
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)
    summary={}
    for n in sizes:
        for degree in degrees:
            group=[r for r in rows if r["n"]==n and r["degree"]==degree]
            ns=sorted(r["dpll_nodes"] for r in group)
            summary[f"n={n},d={degree}"]={"trials":len(group),"solutions_capped_histogram":{
                str(k):sum(r["dpll_solutions_capped"]==k for r in group) for k in range(4)},
                "median_dpll_nodes":ns[len(ns)//2],"max_dpll_nodes":max(ns),
                "node_limit_hits":sum(r["dpll_hit_node_limit"] for r in group),
                "bp_valid_roundings":sum(r["bp_rounded_valid"] for r in group),
                "bp_mean_abs_bias":sum(r["bp_mean_abs_bias"] for r in group)/len(group),
                "bp_mean_overlap_to_nearer_of_planted_pair":sum(r["bp_overlap_with_planted_or_complement"] for r in group)/len(group)}
    outjson=output.with_suffix(".summary.json");outjson.write_text(json.dumps(summary,indent=2),encoding="utf-8")
    return rows,summary


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',default='data/planted_2in4_results.csv')
    p.add_argument('--sizes',default='24,32,40,48,64,80');p.add_argument('--degrees',default='3,4');p.add_argument('--trials',type=int,default=10)
    p.add_argument('--node-limit',type=int,default=2000000);a=p.parse_args()
    _,s=run(Path(a.output),[int(z) for z in a.sizes.split(',')],[int(z) for z in a.degrees.split(',')],a.trials,a.node_limit)
    print(json.dumps(s,indent=2))
if __name__=='__main__':main()
