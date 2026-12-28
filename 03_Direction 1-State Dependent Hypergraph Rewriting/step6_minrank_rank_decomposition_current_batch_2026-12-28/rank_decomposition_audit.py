"""Toy MinRank/rank-decomposition audit for the structured first-stage quadratic pencil.

This experiment asks a narrower question than MQ inversion:
does a recovered low-weight basis produce a pencil with substantially more
low-rank coefficient combinations than a random symmetric pencil whose
individual basis ranks are matched?

It does NOT claim that finding a low-rank combination inverts the MQ system.
All arithmetic is over F_2. The target-scale candidate is not attacked here.
"""

import numpy as np


def gf2_rank(A):
    A = A.copy().astype(np.uint8)
    m, n = A.shape
    r = 0
    for j in range(n):
        piv = np.flatnonzero(A[r:, j])
        if len(piv) == 0:
            continue
        p = r + piv[0]
        if p != r:
            A[[r, p]] = A[[p, r]]
        for i in range(m):
            if i != r and A[i, j]:
                A[i] ^= A[r]
        r += 1
        if r == m:
            break
    return r


def kernel_basis(H):
    H = H.copy().astype(np.uint8)
    m, n = H.shape
    A = H.copy()
    pivots = []
    row = 0
    for j in range(n):
        p = np.flatnonzero(A[row:, j])
        if len(p) == 0:
            continue
        p = row + p[0]
        if p != row:
            A[[row, p]] = A[[p, row]]
        for i in range(m):
            if i != row and A[i, j]:
                A[i] ^= A[row]
        pivots.append(j)
        row += 1
        if row == m:
            break

    free = [j for j in range(n) if j not in pivots]
    V = np.zeros((n, len(free)), dtype=np.uint8)
    for col, f in enumerate(free):
        V[f, col] = 1
        for i, p in enumerate(pivots):
            V[p, col] = A[i, f]
    return V


def structured_instance(n, basis_size, weight_cap, seed):
    rng = np.random.default_rng(seed)
    while True:
        H = rng.integers(0, 2, size=(n, 2 * n), dtype=np.uint8)
        if gf2_rank(H) == n:
            break

    V = kernel_basis(H)

    # Enumerate all row-space directions s and retain low-weight codewords.
    S = np.array(
        [[(s >> i) & 1 for i in range(n)] for s in range(1, 1 << n)],
        dtype=np.uint8,
    )
    C = (S @ H) % 2
    weights = C.sum(axis=1)
    candidates = np.where(weights <= weight_cap)[0]
    candidates = candidates[np.argsort(weights[candidates])]

    basis_s = []
    basis_c = []
    current_rank = 0
    for idx in candidates:
        c = C[idx]
        trial = np.array(basis_c + [c.tolist()], dtype=np.uint8)
        new_rank = gf2_rank(trial)
        if new_rank > current_rank:
            basis_s.append(S[idx])
            basis_c.append(c.tolist())
            current_rank = new_rank
            if current_rank == basis_size:
                break

    if current_rank != basis_size:
        return None

    pencils = [
        (V.T @ (c[:, None] * V) % 2).astype(np.uint8)
        for c in basis_c
    ]
    return pencils, [int(c.sum()) for c in basis_c]


def random_invertible(n, rng):
    while True:
        Q = rng.integers(0, 2, size=(n, n), dtype=np.uint8)
        if gf2_rank(Q) == n:
            return Q


def matched_random_symmetric(n, target_ranks, seed):
    rng = np.random.default_rng(seed)
    out = []
    for rank in target_ranks:
        # Congruence of diag(I_rank,0) gives a random-looking symmetric
        # matrix with exactly the requested individual rank.
        Q = random_invertible(n, rng)
        D = np.zeros((n, n), dtype=np.uint8)
        D[:rank, :rank] = np.eye(rank, dtype=np.uint8)
        out.append((Q.T @ D @ Q) % 2)
    return out


def pencil_spectrum(pencils):
    r = len(pencils)
    n = pencils[0].shape[0]
    counts = {}
    for mask in range(1, 1 << r):
        M = np.zeros((n, n), dtype=np.uint8)
        for j in range(r):
            if (mask >> j) & 1:
                M ^= pencils[j]
        rank = gf2_rank(M)
        counts[rank] = counts.get(rank, 0) + 1
    return counts


def joint_radical_dimension(pencils):
    # v is in every radical iff P_i v = 0 for every i.
    stacked = np.vstack(pencils)
    return pencils[0].shape[0] - gf2_rank(stacked)


def run():
    schedule = [(8, 4), (12, 5), (16, 6), (20, 7)]
    basis_size = 8
    samples = 10

    for n, cap in schedule:
        structured_low = []
        matched_low = []
        structured_rad = []
        matched_rad = []

        for seed in range(samples):
            instance = None
            for trial in range(100):
                instance = structured_instance(
                    n, basis_size, cap, seed * 1000 + trial
                )
                if instance is not None:
                    break
            if instance is None:
                raise RuntimeError(f"could not build instance n={n}, seed={seed}")

            pencils, weights = instance
            basis_ranks = [gf2_rank(P) for P in pencils]
            matched = matched_random_symmetric(
                n, basis_ranks, 20000 + seed
            )

            cs = pencil_spectrum(pencils)
            cr = pencil_spectrum(matched)
            total = (1 << basis_size) - 1
            threshold = n // 2

            structured_low.append(
                sum(v for k, v in cs.items() if k <= threshold) / total
            )
            matched_low.append(
                sum(v for k, v in cr.items() if k <= threshold) / total
            )
            structured_rad.append(joint_radical_dimension(pencils))
            matched_rad.append(joint_radical_dimension(matched))

            print(
                f"n={n} seed={seed} weights={weights} "
                f"basis_ranks={basis_ranks} "
                f"structured_low={structured_low[-1]:.6f} "
                f"matched_low={matched_low[-1]:.6f} "
                f"joint_rad={structured_rad[-1]}/{matched_rad[-1]}"
            )

        print(
            f"SUMMARY n={n}: mean fraction rank<=n/2 "
            f"structured={np.mean(structured_low):.6f} "
            f"matched={np.mean(matched_low):.6f} "
            f"ratio={np.mean(structured_low)/np.mean(matched_low):.3f}; "
            f"mean joint radical={np.mean(structured_rad):.3f}/"
            f"{np.mean(matched_rad):.3f}"
        )


if __name__ == "__main__":
    run()
