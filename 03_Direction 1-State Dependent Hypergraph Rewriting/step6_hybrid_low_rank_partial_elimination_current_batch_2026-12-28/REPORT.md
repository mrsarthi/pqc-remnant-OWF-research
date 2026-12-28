# 63. Hybrid Low-Rank Normal Form + Partial Elimination Audit (2026-12-28)

## 63.1 Objective

The MinRank audit did not show an independent escape from low-weight discovery. The next question was whether a small recovered set of low-rank forms creates a useful joint-radical elimination.

The experiment uses the exact structured first-stage polar pencil established in Sections 47 and 52:

P_s = V^T diag(H^T s) V.

For the affine part, independent uniform linear coefficients are used. This matches the Section 47 result that, conditional on a nonzero low-bit target, the random A1 contribution supplies a uniform affine component. This is therefore a solver-impact test of the exact quadratic structure plus its documented affine distribution, not a complete later-layer inversion.

## 63.2 Attack mechanism

Select t recovered low-rank equations and compute their joint radical R.

In an adapted basis x = Uu + Rv, the selected equations are affine-linear in v. If the projected linear system in the radical coordinates has rank r, r radical coordinates can be eliminated without increasing quadratic degree.

Those r selected equations are then consumed as definitions, and degree-4 Macaulay linearization is measured on the remaining equations.

The control uses random alternating quadratic forms with exactly the same per-equation polar ranks and independent random affine coefficients.

## 63.3 Degree-4 results

Means over completed independent toy instances:

| d | t | structured eliminated | control eliminated | structured remaining vars | control remaining vars | structured degree-4 columns | control degree-4 columns | log2(control/structured columns) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 | 4 | 2.0 | 1.6 | 6.0 | 6.4 | 65.6 | 85.2 | 0.38 |
| 10 | 4 | 2.6 | 2.0 | 7.4 | 8.0 | 129.7 | 168.8 | 0.38 |
| 12 | 4 | 3.4 | 2.6 | 8.6 | 9.4 | 234.5 | 342.2 | 0.55 |
| 14 | 4 | 3.2 | 1.8 | 10.8 | 12.2 | 538.0 | 908.7 | 0.76 |
| 16 | 4 | 3.0 | 0.83 | 13.0 | 15.17 | 1119.3 | 2054.7 | 0.88 |
| 18 | 4 | 3.5 | 2.17 | 14.5 | 15.83 | 1723.7 | 2441.2 | 0.50 |

For eight recovered forms:

| d | structured eliminated | control eliminated | structured remaining vars | control remaining vars | structured degree-4 columns | control degree-4 columns | log2 ratio |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 | 0.1 | 0.0 | 7.9 | 8.0 | 156.6 | 163.0 | 0.06 |
| 10 | 0.4 | 0.0 | 9.6 | 10.0 | 334.0 | 386.0 | 0.21 |
| 12 | 0.5 | 0.0 | 11.5 | 12.0 | 678.0 | 794.0 | 0.23 |
| 14 | 0.4 | 0.0 | 13.6 | 14.0 | 1342.3 | 1471.0 | 0.13 |
| 16 | 0.17 | 0.0 | 15.83 | 16.0 | 2421.0 | 2517.0 | 0.06 |
| 18 | 0.5 | 0.0 | 17.5 | 18.0 | 3653.8 | 4048.0 | 0.15 |

The four-form route shows a real finite-size signal: structured low-rank forms expose more jointly radical directions than the rank-matched controls. The corresponding degree-4 monomial space is smaller by roughly 0.4 to 0.9 bits in the tested range.

The eight-form route largely loses the advantage because the joint radical is already close to zero.

## 63.4 Degree-5 check

A smaller degree-5 screen was run for d=8,10,12 with four selected forms:

| d | structured eliminated | control eliminated | structured remaining vars | control remaining vars | structured degree-5 columns | control degree-5 columns | log2 column ratio |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 | 1.33 | 1.50 | 6.67 | 6.50 | 108.0 | 98.5 | -0.13 |
| 10 | 2.83 | 2.17 | 7.17 | 7.83 | 143.5 | 202.5 | 0.50 |
| 12 | 1.67 | 1.67 | 10.33 | 10.33 | 905.8 | 905.8 | 0.00 |

The degree-5 result is mixed and does not reproduce a persistent advantage.

## 63.5 Interpretation

[Certain] The joint-radical elimination is algebraically valid. In the adapted coordinates, the selected equations are affine-linear in the joint-radical variables, so elimination need not raise the quadratic degree.

[Certain] At toy scale, the recovered low-weight forms sometimes have a larger joint radical than rank-matched random forms, producing a smaller degree-4 monomial space.

[Likely] The degree-4 signal is a genuine structural effect beyond marginal rank matching, because the controls preserve each equation's polar rank.

[Likely] The signal is too small and unstable to support a target-scale break claim. The advantage is at most about one bit in the tested degree-4 monomial-space proxy and largely disappears when eight forms are used.

[Certain] The degree-5 screen does not show a persistent advantage.

## 63.6 Critical limitation

This experiment starts after low-rank-form recovery. It does not include the cost of discovering the low-weight codewords, maintaining an independent basis, or solving the complete inverse problem.

It also does not reconstruct every target-dependent affine coefficient from a full inversion transcript.

Therefore the result cannot be converted into a security exponent.

The attack chain remains:

low-weight recovery -> joint-radical reduction -> algebraic solver -> inversion.

This experiment strengthens the middle arrow slightly, but it does not close the chain.

## 63.7 Decision

Step 6 remains IN PROGRESS.

Keep the hybrid route on the attack list, but do not replace the target-scale ISD/basis-recovery bottleneck. The next useful test is a higher-dimensional study of whether the four-form joint-radical advantage persists without cherry-picking the low-weight basis.

No 128-bit security claim is established.
