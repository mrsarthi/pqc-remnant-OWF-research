# Step 6 — First Quadratic Layer Distribution / Quantum-MQ Applicability Audit
Date: 2026-12-26

## Executive result

The first higher-bit (mod-4) inversion layer has a surprisingly clean conditional distribution.

After solving the low-bit equation

\[
A_0 b_0=y_0 \pmod 2,
\]

write

\[
b=b_0+Vz,\qquad d=k-n.
\]

For `y0 != 0`, each row of the first quadratic system is exactly:

\[
q_i(z)+\text{uniform affine polynomial},
\]

conditional on `A0,y0`. Therefore the row-polynomial distribution is exactly shift-invariant and 2-wise independent, and the rows are independent because the rows of `A1` are independent.

This means the **polynomial-side** distribution conditions used by Briaud et al.'s 2025/2026 framework are not an obstacle.

However, the published quantum algorithm requires additional global structure that our system does not have:
1. polynomial equations on disjoint blocks of variables;
2. an extension-field Reed–Solomon / list-decodable linear code constraint coupling those blocks.

Our first-stage system has all equations sharing the same variables and has already eliminated the only natural binary linear constraint (`A0 b=y0`) through `b=b0+Vz`. Thus the published polynomial-time quantum algorithm cannot be directly instantiated.

## Literature

Briaud et al.'s SODA 2026 paper proves an expected polynomial-time quantum algorithm for a specific class of underdetermined constant-degree polynomial systems. Its correctness theorem accepts shift-invariant, 2-wise independent polynomial distributions, but the construction also uses a structured Reed–Solomon-type linear code constraint and block-local polynomial equations.

The 2024 quadratic precursor was withdrawn after the authors were informed of a classical attack. The current 2025 preprint / SODA 2026 version is the relevant source for the degree-general framework. The withdrawn precursor is not used as a security result.

A separate independent web critique points to possible proof gaps in the 2025/2026 paper's decoding lemma. This is not an author correction or venue retraction, so it is recorded only as a secondary caveat and not treated as established invalidity. More importantly, our construction already fails the required system architecture, so this proof-status issue does not change the direct-applicability verdict.

## Exact mathematical derivation

Let `a0` and `a1` be one row of `A0,A1`. For a binary vector `b`,

\[
(a_0+2a_1)\cdot b
=
\sum_j a_{0j}b_j+2\sum_j a_{1j}b_j.
\]

Modulo 4, for the integer sum `S = sum_j a0_j b_j`,

\[
S \equiv
\operatorname{parity}(S)+
2\sum_{i<j}(a_{0i}b_i)(a_{0j}b_j)
\pmod4.
\]

The low-bit constraint kills the parity term. Substituting

\[
b=b_0+Vz
\]

leaves a quadratic part determined only by `A0,V`, plus an affine part whose random component is

\[
(a_1V)z+a_1b_0.
\]

Because `y0 != 0`, `b0 notin ker(A0)`, so `[V b0]` has rank `d+1`. A uniform `a1` therefore produces a uniform pair `(a1V,a1b0)`.

That proves the shift-invariant / 2-wise-independent claim.

## Quadratic polar-rank screen

The 2024 quadratic framework also allowed adversarial quadratic coefficients only with a sufficiently large alternating rank. We measured the polar ranks of individual first-layer quadratics.

For 200 sampled full-rank matrices at each size, the mean rank rose approximately as follows:

| n | d | mean polar rank |
|---:|---:|---:|
| 4 | 4 | ~1.8 |
| 6 | 6 | ~3.6 |
| 8 | 8 | ~5.4 |
| 10 | 10 | ~7.4 |
| 12 | 12 | ~9.3 |
| 16 | 16 | ~13.2 |
| 20 | 20 | ~17.0 |
| 24 | 24 | ~21.0 |
| 32 | 32 | ~28.8 |

For larger `n`, zero-rank rows disappeared in these samples and the rank was typically close to the ambient dimension. This means **low quadratic rank is not the main obstruction** to a possible future adaptation.

These are finite samples, not asymptotic lower bounds.

## Applicability matrix

| Requirement | Our first layer |
|---|---|
| Degree bounded / quadratic | YES |
| Underdetermined for ell >= 3 | YES |
| Shift-invariant polynomial distribution | YES, conditional on y0 != 0 |
| 2-wise independent polynomial distribution | YES, conditional on y0 != 0 |
| Independent row polynomials | YES, conditional on A0,y0 |
| Disjoint variable blocks per polynomial | NO |
| Required RS/extension-field code constraint | NO |
| Direct theorem application | NO |

## Security conclusion

This attack avenue is **not a break**.

The strongest result is actually useful for Step 6: we have now separated two questions that had been conflated:

1. Does our first quadratic layer have the random-polynomial distributional properties needed by the modern quantum framework? — **YES, conditionally.**
2. Does the published polynomial-time quantum algorithm therefore solve our first layer? — **NO, because the required code/block architecture is absent.**

A custom algorithm that removes that architectural requirement remains an open possibility.

## Next target

Investigate whether the natural low-bit linear relation `A0 b=y0` can be retained in a formulation that resembles the code-coupled systems of Briaud et al., without changing the inversion problem. If that cannot be done, move to an independent quantum attack on the block-coupled quadratic family, starting with Fourier/root-state methods and the exact structure of the shared quadratic polar matrices.
