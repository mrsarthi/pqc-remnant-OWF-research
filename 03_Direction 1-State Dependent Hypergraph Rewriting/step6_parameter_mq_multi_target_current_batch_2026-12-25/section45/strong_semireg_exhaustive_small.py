#!/usr/bin/env python3
"""Exhaustive finite strong-semi-regularity diagnostic for an n=20 MQ sample.

This is deliberately a finite diagnostic, NOT a proof of the asymptotic
0.17-strong semi-regularity hypothesis in Faugere et al. (2017).

For n=m=20, fix 16 variables and leave 4 (gamma=0.2). Enumerate every one
of the 2^16 fixed prefixes for one candidate-derived planted MQ system and
one uniform random planted MQ control. For each prefix:
  * count exact roots of the specialized 4-variable system;
  * compute its Boolean-ideal witness degree by checking when 1 enters the
    span of all products t*f_i with deg(t) <= D-2, modulo x_j^2=x_j.

The implementation uses bit-packed F2 vectors and exhaustive evaluation.
"""
import csv, math, random, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from multi_target_mq_audit import (
    random_full_rank_matrix, kernel_basis, direct_output, vec_to_bits,
    target_polynomials, evaluate_poly, particular_solution,
)

OUT = Path(__file__).resolve().parent
N = 20
K = 40
FIX = 16
FREE = N - FIX
PREFIXES = 1 << FIX
SEED = 20261225


def specialize(poly, prefix):
    out = [0] * (1 << FREE)
    fixed_mask = (1 << FIX) - 1
    for monomial, coeff in poly.items():
        fixed = monomial & fixed_mask
        if (prefix & fixed) != fixed:
            continue
        residual = monomial >> FIX
        out[residual] ^= coeff
    return out


def evaluate(coeffs, x):
    value = 0
    for monomial, coeff in enumerate(coeffs):
        if coeff and (x & monomial) == monomial:
            value ^= 1
    return value


def in_span_constant(rows, ncols):
    basis = [0] * ncols
    for row in rows:
        value = row
        while value:
            pivot = value.bit_length() - 1
            if basis[pivot]:
                value ^= basis[pivot]
            else:
                basis[pivot] = value
                break
    value = 1  # the constant monomial
    while value:
        pivot = value.bit_length() - 1
        if basis[pivot]:
            value ^= basis[pivot]
        else:
            return False
    return True


def multiply_boolean(poly, multiplier):
    out = 0
    for monomial in range(1 << FREE):
        if (poly >> monomial) & 1:
            out ^= 1 << (monomial | multiplier)
    return out


def witness_degree(polys):
    """Minimal D in {2,...,FREE+2} with 1 in Boolean Macaulay span.

    The span at degree D contains all t*f_i for square-free monomials t
    with degree(t) <= D-2. For an inconsistent Boolean system on FREE vars,
    a certificate must appear by D=FREE+2.
    """
    base = []
    for coeffs in polys:
        row = 0
        for monomial, coeff in enumerate(coeffs):
            if coeff:
                row ^= 1 << monomial
        base.append(row)
    rows = []
    multipliers = [m for m in range(1 << FREE)]
    for D in range(2, FREE + 3):
        max_mult_degree = D - 2
        for multiplier in multipliers:
            if multiplier.bit_count() == max_mult_degree:
                rows.extend(multiply_boolean(poly, multiplier) for poly in base)
        if in_span_constant(rows, 1 << FREE):
            return D
    return None


def analyze_family(label, polynomials):
    roots_by_prefix = Counter()
    witness_by_prefix = Counter()
    total_roots = 0
    for prefix in range(PREFIXES):
        specialized = [specialize(poly, prefix) for poly in polynomials]
        # Combine equation truth tables: a root is an assignment where every
        # equation evaluates to zero. This is much faster than reevaluating all
        # monomials separately for every assignment.
        nonzero_union = 0
        for poly in specialized:
            truth = 0
            for assignment in range(1 << FREE):
                if evaluate(poly, assignment):
                    truth |= 1 << assignment
            nonzero_union |= truth
        roots = (1 << FREE) - nonzero_union.bit_count()
        total_roots += roots
        roots_by_prefix[roots] += 1
        if roots == 0:
            d = witness_degree(specialized)
            witness_by_prefix[d] += 1
        else:
            witness_by_prefix['consistent'] += 1
    row = {
        'family': label,
        'n': N,
        'm': N,
        'fixed_variables': FIX,
        'free_variables': FREE,
        'gamma': FREE / N,
        'prefixes_exhausted': PREFIXES,
        'total_global_solutions': total_roots,
        'prefixes_with_solution': sum(v for r, v in roots_by_prefix.items() if r > 0),
        'prefixes_inconsistent_witness_degree_2': witness_by_prefix[2],
        'prefixes_inconsistent_witness_degree_3': witness_by_prefix[3],
        'prefixes_inconsistent_witness_degree_4plus': sum(v for d, v in witness_by_prefix.items() if isinstance(d, int) and d >= 4),
    }
    row['fraction_bad_at_predicted_degree_2'] = (
        row['prefixes_inconsistent_witness_degree_3'] + row['prefixes_inconsistent_witness_degree_4plus']
    ) / PREFIXES
    return row


def main():
    rng = random.Random(SEED)
    A0, rr, piv, transform = random_full_rank_matrix(rng, N, K)
    A1 = [rng.getrandbits(K) for _ in range(N)]
    V = kernel_basis(rr, piv, K)
    bstar = rng.getrandbits(K)
    target = direct_output(A0, A1, bstar, N, K)
    y0, y1 = vec_to_bits(target)
    _, candidate = target_polynomials(A0, A1, rr, piv, transform, V, y0, y1, N, K)
    b0 = particular_solution(rr, piv, transform, y0)
    diff = bstar ^ b0
    free_cols = [j for j in range(K) if j not in set(piv)]
    zstar = sum(1 << a for a, col in enumerate(free_cols) if (diff >> col) & 1)
    assert all(evaluate_poly(candidate[i], zstar) == 0 for i in range(N))

    control = []
    z_control = rng.getrandbits(N)
    for _ in range(N):
        p = {}
        for a in range(N):
            if rng.getrandbits(1):
                p[1 << a] = 1
        for a in range(N):
            for b in range(a + 1, N):
                if rng.getrandbits(1):
                    p[(1 << a) | (1 << b)] = 1
        value = 0
        for monomial, coeff in p.items():
            if (z_control & monomial) == monomial:
                value ^= coeff
        if value:
            p[0] = 1
        control.append(p)

    results = [
        analyze_family('structured_A0_A1_reduced', candidate),
        analyze_family('uniform_random_planted_MQ_control', control),
    ]
    out = OUT / 'strong_semireg_exhaustive_small.csv'
    with out.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        writer.writeheader()
        writer.writerows(results)
    print('\n'.join(str(r) for r in results))

if __name__ == '__main__':
    main()
