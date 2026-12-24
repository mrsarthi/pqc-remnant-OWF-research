#!/usr/bin/env python3
"""
Exact configuration-model rejection sampler for balanced regular 6-in-12 CSP.

Parameters:
  n variables, variable degree L=5
  m = n*L/12 constraints
  each constraint contains 12 distinct variables
  hidden planted assignment has exactly 6 ones per constraint
  the two planted color classes are sampled independently as simple
  (L,6)-biregular incidence graphs, then factor nodes are paired and
  public vertex labels are randomly permuted.

The sampler is uniform over labelled simple biregular incidence graphs
conditional on simplicity: each variable has L distinguishable stubs and
each factor has 6 labelled sockets; every simple graph has the same number
of stub realizations.
"""
import argparse, json, random
from pathlib import Path

def sample_class(vertices, L, m, rng):
    # vertices: list of public/internal variable IDs for this planted class.
    n2 = len(vertices)
    var_stubs = [v for v in vertices for _ in range(L)]
    # Rejection at the whole matching level gives a uniform simple
    # biregular bipartite graph conditional on no repeated variable in a factor.
    while True:
        rng.shuffle(var_stubs)
        edges = []
        ok = True
        p = 0
        for j in range(m):
            scope = var_stubs[p:p+6]
            p += 6
            if len(set(scope)) != 6:
                ok = False
                break
            edges.append(tuple(sorted(scope)))
        if ok:
            return edges

def generate(n, seed):
    if n % 12:
        raise ValueError("n must be divisible by 12")
    L = 5
    m = n * L // 12
    if n % 2:
        raise ValueError("n must be even")
    rng = random.Random(seed)

    left = list(range(n//2))
    right = list(range(n//2, n))
    A = sample_class(left, L, m, rng)
    B = sample_class(right, L, m, rng)

    factors = [tuple(sorted(A[j] + B[j])) for j in range(m)]

    # Publicly randomize vertex labels.
    perm = list(range(n))
    rng.shuffle(perm)
    public_factors = [tuple(sorted(perm[v] for v in f)) for f in factors]

    planted = [0]*(n//2) + [1]*(n//2)
    public_planted = [0]*n
    for old, new in enumerate(perm):
        public_planted[new] = planted[old]

    rng.shuffle(public_factors)

    return {
        "n": n, "L": L, "K": 12, "R": 6, "m": m,
        "seed": seed,
        "factors": public_factors,
        "planted": public_planted,
    }

def write_instance(obj, path):
    path.write_text(json.dumps(obj, separators=(",", ":")) + "\n", encoding="utf-8")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    obj = generate(a.n, a.seed)
    write_instance(obj, Path(a.out))
    print(f"wrote {a.out}: n={obj['n']} m={obj['m']} seed={obj['seed']}")
