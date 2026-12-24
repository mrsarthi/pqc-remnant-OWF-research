import numpy as np
from collections import deque
import argparse


def make_map(A, n, ell):
    q = 1 << ell
    N = q ** n
    vals = np.arange(N, dtype=np.int64)
    xs = np.empty((N, n), dtype=np.int64)
    tmp = vals.copy()
    for i in range(n):
        xs[:, i] = tmp % q
        tmp //= q

    k = n * ell
    b = np.empty((N, k), dtype=np.int8)
    col = 0
    for i in range(n):
        for bit in range(ell):
            b[:, col] = (xs[:, i] >> bit) & 1
            col += 1

    y = (-b.dot(A.T)) % q
    out = np.zeros(N, dtype=np.int64)
    mul = 1
    for i in range(n):
        out += y[:, i] * mul
        mul *= q
    return out


def graph_stats(f):
    N = len(f)
    indeg = np.bincount(f, minlength=N)
    q = deque(np.where(indeg == 0)[0].tolist())
    removed = np.zeros(N, dtype=bool)
    deg = indeg.copy()
    while q:
        u = q.popleft()
        removed[u] = True
        v = f[u]
        deg[v] -= 1
        if deg[v] == 0:
            q.append(v)

    cyc = np.where(~removed)[0]
    seen = set()
    cycles = []
    for s in cyc:
        if s in seen:
            continue
        u = s
        L = 0
        while u not in seen:
            seen.add(u)
            L += 1
            u = f[u]
        cycles.append(L)

    rev = [[] for _ in range(N)]
    for u, v in enumerate(f):
        rev[v].append(u)
    dist = np.full(N, -1, dtype=np.int32)
    dq = deque(cyc.tolist())
    dist[cyc] = 0
    while dq:
        u = dq.popleft()
        for w in rev[u]:
            if dist[w] == -1:
                dist[w] = dist[u] + 1
                dq.append(w)

    return {
        "image_ratio": float(np.unique(f).size / N),
        "max_tail": int(dist.max()),
        "cycle_nodes": int(len(cyc)),
        "num_cycles": int(len(cycles)),
        "max_cycle": int(max(cycles)),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--ell", type=int, required=True)
    ap.add_argument("--trials", type=int, default=3)
    ap.add_argument("--seed", type=int, default=77)
    args = ap.parse_args()
    q = 1 << args.ell
    N = q ** args.n
    rng = np.random.default_rng(args.seed)
    print(f"n={args.n} ell={args.ell} k={args.n*args.ell} N={N}")
    for j in range(args.trials):
        A = rng.integers(0, q, size=(args.n, args.n * args.ell), dtype=np.int64)
        f = make_map(A, args.n, args.ell)
        print(j, graph_stats(f))


if __name__ == "__main__":
    main()
