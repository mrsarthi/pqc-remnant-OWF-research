#!/usr/bin/env python3
"""Controlled toy study: lattice-based particle trajectories and LWE constraints.

This is a classical, small-parameter research prototype. It is NOT a cryptographic
implementation and does not establish LWE security. It tests whether branching,
intermediate additive noise, deterministic pruning, and collective coupling add
anything beyond a standard q-ary lattice / small-secret LWE instance.
"""
from __future__ import annotations
import itertools, json, math, time, platform, sys
from pathlib import Path
from collections import defaultdict

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sympy import Matrix
from sympy.matrices.normalforms import hermite_normal_form

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results'
PLOTS = ROOT / 'plots'
OUT.mkdir(exist_ok=True, parents=True)
PLOTS.mkdir(exist_ok=True, parents=True)

SECRET_SET = (-2, -1, 0, 1, 2)
ETA = 1
Q = 127


def centered_mod(x, q):
    x = np.asarray(x, dtype=np.int64)
    r = np.mod(x, q)
    return np.where(r > q // 2, r - q, r)


def generate_lwe(m: int, n: int, q: int, seed: int, eta: int = 1):
    rng = np.random.default_rng(seed)
    A = rng.integers(0, q, size=(m, n), dtype=np.int64)
    s = rng.choice(np.array(SECRET_SET, dtype=np.int64), size=n)
    e = rng.integers(-eta, eta + 1, size=m, dtype=np.int64)
    b = np.mod(A @ s + e, q)
    return A, s, e, b


def candidate_residual(A, b, s, q):
    return centered_mod(np.asarray(b, dtype=np.int64) - A @ np.asarray(s, dtype=np.int64), q)


def is_valid_lwe(A, b, s, q, eta):
    r = candidate_residual(A, b, s, q)
    return bool(np.max(np.abs(r)) <= eta)



def brute_force_any_preimage(A, b, q, eta, secret_set=SECRET_SET):
    """Attacker-style enumeration that stops at the first valid preimage."""
    n = A.shape[1]
    start = time.perf_counter()
    checks = 0
    for tup in itertools.product(secret_set, repeat=n):
        checks += 1
        cand = np.asarray(tup, dtype=np.int64)
        if is_valid_lwe(A, b, cand, q, eta):
            return {'found': list(tup), 'candidate_checks': checks,
                    'seconds': time.perf_counter() - start}
    return {'found': None, 'candidate_checks': checks,
            'seconds': time.perf_counter() - start}


def exhaustive_search(A, b, q, eta, secret_set=SECRET_SET, max_solutions=100000):
    n = A.shape[1]
    count = 0
    sols = []
    start = time.perf_counter()
    for tup in itertools.product(secret_set, repeat=n):
        count += 1
        s = np.asarray(tup, dtype=np.int64)
        if is_valid_lwe(A, b, s, q, eta):
            sols.append(tup)
            if len(sols) >= max_solutions:
                break
    elapsed = time.perf_counter() - start
    return {'solutions': [list(x) for x in sols], 'candidate_checks': count,
            'full_space': len(secret_set) ** n, 'seconds': elapsed}


def mitm_search(A, b, q, eta, secret_set=SECRET_SET, hash_rows=2):
    """Meet-in-the-middle over secret coordinates; hash first k equations.

    For each right-half assignment, enumerate the (2*eta+1)^k possible small
    residuals in the hashed coordinates and query the left-half contribution.
    Full equations validate candidate joins. This is a small-secret toy attack.
    """
    m, n = A.shape
    split = n // 2
    AL, AR = A[:, :split], A[:, split:]
    k = min(hash_rows, m)
    left_map = defaultdict(list)
    left_count = 0
    t0 = time.perf_counter()
    for tup in itertools.product(secret_set, repeat=split):
        sv = np.asarray(tup, dtype=np.int64)
        key = tuple(np.mod(AL[:k, :] @ sv, q).tolist())
        left_map[key].append(tup)
        left_count += 1
    right_count = 0
    lookups = 0
    verifications = 0
    found = []
    err_patterns = list(itertools.product(range(-eta, eta + 1), repeat=k))
    for tupR in itertools.product(secret_set, repeat=n - split):
        right_count += 1
        svR = np.asarray(tupR, dtype=np.int64)
        target = np.mod(b[:k] - AR[:k, :] @ svR, q)
        for ep in err_patterns:
            # A_L s_L = b - A_R s_R - e (mod q)
            key = tuple(np.mod(target - np.asarray(ep, dtype=np.int64), q).tolist())
            lookups += 1
            for tupL in left_map.get(key, []):
                verifications += 1
                cand = np.asarray(tuple(tupL) + tuple(tupR), dtype=np.int64)
                if is_valid_lwe(A, b, cand, q, eta):
                    found.append(tuple(cand.tolist()))
                    # A single any-valid preimage is sufficient for the attack.
                    elapsed = time.perf_counter() - t0
                    return {'found': list(found), 'left_assignments': left_count,
                            'right_assignments_examined': right_count,
                            'hash_lookups': lookups, 'full_verifications': verifications,
                            'estimated_work_units': left_count + right_count + lookups + verifications,
                            'seconds': elapsed, 'hash_rows': k}
    elapsed = time.perf_counter() - t0
    return {'found': list(found), 'left_assignments': left_count,
            'right_assignments_examined': right_count, 'hash_lookups': lookups,
            'full_verifications': verifications,
            'estimated_work_units': left_count + right_count + lookups + verifications,
            'seconds': elapsed, 'hash_rows': k}


def make_qary_lattice_basis(A, q):
    """Basis for Lambda = A Z^n + q Z^m, whose points lie near b in LWE.

    A is m x n. HNF of [A | q I_m] yields a column basis H; transpose to
    obtain a row basis suitable for SymPy's LLL routine.
    """
    m, n = A.shape
    G = Matrix.hstack(Matrix(A.tolist()), q * Matrix.eye(m))
    H = hermite_normal_form(G)
    B = H.T
    # Row-basis LLL reduction. Sympy's exact integer arithmetic is used.
    Bred = B.lll()
    return B, Bred


def babai_nearest_plane(row_basis: Matrix, target: np.ndarray):
    """Floating-point Babai nearest-plane using Gram-Schmidt on row basis."""
    B = np.asarray(row_basis.tolist(), dtype=np.float64)
    m = B.shape[0]
    stars = []
    for i in range(m):
        v = B[i].copy()
        for j in range(i):
            denom = float(np.dot(stars[j], stars[j]))
            if denom > 0:
                v -= (np.dot(B[i], stars[j]) / denom) * stars[j]
        stars.append(v)
    y = np.asarray(target, dtype=np.float64).copy()
    coeff = np.zeros(m, dtype=np.int64)
    for i in range(m - 1, -1, -1):
        denom = float(np.dot(stars[i], stars[i]))
        if denom < 1e-20:
            continue
        c = int(np.rint(np.dot(y, stars[i]) / denom))
        coeff[i] = c
        y -= c * B[i]
    lattice_point = coeff @ B
    return np.rint(lattice_point).astype(np.int64)


def test_babai(A, b, q, eta):
    try:
        _, Bred = make_qary_lattice_basis(A, q)
        point = babai_nearest_plane(Bred, b)
        residual = np.asarray(b, dtype=np.int64) - point
        ok = bool(np.max(np.abs(residual)) <= eta)
        return {'babai_bdd_success': ok, 'residual_inf_norm': int(np.max(np.abs(residual))),
                'lll_basis_rows': int(Bred.rows), 'lll_basis_cols': int(Bred.cols),
                'error': None}
    except Exception as ex:
        return {'babai_bdd_success': False, 'residual_inf_norm': None,
                'error': repr(ex)}


def branch_path_equivalence(A, s, branch_count, seed):
    """Distinct public orders of the same lattice-generator additions.

    Every branch starts at zero and adds the n secret-weighted column vectors in
    a different order. The endpoint is exactly A@s for every branch because the
    lattice group is additive/commutative. A shared-secret coupling therefore
    collapses to one vector equation.
    """
    rng = np.random.default_rng(seed)
    n = A.shape[1]
    endpoints = []
    path_records = []
    for r in range(branch_count):
        perm = rng.permutation(n)
        x = np.zeros(A.shape[0], dtype=np.int64)
        states = [x.copy()]
        for j in perm:
            x = x + A[:, j] * int(s[j])
            states.append(x.copy())
        endpoints.append(x.copy())
        path_records.append({'permutation': perm.tolist(), 'states': [z.tolist() for z in states]})
    target = A @ s
    assert all(np.array_equal(ep, target) for ep in endpoints)
    return {'branch_count': branch_count, 'histories': math.factorial(n) ** branch_count,
            'endpoint_count': len({tuple(x.tolist()) for x in endpoints}),
            'all_endpoints_equal': True, 'compressed_endpoint': target.tolist(),
            'per_branch_path_steps': n}


def intermediate_noise_equivalence(m, stages, seed, eta=1):
    """Split a final small error vector across stages; exact total is preserved.

    Each coordinate's noise value is injected at one randomly chosen stage.
    Summing the stage contributions yields precisely the same final error vector.
    Also tests iid stage noise and shows its aggregate is just a convolutional
    final-noise distribution, not a new algebraic hardness relation.
    """
    rng = np.random.default_rng(seed)
    e_final = rng.integers(-eta, eta + 1, size=m, dtype=np.int64)
    stage_errors = np.zeros((stages, m), dtype=np.int64)
    for i, val in enumerate(e_final):
        t = int(rng.integers(0, stages))
        stage_errors[t, i] = val
    accumulated = stage_errors.sum(axis=0)
    assert np.array_equal(accumulated, e_final)
    # A second form: independent stage noises; their sum is by definition a
    # single aggregate error whose distribution is the convolution of stages.
    iid = rng.integers(-eta, eta + 1, size=(stages, m), dtype=np.int64)
    iid_sum = iid.sum(axis=0)
    return {'stages': stages, 'split_noise_exactly_preserved': True,
            'final_noise': e_final.tolist(), 'stage_noise_sum': accumulated.tolist(),
            'iid_stage_noise_sum': iid_sum.tolist(),
            'iid_stage_sum_range': [int(iid_sum.min()), int(iid_sum.max())]}


def deterministic_branch_flags(A_list, s, q, seed, threshold_mod=4):
    """Public deterministic branch-survival flags based on intermediate state.

    The mask is a toy deterministic hash-like predicate of the trajectory.
    It is intentionally NOT claimed to be cryptographic. An attacker checks it
    by evaluating the same public predicate on each candidate secret.
    """
    rng = np.random.default_rng(seed)
    flags = []
    for A in A_list:
        perm = rng.permutation(A.shape[1])
        x = np.zeros(A.shape[0], dtype=np.int64)
        # Choose a public stage in the trajectory; score is public if s is guessed.
        for j in perm[:max(1, A.shape[1] // 2)]:
            x = np.mod(x + A[:, j] * int(s[j]), q)
        score = int(np.sum((np.arange(1, len(x) + 1) * x)) % (threshold_mod * 7 + 1))
        flags.append(int(score % threshold_mod != 0))
    return flags


def count_solutions_with_branch_flags(A, b, q, eta, A_list, flags, seed,
                                      secret_set=SECRET_SET, threshold_mod=4):
    # To make the pruning rule reproducible for any candidate, use fixed public
    # permutations derived solely from seed and branch index.
    rng = np.random.default_rng(seed)
    perms = [rng.permutation(Ai.shape[1]) for Ai in A_list]
    n = A.shape[1]
    n_lwe = n_combined = 0
    matching = []
    for tup in itertools.product(secret_set, repeat=n):
        s = np.asarray(tup, dtype=np.int64)
        if is_valid_lwe(A, b, s, q, eta):
            n_lwe += 1
            pred = []
            for Ai, perm in zip(A_list, perms):
                x = np.zeros(Ai.shape[0], dtype=np.int64)
                for j in perm[:max(1, n // 2)]:
                    x = np.mod(x + Ai[:, j] * int(s[j]), q)
                score = int(np.sum((np.arange(1, len(x) + 1) * x)) % (threshold_mod * 7 + 1))
                pred.append(int(score % threshold_mod != 0))
            if pred == list(flags):
                n_combined += 1
                matching.append(tup)
    return {'lwe_valid_secret_count': n_lwe, 'lwe_plus_pruning_valid_count': n_combined,
            'pruning_flags': list(flags), 'combined_solutions': [list(x) for x in matching]}


def independent_branch_path_experiment(n, q, secret, branch_count, rows_per_branch, seed):
    """Different lattice generators per branch, common hidden coefficient vector.

    Each branch has a distinct lattice endpoint A_r*s, but its n! possible
    coordinate-addition orders all collapse to that same endpoint. The whole
    output is just the stacked linear/LWE relation.
    """
    rng = np.random.default_rng(seed)
    records = []
    endpoints = []
    mats = []
    for r in range(branch_count):
        Ar = rng.integers(0, q, size=(rows_per_branch, n), dtype=np.int64)
        perm = rng.permutation(n)
        x = np.zeros(rows_per_branch, dtype=np.int64)
        for j in perm:
            x = x + Ar[:, j] * int(secret[j])
        endpoint = Ar @ secret
        assert np.array_equal(x, endpoint)
        mats.append(Ar)
        endpoints.append(endpoint)
        records.append({'branch': r, 'permutation': perm.tolist(),
                        'endpoint': endpoint.tolist(),
                        'path_orderings_for_this_branch': math.factorial(n)})
    stacked_A = np.vstack(mats)
    stacked_endpoint = stacked_A @ secret
    assert np.array_equal(np.concatenate(endpoints), stacked_endpoint)
    return {'branch_count': branch_count, 'dimension_per_branch': rows_per_branch,
            'histories_across_all_branches': math.factorial(n) ** branch_count,
            'branch_endpoint_count': len({tuple(v.tolist()) for v in endpoints}),
            'stacked_endpoint_dimension': int(len(stacked_endpoint)),
            'equivalent_single_stacked_lattice_relation': True,
            'branch_records': records}


def run_main_sweep():
    rows = []
    all_cases = []
    for n in range(2, 9):
        m = 2 * n
        seed = 41000 + n
        A, s, e, b = generate_lwe(m, n, Q, seed, ETA)
        ex = exhaustive_search(A, b, Q, ETA)
        bf = brute_force_any_preimage(A, b, Q, ETA)
        mtm = mitm_search(A, b, Q, ETA, hash_rows=min(2, m))
        babai = test_babai(A, b, Q, ETA)
        branch = independent_branch_path_experiment(n, Q, s, 4, rows_per_branch=max(2, n // 2), seed=seed + 1)
        noise = intermediate_noise_equivalence(m, stages=max(2, n), seed=seed + 2)
        row = {'n': n, 'm': m, 'q': Q, 'secret_domain_size': len(SECRET_SET),
               'secret_space': len(SECRET_SET) ** n,
               'true_secret_recovered_by_exhaustive': list(s.tolist()) in ex['solutions'],
               'exhaustive_preimage_count': len(ex['solutions']),
               'exhaustive_candidate_checks_to_count_all': ex['candidate_checks'],
               'bruteforce_any_preimage_checks': bf['candidate_checks'],
               'bruteforce_any_preimage_seconds': bf['seconds'],
               'exhaustive_seconds': ex['seconds'],
               'mitm_found_any_preimage': len(mtm['found']) > 0,
               'mitm_work_units': mtm['estimated_work_units'],
               'mitm_seconds': mtm['seconds'],
               'mitm_hash_rows': mtm['hash_rows'],
               **babai,
               'branch_histories_for_4_branches': branch['histories_across_all_branches'],
               'distinct_branch_endpoints': branch['branch_endpoint_count'],
               'branch_paths_collapse_to_one_endpoint_per_branch': True,
               'branch_outputs_collapse_to_stacked_lattice_relation': branch['equivalent_single_stacked_lattice_relation'],
               'intermediate_noise_sum_equals_final_error': noise['split_noise_exactly_preserved']}
        rows.append(row)
        all_cases.append({'row': row, 'A': A.tolist(), 's': s.tolist(), 'e': e.tolist(), 'b': b.tolist(),
                          'mitm': mtm, 'branch': branch, 'noise': noise,
                          'preimages': ex['solutions'][:50]})
    return rows, all_cases


def run_branch_budget_experiment(seed=51234, n=6, q=Q, eta=ETA, total_m=18):
    """Same LWE samples represented as 1/2/3/6 shared-secret branches."""
    rng = np.random.default_rng(seed)
    A = rng.integers(0, q, size=(total_m, n), dtype=np.int64)
    s = rng.choice(np.array(SECRET_SET, dtype=np.int64), size=n)
    e = rng.integers(-eta, eta + 1, size=total_m, dtype=np.int64)
    b = np.mod(A @ s + e, q)
    base = exhaustive_search(A, b, q, eta)
    records = []
    for R in [1, 2, 3, 6]:
        blocks = np.array_split(np.arange(total_m), R)
        A_list = [A[ix, :] for ix in blocks]
        b_list = [b[ix] for ix in blocks]
        # The branch outputs stack back into precisely the original LWE instance.
        A_stacked = np.vstack(A_list)
        b_stacked = np.concatenate(b_list)
        assert np.array_equal(A_stacked, A) and np.array_equal(b_stacked, b)
        ex = exhaustive_search(A_stacked, b_stacked, q, eta)
        bf = brute_force_any_preimage(A_stacked, b_stacked, q, eta)
        mtm = mitm_search(A_stacked, b_stacked, q, eta, hash_rows=2)
        records.append({'branch_count': R, 'rows_per_branch': [int(len(ix)) for ix in blocks],
                        'stacked_instance_identical_to_baseline': True,
                        'valid_preimage_count': len(ex['solutions']),
                        'same_preimage_set_as_baseline': set(map(tuple, ex['solutions'])) == set(map(tuple, base['solutions'])),
                        'secret_search_space': len(SECRET_SET) ** n,
                        'bruteforce_checks_to_first_preimage': bf['candidate_checks'],
                        'mitm_work_units': mtm['estimated_work_units'],
                        'mitm_found_any': bool(mtm['found'])})
    return {'n': n, 'total_samples': total_m, 'secret_space': len(SECRET_SET) ** n,
            'base_valid_preimage_count': len(base['solutions']), 'records': records}


def run_extra_branch_samples(seed=63321, n=6, q=Q, eta=ETA):
    """Extra branches add extra LWE samples: same secret, more equations."""
    rng = np.random.default_rng(seed)
    s = rng.choice(np.array(SECRET_SET, dtype=np.int64), size=n)
    records = []
    for R in [1, 2, 4, 8]:
        rows_per = 3
        mats, outs = [], []
        for r in range(R):
            Ar = rng.integers(0, q, size=(rows_per, n), dtype=np.int64)
            er = rng.integers(-eta, eta + 1, size=rows_per, dtype=np.int64)
            br = np.mod(Ar @ s + er, q)
            mats.append(Ar); outs.append(br)
        A = np.vstack(mats); b = np.concatenate(outs)
        ex = exhaustive_search(A, b, q, eta)
        bf = brute_force_any_preimage(A, b, q, eta)
        mtm = mitm_search(A, b, q, eta, hash_rows=2)
        records.append({'branch_count': R, 'total_lwe_samples': int(A.shape[0]),
                        'valid_preimage_count': len(ex['solutions']),
                        'candidate_space': len(SECRET_SET) ** n,
                        'bruteforce_checks_to_first_preimage': bf['candidate_checks'],
                        'mitm_work_units': mtm['estimated_work_units'],
                        'mitm_found_any': bool(mtm['found'])})
    return {'n': n, 'records': records}


def run_pruning_leakage(seed=74414, n=6, m=2, q=31, eta=1, branches=8):
    """Tests whether public deterministic branch-survival bits add information.

    Uses an intentionally underdetermined toy LWE instance so there are many
    small-secret preimages before the branch flags are revealed.
    """
    rng = np.random.default_rng(seed)
    s = rng.choice(np.array(SECRET_SET, dtype=np.int64), size=n)
    A = rng.integers(0, q, size=(m, n), dtype=np.int64)
    e = rng.integers(-eta, eta + 1, size=m, dtype=np.int64)
    b = np.mod(A @ s + e, q)
    A_list = [rng.integers(0, q, size=(3, n), dtype=np.int64) for _ in range(branches)]
    # Generate flags with the public per-branch permutations seeded by `seed`.
    perm_rng = np.random.default_rng(seed)
    perms = [perm_rng.permutation(n) for _ in A_list]
    flags = []
    for Ai, perm in zip(A_list, perms):
        x = np.zeros(Ai.shape[0], dtype=np.int64)
        for j in perm[:max(1, n // 2)]:
            x = np.mod(x + Ai[:, j] * int(s[j]), q)
        score = int(np.sum((np.arange(1, len(x) + 1) * x)) % 29)
        flags.append(int(score % 4 != 0))

    valid_lwe = []
    valid_combined = []
    checks = 0
    flag_evals = 0
    first_lwe = None
    first_combined = None
    for idx, tup in enumerate(itertools.product(SECRET_SET, repeat=n), start=1):
        checks += 1
        cand = np.asarray(tup, dtype=np.int64)
        if not is_valid_lwe(A, b, cand, q, eta):
            continue
        valid_lwe.append(tup)
        pred = []
        for Ai, perm in zip(A_list, perms):
            flag_evals += 1
            x = np.zeros(Ai.shape[0], dtype=np.int64)
            for j in perm[:max(1, n // 2)]:
                x = np.mod(x + Ai[:, j] * int(cand[j]), q)
            score = int(np.sum((np.arange(1, len(x) + 1) * x)) % 29)
            pred.append(int(score % 4 != 0))
        if pred == flags:
            valid_combined.append(tup)
        if first_lwe is None and tup in valid_lwe:
            first_lwe = idx
        if first_combined is None and (tup in valid_combined):
            first_combined = idx
    return {'toy_parameters': {'n': n, 'm': m, 'q': q, 'eta': eta,
                               'secret_domain': list(SECRET_SET)},
            'full_candidate_space': len(SECRET_SET) ** n,
            'enumerated_candidates': checks,
            'first_lwe_preimage_candidate_index': first_lwe,
            'first_lwe_plus_flags_preimage_candidate_index': first_combined,
            'lwe_valid_secret_count': len(valid_lwe),
            'lwe_plus_pruning_valid_count': len(valid_combined),
            'pruning_flags': flags,
            'true_secret': s.tolist(),
            'true_secret_satisfies_all_flags': tuple(s.tolist()) in valid_combined,
            'flag_evaluations_for_lwe_valid_candidates': flag_evals,
            'baseline_valid_preimages': [list(x) for x in valid_lwe[:200]],
            'combined_valid_preimages': [list(x) for x in valid_combined[:50]],
            'interpretation': 'Flags add deterministic constraints/information; they do not enlarge the secret search space.'}



def solve_mod_prime(A, b, p):
    """Gaussian elimination over F_p; returns unique solution or None."""
    M = np.concatenate([np.mod(A, p).astype(np.int64),
                        np.mod(np.asarray(b).reshape(-1, 1), p).astype(np.int64)], axis=1)
    rows, cols = A.shape
    r = 0
    pivots = []
    for c in range(cols):
        pivot = next((rr for rr in range(r, rows) if M[rr, c] % p != 0), None)
        if pivot is None:
            continue
        M[[r, pivot]] = M[[pivot, r]]
        inv = pow(int(M[r, c]), -1, p)
        M[r, :] = (M[r, :] * inv) % p
        for rr in range(rows):
            if rr != r and M[rr, c] % p:
                factor = int(M[rr, c])
                M[rr, :] = (M[rr, :] - factor * M[r, :]) % p
        pivots.append(c)
        r += 1
        if r == rows:
            break
    for rr in range(rows):
        if np.all(M[rr, :cols] % p == 0) and M[rr, cols] % p != 0:
            return None
    if len(pivots) != cols:
        return None
    x = np.zeros(cols, dtype=np.int64)
    for rr, c in enumerate(pivots):
        x[c] = M[rr, cols] % p
    return x



def mitm_enumerate_all_preimages(A, b, q, eta, secret_set=SECRET_SET, hash_rows=2):
    """Enumerate all bounded-secret LWE preimages using the same MITM join."""
    m, n = A.shape
    split = n // 2
    AL, AR = A[:, :split], A[:, split:]
    k = min(hash_rows, m)
    left_map = defaultdict(list)
    left_count = 0
    for tup in itertools.product(secret_set, repeat=split):
        sv = np.asarray(tup, dtype=np.int64)
        key = tuple(np.mod(AL[:k, :] @ sv, q).tolist())
        left_map[key].append(tup)
        left_count += 1
    right_count = lookups = verifications = 0
    found = set()
    err_patterns = list(itertools.product(range(-eta, eta + 1), repeat=k))
    for tupR in itertools.product(secret_set, repeat=n - split):
        right_count += 1
        svR = np.asarray(tupR, dtype=np.int64)
        target = np.mod(b[:k] - AR[:k, :] @ svR, q)
        for ep in err_patterns:
            key = tuple(np.mod(target - np.asarray(ep, dtype=np.int64), q).tolist())
            lookups += 1
            for tupL in left_map.get(key, []):
                verifications += 1
                cand = np.asarray(tuple(tupL) + tuple(tupR), dtype=np.int64)
                if is_valid_lwe(A, b, cand, q, eta):
                    found.add(tuple(cand.tolist()))
    return {'solutions': sorted(found), 'left_assignments': left_count,
            'right_assignments': right_count, 'hash_lookups': lookups,
            'full_verifications': verifications,
            'work_units': left_count + right_count + lookups + verifications}


def run_pruning_mitm_attack(seed=74414, n=6, m=2, q=31, eta=1,
                            branch_counts=(2, 4, 8, 12), hash_rows=2):
    """Attack: MITM-enumerate LWE candidates, then cheaply check public flags."""
    records = []
    for branches in branch_counts:
        rng = np.random.default_rng(seed)
        s = rng.choice(np.array(SECRET_SET, dtype=np.int64), size=n)
        A = rng.integers(0, q, size=(m, n), dtype=np.int64)
        e = rng.integers(-eta, eta + 1, size=m, dtype=np.int64)
        b = np.mod(A @ s + e, q)
        A_list = [rng.integers(0, q, size=(3, n), dtype=np.int64) for _ in range(branches)]
        perm_rng = np.random.default_rng(seed)
        perms = [perm_rng.permutation(n) for _ in A_list]
        flags = []
        for Ai, perm in zip(A_list, perms):
            x = np.zeros(Ai.shape[0], dtype=np.int64)
            for j in perm[:max(1, n // 2)]:
                x = np.mod(x + Ai[:, j] * int(s[j]), q)
            score = int(np.sum((np.arange(1, len(x) + 1) * x)) % 29)
            flags.append(int(score % 4 != 0))
        mtmall = mitm_enumerate_all_preimages(A, b, q, eta, hash_rows=hash_rows)
        passed = []
        flag_checks = 0
        for tup in mtmall['solutions']:
            cand = np.asarray(tup, dtype=np.int64)
            pred = []
            for Ai, perm in zip(A_list, perms):
                flag_checks += 1
                x = np.zeros(Ai.shape[0], dtype=np.int64)
                for j in perm[:max(1, n // 2)]:
                    x = np.mod(x + Ai[:, j] * int(cand[j]), q)
                score = int(np.sum((np.arange(1, len(x) + 1) * x)) % 29)
                pred.append(int(score % 4 != 0))
            if pred == flags:
                passed.append(tup)
        brute = run_pruning_leakage(seed=seed, n=n, m=m, q=q, eta=eta, branches=branches)
        records.append({'branch_flags': branches,
                        'lwe_preimages_found_by_mitm': len(mtmall['solutions']),
                        'preimages_remaining_after_flags': len(passed),
                        'all_mitm_candidates_accounted_for': len(mtmall['solutions']) == brute['lwe_valid_secret_count'],
                        'true_secret_is_among_final_candidates': tuple(s.tolist()) in passed,
                        'mitm_work_units_to_enumerate_lwe_preimages': mtmall['work_units'],
                        'additional_branch_flag_evaluations': flag_checks,
                        'combined_work_units': mtmall['work_units'] + flag_checks,
                        'naive_bruteforce_checks_to_first_combined_preimage': brute['first_lwe_plus_flags_preimage_candidate_index']})
    return {'toy_parameters': {'n': n, 'm': m, 'q': q, 'eta': eta,
                               'secret_domain': list(SECRET_SET)},
            'records': records}



def mitm_search_with_public_flags(A, b, q, eta, A_list, flags, seed,
                                 secret_set=SECRET_SET, hash_rows=2):
    """Early-stop MITM attack for the joint LWE + deterministic flag relation."""
    m, n = A.shape
    split = n // 2
    AL, AR = A[:, :split], A[:, split:]
    k = min(hash_rows, m)
    left_map = defaultdict(list)
    left_count = 0
    for tup in itertools.product(secret_set, repeat=split):
        sv = np.asarray(tup, dtype=np.int64)
        key = tuple(np.mod(AL[:k, :] @ sv, q).tolist())
        left_map[key].append(tup)
        left_count += 1
    prng = np.random.default_rng(seed)
    perms = [prng.permutation(n) for _ in A_list]
    right_count = lookups = verifications = flag_evals = 0
    err_patterns = list(itertools.product(range(-eta, eta + 1), repeat=k))
    t0 = time.perf_counter()
    for tupR in itertools.product(secret_set, repeat=n - split):
        right_count += 1
        svR = np.asarray(tupR, dtype=np.int64)
        target = np.mod(b[:k] - AR[:k, :] @ svR, q)
        for ep in err_patterns:
            key = tuple(np.mod(target - np.asarray(ep, dtype=np.int64), q).tolist())
            lookups += 1
            for tupL in left_map.get(key, []):
                verifications += 1
                cand = np.asarray(tuple(tupL) + tuple(tupR), dtype=np.int64)
                if not is_valid_lwe(A, b, cand, q, eta):
                    continue
                pred = []
                for Ai, perm in zip(A_list, perms):
                    flag_evals += 1
                    x = np.zeros(Ai.shape[0], dtype=np.int64)
                    for j in perm[:max(1, n // 2)]:
                        x = np.mod(x + Ai[:, j] * int(cand[j]), q)
                    score = int(np.sum((np.arange(1, len(x) + 1) * x)) % 29)
                    pred.append(int(score % 4 != 0))
                if pred == list(flags):
                    elapsed = time.perf_counter() - t0
                    return {'found': cand.tolist(), 'left_assignments': left_count,
                            'right_assignments_examined': right_count,
                            'hash_lookups': lookups, 'full_verifications': verifications,
                            'flag_evaluations': flag_evals,
                            'work_units': left_count + right_count + lookups + verifications + flag_evals,
                            'seconds': elapsed, 'hash_rows': k}
    return {'found': None, 'left_assignments': left_count,
            'right_assignments_examined': right_count, 'hash_lookups': lookups,
            'full_verifications': verifications, 'flag_evaluations': flag_evals,
            'work_units': left_count + right_count + lookups + verifications + flag_evals,
            'seconds': time.perf_counter() - t0, 'hash_rows': k}


def run_pruning_mitm_earlystop(seed=74414, n=6, m=2, q=31, eta=1,
                               branch_counts=(2, 4, 8, 12), hash_rows=2):
    records = []
    for branches in branch_counts:
        rng = np.random.default_rng(seed)
        s = rng.choice(np.array(SECRET_SET, dtype=np.int64), size=n)
        A = rng.integers(0, q, size=(m, n), dtype=np.int64)
        e = rng.integers(-eta, eta + 1, size=m, dtype=np.int64)
        b = np.mod(A @ s + e, q)
        A_list = [rng.integers(0, q, size=(3, n), dtype=np.int64) for _ in range(branches)]
        perm_rng = np.random.default_rng(seed)
        perms = [perm_rng.permutation(n) for _ in A_list]
        flags = []
        for Ai, perm in zip(A_list, perms):
            x = np.zeros(Ai.shape[0], dtype=np.int64)
            for j in perm[:max(1, n // 2)]:
                x = np.mod(x + Ai[:, j] * int(s[j]), q)
            score = int(np.sum((np.arange(1, len(x) + 1) * x)) % 29)
            flags.append(int(score % 4 != 0))
        mtm = mitm_search_with_public_flags(A, b, q, eta, A_list, flags, seed,
                                            hash_rows=hash_rows)
        brute = run_pruning_leakage(seed=seed, n=n, m=m, q=q, eta=eta, branches=branches)
        records.append({'branch_flags': branches, 'mitm_found_any_combined_preimage': mtm['found'] is not None,
                        'mitm_work_units_to_first_combined_preimage': mtm['work_units'],
                        'mitm_seconds': mtm['seconds'],
                        'base_lwe_preimages': brute['lwe_valid_secret_count'],
                        'combined_valid_preimages': brute['lwe_plus_pruning_valid_count'],
                        'naive_bruteforce_checks_to_first_combined_preimage': brute['first_lwe_plus_flags_preimage_candidate_index']})
    return {'toy_parameters': {'n': n, 'm': m, 'q': q, 'eta': eta,
                               'secret_domain': list(SECRET_SET)}, 'records': records}



def run_pruning_mitm_replications(trials=8, seed0=76000,
                                  branch_counts=(2, 4, 8, 12)):
    rows = []
    for branches in branch_counts:
        works, times, successes, naive = [], [], 0, []
        remaining = []
        for j in range(trials):
            seed = seed0 + j
            rng = np.random.default_rng(seed)
            n, m, q, eta = 6, 2, 31, 1
            s = rng.choice(np.array(SECRET_SET, dtype=np.int64), size=n)
            A = rng.integers(0, q, size=(m, n), dtype=np.int64)
            e = rng.integers(-eta, eta + 1, size=m, dtype=np.int64)
            b = np.mod(A @ s + e, q)
            A_list = [rng.integers(0, q, size=(3, n), dtype=np.int64) for _ in range(branches)]
            perm_rng = np.random.default_rng(seed)
            perms = [perm_rng.permutation(n) for _ in A_list]
            flags = []
            for Ai, perm in zip(A_list, perms):
                x = np.zeros(Ai.shape[0], dtype=np.int64)
                for idx in perm[:max(1, n // 2)]:
                    x = np.mod(x + Ai[:, idx] * int(s[idx]), q)
                score = int(np.sum((np.arange(1, len(x) + 1) * x)) % 29)
                flags.append(int(score % 4 != 0))
            mtm = mitm_search_with_public_flags(A, b, q, eta, A_list, flags, seed, hash_rows=2)
            pr = run_pruning_leakage(seed=seed, n=n, m=m, q=q, eta=eta, branches=branches)
            works.append(mtm['work_units']); times.append(mtm['seconds'])
            successes += int(mtm['found'] is not None)
            naive.append(pr['first_lwe_plus_flags_preimage_candidate_index'])
            remaining.append(pr['lwe_plus_pruning_valid_count'])
        rows.append({'branch_flags': branches, 'trials': trials,
                     'early_stop_mitm_successes': successes,
                     'mean_mitm_work_units': float(np.mean(works)),
                     'median_mitm_work_units': float(np.median(works)),
                     'mean_mitm_seconds': float(np.mean(times)),
                     'mean_naive_bruteforce_checks_to_first': float(np.mean(naive)),
                     'mean_remaining_preimages': float(np.mean(remaining))})
    return rows


def run_noiseless_linear_control(seed=81123):
    records = []
    for n in range(2, 9):
        m = 2 * n
        A, s, _, _ = generate_lwe(m, n, Q, seed + n, eta=0)
        b = np.mod(A @ s, Q)
        recovered = solve_mod_prime(A, b, Q)
        records.append({'n': n, 'm': m, 'unique_solution_recovered': recovered is not None and
                        np.array_equal(np.mod(recovered, Q), np.mod(s, Q)),
                        'method': 'Gaussian elimination over F_q',
                        'estimated_arithmetic_complexity': 'O(m*n^2) field operations'})
    return records


def run_replication_audit(trials_per_n=12, seed0=90000):
    records = []
    for n in [3, 4, 5, 6]:
        m = 2 * n
        lll_ok = mitm_ok = unique = 0
        lll_times = []
        mitm_times = []
        preimage_counts = []
        for j in range(trials_per_n):
            A, s, e, b = generate_lwe(m, n, Q, seed0 + 100*n + j, ETA)
            bb = test_babai(A, b, Q, ETA)
            lll_ok += int(bb['babai_bdd_success'])
            if bb.get('error') is None:
                lll_times.append(0)  # LLL timing is separately omitted from test_babai.
            mm = mitm_search(A, b, Q, ETA, hash_rows=2)
            mitm_ok += int(bool(mm['found']))
            mitm_times.append(mm['seconds'])
            # For small n, exhaustively count valid secrets in every replicate.
            ex = exhaustive_search(A, b, Q, ETA)
            preimage_counts.append(len(ex['solutions']))
            unique += int(len(ex['solutions']) == 1)
        records.append({'n': n, 'm': m, 'trials': trials_per_n,
                        'babai_bdd_successes': lll_ok,
                        'mitm_any_preimage_successes': mitm_ok,
                        'unique_small_secret_preimage_trials': unique,
                        'mean_valid_preimages': float(np.mean(preimage_counts)),
                        'mean_mitm_seconds': float(np.mean(mitm_times))})
    return records


def run_mitm_hash_sweep(seed=92345, n=8):
    m = 2 * n
    A, s, e, b = generate_lwe(m, n, Q, seed, ETA)
    records = []
    for k in [1, 2, 3, 4]:
        mm = mitm_search(A, b, Q, ETA, hash_rows=k)
        records.append({'hash_rows': k, 'found_any_preimage': bool(mm['found']),
                        'work_units': mm['estimated_work_units'],
                        'seconds': mm['seconds'],
                        'hash_lookups': mm['hash_lookups'],
                        'full_verifications': mm['full_verifications']})
    return {'n': n, 'm': m, 'full_secret_space': len(SECRET_SET) ** n,
            'records': records}


def run_pruning_replication_sweep(trials=8, seed0=95000):
    records = []
    for branches in [2, 4, 8, 12]:
        base_counts, pruned_counts, keep_true = [], [], []
        first_base, first_pruned = [], []
        for j in range(trials):
            res = run_pruning_leakage(seed=seed0 + j, n=6, m=2, q=31,
                                      eta=1, branches=branches)
            base_counts.append(res['lwe_valid_secret_count'])
            pruned_counts.append(res['lwe_plus_pruning_valid_count'])
            keep_true.append(res['true_secret_satisfies_all_flags'])
            first_base.append(res['first_lwe_preimage_candidate_index'])
            first_pruned.append(res['first_lwe_plus_flags_preimage_candidate_index'])
        records.append({'branch_flags': branches, 'trials': trials,
                        'mean_base_preimages': float(np.mean(base_counts)),
                        'mean_after_flags': float(np.mean(pruned_counts)),
                        'median_base_preimages': float(np.median(base_counts)),
                        'median_after_flags': float(np.median(pruned_counts)),
                        'mean_checks_to_first_base_preimage': float(np.mean(first_base)),
                        'mean_checks_to_first_pruned_preimage': float(np.mean(first_pruned)),
                        'true_secret_survived_all_trials': all(keep_true)})
    return records


def plot_scaling(rows):
    ns = [r['n'] for r in rows]
    brute = [r['secret_space'] for r in rows]
    mitm = [r['mitm_work_units'] for r in rows]
    plt.figure(figsize=(8, 5))
    plt.plot(ns, brute, marker='o', label='Full secret search space (5^n)')
    plt.plot(ns, mitm, marker='s', label='Toy MITM work units')
    plt.yscale('log')
    plt.xlabel('Secret dimension n')
    plt.ylabel('Search work (log scale)')
    plt.title('Small-secret LWE: exhaustive search vs meet-in-the-middle')
    plt.grid(True, alpha=.3); plt.legend(); plt.tight_layout()
    plt.savefig(PLOTS / 'bruteforce_vs_mitm.png', dpi=160); plt.close()


def plot_branches(budget, extras):
    x = [r['branch_count'] for r in budget['records']]
    y = [r['mitm_work_units'] for r in budget['records']]
    x2 = [r['branch_count'] for r in extras['records']]
    y2 = [r['mitm_work_units'] for r in extras['records']]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(x, y, marker='o', label='Fixed total samples, repartitioned into branches')
    ax.plot(x2, y2, marker='s', label='More branches, more total LWE samples')
    ax.set_xlabel('Number of branches'); ax.set_ylabel('Toy MITM work units')
    ax.set_title('Does branching increase attack work?')
    ax.grid(True, alpha=.3); ax.legend(); fig.tight_layout()
    fig.savefig(PLOTS / 'branch_count_vs_attack_work.png', dpi=160); plt.close(fig)


def main():
    t0 = time.perf_counter()
    rows, cases = run_main_sweep()
    budget = run_branch_budget_experiment()
    extras = run_extra_branch_samples()
    pruning = run_pruning_leakage()
    noiseless = run_noiseless_linear_control()
    replications = run_replication_audit()
    mitm_hash_sweep = run_mitm_hash_sweep()
    pruning_sweep = run_pruning_replication_sweep()
    pruning_mitm = run_pruning_mitm_attack()
    pruning_mitm_early = run_pruning_mitm_earlystop()
    pruning_mitm_reps = run_pruning_mitm_replications()
    plot_scaling(rows)
    plot_branches(budget, extras)
    payload = {
        'metadata': {'python': sys.version, 'platform': platform.platform(),
                     'numpy': np.__version__, 'sympy': __import__('sympy').__version__,
                     'matplotlib': matplotlib.__version__, 'runtime_seconds': None},
        'design': {'q': Q, 'secret_set': list(SECRET_SET), 'eta': ETA,
                   'lwe_equation': 'b = A*s + e mod q',
                   'lattice': 'Lambda = A*Z^n + q*Z^m; b is within eta of a lattice point'},
        'main_sweep': rows,
        'branch_budget_comparison': budget,
        'extra_branch_samples': extras,
        'pruning_leakage_test': pruning,
        'noiseless_linear_control': noiseless,
        'multi_seed_replication_audit': replications,
        'mitm_hash_row_sweep': mitm_hash_sweep,
        'pruning_flag_replication_sweep': pruning_sweep,
        'pruning_mitm_attack': pruning_mitm,
        'pruning_mitm_early_stop_attack': pruning_mitm_early,
        'pruning_mitm_replications': pruning_mitm_reps,
        'case_details': cases,
    }
    payload['metadata']['runtime_seconds'] = time.perf_counter() - t0
    (OUT / 'results.json').write_text(json.dumps(payload, indent=2))
    # Flat summary CSV
    import csv
    with (OUT / 'main_sweep.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    with (OUT / 'branch_budget.csv').open('w', newline='') as f:
        flat = budget['records']
        w = csv.DictWriter(f, fieldnames=list(flat[0].keys()))
        w.writeheader(); w.writerows(flat)
    print(json.dumps({'runtime_seconds': payload['metadata']['runtime_seconds'],
                      'main_sweep': rows, 'branch_budget': budget,
                      'extra_branch_samples': extras, 'pruning_leakage_summary': {k:v for k,v in pruning.items() if k not in ['baseline_valid_preimages','combined_valid_preimages']},
                      'noiseless': noiseless, 'replications': replications,
                      'mitm_hash_sweep': mitm_hash_sweep, 'pruning_sweep': pruning_sweep,
                      'pruning_mitm_attack': pruning_mitm,
                      'pruning_mitm_early_stop_attack': pruning_mitm_early,
                      'pruning_mitm_replications': pruning_mitm_reps}, indent=2))

if __name__ == '__main__':
    main()
