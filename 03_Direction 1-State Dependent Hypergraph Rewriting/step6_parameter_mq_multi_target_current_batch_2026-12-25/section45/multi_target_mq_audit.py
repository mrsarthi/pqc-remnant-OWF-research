#!/usr/bin/env python3
"""Audit shared quadratic parts in the q=4 preimage MQ family.

Standard-library only. Matrices A0,A1 are binary n x k, k=2n.
A = A0 + 2*A1 (mod 4). We verify that after solving A0*b=y0 and
writing b=b0+V*z, all targets share the same quadratic coefficients in z;
y0 changes only linear terms and y1 changes only constants.
"""
from __future__ import annotations
import csv, json, random
from pathlib import Path

OUT = Path(__file__).resolve().parent


def rref(A, k):
    rows = [int(x) for x in A]
    transform = [1 << i for i in range(len(rows))]
    pivots = []
    r = 0
    for c in range(k):
        pivot = next((i for i in range(r, len(rows)) if (rows[i] >> c) & 1), None)
        if pivot is None:
            continue
        rows[r], rows[pivot] = rows[pivot], rows[r]
        transform[r], transform[pivot] = transform[pivot], transform[r]
        for i in range(len(rows)):
            if i != r and ((rows[i] >> c) & 1):
                rows[i] ^= rows[r]
                transform[i] ^= transform[r]
        pivots.append(c)
        r += 1
        if r == len(rows):
            break
    return rows[:r], pivots, transform[:r]


def random_full_rank_matrix(rng, n, k):
    while True:
        A = [rng.getrandbits(k) for _ in range(n)]
        rr, piv, trans = rref(A, k)
        if len(piv) == n:
            return A, rr, piv, trans


def kernel_basis(rr, pivots, k):
    free = [c for c in range(k) if c not in set(pivots)]
    basis = []
    for f in free:
        v = 1 << f
        for i, p in enumerate(pivots):
            if (rr[i] >> f) & 1:
                v |= 1 << p
        basis.append(v)
    return basis


def particular_solution(rr, pivots, transform, y0):
    # Apply the row operations used to obtain RREF to the RHS.
    rhs = 0
    for i, row_ops in enumerate(transform):
        if (row_ops & y0).bit_count() & 1:
            rhs |= 1 << i
    b = 0
    for i, p in enumerate(pivots):
        if (rhs >> i) & 1:
            b |= 1 << p
    return b


def dot_parity(row, vec):
    return (row & vec).bit_count() & 1


def direct_output(A0, A1, b, n, k):
    out = []
    for i in range(n):
        s0 = sum(((A0[i] >> j) & 1) * ((b >> j) & 1) for j in range(k))
        s1 = sum(((A1[i] >> j) & 1) * ((b >> j) & 1) for j in range(k))
        out.append((s0 + 2*s1) & 3)
    return out


def vec_to_bits(values):
    y0 = sum((v & 1) << i for i, v in enumerate(values))
    y1 = sum(((v >> 1) & 1) << i for i, v in enumerate(values))
    return y0, y1


def poly_add(p, q):
    out = dict(p)
    for m, c in q.items():
        out[m] = out.get(m, 0) ^ c
        if out[m] == 0:
            del out[m]
    return out


def poly_mul(p, q):
    out = {}
    for m1, c1 in p.items():
        for m2, c2 in q.items():
            m = m1 | m2  # Boolean quotient: z_i^2 = z_i
            out[m] = out.get(m, 0) ^ (c1 & c2)
            if out[m] == 0:
                del out[m]
    return out


def target_polynomials(A0, A1, rr, pivots, transform, basis, y0, y1, n, k):
    r = len(basis)
    b0 = particular_solution(rr, pivots, transform, y0)
    bpoly = []
    for j in range(k):
        p = {}
        if (b0 >> j) & 1:
            p[0] = 1
        for a, v in enumerate(basis):
            if (v >> j) & 1:
                p[1 << a] = p.get(1 << a, 0) ^ 1
        bpoly.append(p)
    polys = []
    for i in range(n):
        p = {}
        # Carry bit of the integer sum of selected A0 row entries:
        # C(S,2) mod 2 = sum_{j<l} b_j*b_l for active columns.
        active = [j for j in range(k) if (A0[i] >> j) & 1]
        for ix, j in enumerate(active):
            for l in active[ix+1:]:
                p = poly_add(p, poly_mul(bpoly[j], bpoly[l]))
        # Add A1*b and target high bit y1.
        for j in range(k):
            if (A1[i] >> j) & 1:
                p = poly_add(p, bpoly[j])
        if (y1 >> i) & 1:
            p = poly_add(p, {0: 1})
        polys.append(p)
    return b0, polys


def evaluate_poly(p, z):
    out = 0
    for m, c in p.items():
        if c and (m & z) == m:
            out ^= 1
    return out


def residual_from_original(A0, A1, b, y, n, k):
    out = direct_output(A0, A1, b, n, k)
    return [out[i] ^ y[i] for i in range(n)]


def main():
    rng = random.Random(20261225)
    configs = [(3, 6, 32, 64), (4, 8, 24, 32), (5, 10, 12, 24)]
    rows = []
    total_targets = total_z_checks = total_full_system_checks = 0
    all_ok = True
    for n, k, trials, target_samples in configs:
        r = k - n
        qpart_equal_count = 0
        linear_changes_seen = 0
        constant_changes_seen = 0
        full_targets = 0
        total_check = 0
        for tr in range(trials):
            A0, rr, piv, transform = random_full_rank_matrix(rng, n, k)
            A1 = [rng.getrandbits(k) for _ in range(n)]
            basis = kernel_basis(rr, piv, k)
            # First target fixes the shared quadratic coefficient tensor.
            sample_targets = []
            if n <= 3:
                sample_targets = [(y0, y1) for y0 in range(1 << n) for y1 in range(1 << n)]
            else:
                sample_targets = [(rng.randrange(1 << n), rng.randrange(1 << n)) for _ in range(target_samples)]
            ref_quad = None
            linear_by_y0 = {}
            const_by_target = {}
            for y0, y1 in sample_targets:
                b0, polys = target_polynomials(A0, A1, rr, piv, transform, basis, y0, y1, n, k)
                quad = tuple(tuple(sorted((m, c) for m, c in p.items() if m.bit_count() == 2)) for p in polys)
                linear = tuple(tuple(sorted((m, c) for m, c in p.items() if m.bit_count() == 1)) for p in polys)
                const = tuple(p.get(0, 0) for p in polys)
                if ref_quad is None:
                    ref_quad = quad
                if quad != ref_quad:
                    all_ok = False
                else:
                    qpart_equal_count += 1
                if y0 in linear_by_y0 and linear_by_y0[y0] != linear:
                    all_ok = False
                linear_by_y0[y0] = linear
                if y0 in const_by_target and y1 in const_by_target[y0] and const_by_target[y0][y1] != const:
                    all_ok = False
                const_by_target.setdefault(y0, {})[y1] = const
                # Exhaustively verify the reduced system against the original mod-4 map.
                for z in range(1 << r):
                    b = b0
                    for a, v in enumerate(basis):
                        if (z >> a) & 1:
                            b ^= v
                    expected = [((y0 >> i) & 1) | (((y1 >> i) & 1) << 1) for i in range(n)]
                    original = direct_output(A0, A1, b, n, k)
                    reduced = [evaluate_poly(polys[i], z) for i in range(n)]
                    # reduced equation must be zero iff direct output equals target
                    ok = all(reduced[i] == 0 for i in range(n)) == (original == expected)
                    if not ok:
                        all_ok = False
                    total_z_checks += 1
                    total_check += 1
                full_targets += 1
            # Verify affine variation: y1 only modifies constants, not linear or quadratic parts.
            for y0, constmap in const_by_target.items():
                if len(constmap) > 1:
                    linear_sets = []
                    for y1 in constmap:
                        _, pp = target_polynomials(A0, A1, rr, piv, transform, basis, y0, y1, n, k)
                        linear_sets.append(tuple(tuple(sorted((m,c) for m,c in p.items() if m.bit_count()==1)) for p in pp))
                    if len(set(linear_sets)) != 1:
                        all_ok = False
            # Count whether at least two y0 values generated different linear coefficients.
            if len(set(linear_by_y0.values())) > 1:
                linear_changes_seen += 1
            if any(len(v) > 1 and len(set(v.values())) > 1 for v in const_by_target.values()):
                constant_changes_seen += 1
        rows.append({
            "n": n, "k": k, "kernel_variables_r": r, "matrix_trials": trials,
            "targets_checked": full_targets, "quadratic_parts_identical": qpart_equal_count,
            "different_y0_linear_patterns_seen": linear_changes_seen,
            "different_y1_constants_seen": constant_changes_seen,
            "z_fiber_checks": total_check,
            "all_checks_passed": all_ok,
            "rng_seed": 20261225,
        })
        total_targets += full_targets
        total_full_system_checks += full_targets
    with (OUT / "multi_target_mq_audit_summary.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    summary = {
        "seed": 20261225,
        "configs": rows,
        "total_targets_checked": total_targets,
        "total_reduced_fiber_checks": total_z_checks,
        "quadratic_part_is_target_independent": all_ok,
        "interpretation": "For fixed A0,A1 and a fixed kernel basis V, all target systems share the same degree-2 coefficients in z. y0 changes only linear/constant terms; y1 changes only constants. This is algebraic reuse, not a multi-target inversion speedup proof.",
    }
    (OUT / "multi_target_mq_audit_summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))
    if not all_ok:
        raise SystemExit("AUDIT FAILED")

if __name__ == "__main__":
    main()
