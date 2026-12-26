# Step 6 — Section 43: Section-Independent Target-Variation Rank

**Date:** 2026-12-25  
**Status:** Exact algebraic result + finite verification + random-matrix probability bound  
**Scope:** Fixed public binary matrix `A0`, modulus-4 preimage MQ reduction, and reuse across many targets. This report does not claim an inversion or endpoint attack.

## 1. Setup

Work over `F_2`. Let `A0` be a full-row-rank `n x k` matrix, `k=2n` for the parameter family studied here. Let

- `K = ker(A0)`;
- `V` be a `k x (k-n)` matrix whose columns are a basis of `K`;
- `U = rowspace(A0) = K^perp`;
- `a_i` be row `i` of `A0`;
- `Q_i(b) = sum_{j<l} (a_i)_j (a_i)_l b_j b_l`;
- `P_i` be the alternating polar matrix of `Q_i`, so `B_i(u,v)=u^T P_i v`.

For a right inverse `R` satisfying `A0 R = I_n`, write the binary low-part solution as

`b = R y0 + V z`.

The reduced mod-4 MQ equations have common quadratic part `Q(Vz)`, common `A1 Vz` term, and a target-dependent linear correction

`L_R(y0) = ( V^T P_1 R y0, ..., V^T P_n R y0 )`.

The remaining target-dependent terms are constants. Replacing the right inverse by another linear section gives exactly `R' = R + V S` for some matrix `S`.

## 2. Exact characterization of removable target directions

Define

`W = { u in F_2^k : V^T P_i u = 0 for every i }`.

Then `u in W` iff `P_i u` is in `U` for every row `i`.

For each row `a_i`, direct coordinate calculation gives

`P_i u = (a_i dot u) a_i + (a_i * u)`,

where `*` denotes coordinatewise multiplication. Since the first term is already in `U`,

`u in W  iff  a_i * u in U for every i`.

Let `D_u` be the diagonal coordinate-projection matrix with diagonal `u`. The condition is exactly

`D_u(U) subseteq U`.

Because `D_u` is an idempotent projection, this is equivalent to a direct-sum decomposition of the represented binary matroid across `supp(u)` and its complement. Therefore:

> **Theorem 1 (matroid-component characterization).** The vectors in `W` are exactly the indicator vectors of unions of connected components of the column matroid represented by `A0`. Consequently, `dim(W)` equals the number of connected components of that matroid.

This includes singleton loop/coloop components in the standard matroid decomposition.

## 3. Exact lower bound for every linear section

For any right inverse `R`, define the linear map

`L_R : F_2^n -> (F_2^{k-n})^n`

by

`L_R(y0) = (V^T P_i R y0)_i`.

If `L_R(y0)=0`, then `R y0` belongs to `W`. Since `A0 R = I`,

`y0 = A0 R y0` belongs to `A0(W)`.

Thus

`ker(L_R) subseteq A0(W)`,

which implies the section-independent bound

`rank(L_R) >= n - rank(A0|_W)`.

Combining this with Theorem 1 gives

`rank(L_R) >= n - min(n, c(A0))`,

where `c(A0)` is the number of column-matroid connected components. This generic component-count bound can be sharpened by using `rank(A0(W))` directly.

In particular, if the column matroid is connected, `W=span{1}` and `rank(A0|_W)<=1`. Therefore, for every linear right inverse `R`,

`rank(L_R) >= n-1`.

If `A0 1 = 0`, the stronger bound is `rank(L_R)>=n`.

**Interpretation:** for a connected column matroid, no single linear choice of kernel coordinates can remove the `y0`-dependent MQ linear correction in more than one independent target direction. At least `n-1` independent target directions retain a nonzero correction, regardless of the linear section chosen.

This does not rule out nonlinear target-dependent coordinate choices, general MQ algorithms, or amortized multi-target solving. It is an exact obstruction only for a common linear section.

## 4. Probability that a random `n x 2n` matrix is disconnected

For a fixed coordinate subset `S` of size `s`, let `A_S` and `A_{S^c}` be the two column submatrices. The matroid is disconnected across this partition exactly when their column spaces are complementary `r`- and `(n-r)`-dimensional subspaces.

Let `p_{n,m}(r)` be the probability that a uniform `n x m` binary matrix has rank `r`, and let

`c_n(r) = 2^{r(n-r)} / [n choose r]_2`

be the probability that a uniformly random `(n-r)`-subspace complements a fixed `r`-subspace. Then the probability of this fixed partition being a separation is

`p_s = sum_r p_{n,s}(r) p_{n,2n-s}(n-r) c_n(r)`.

A union bound over all nontrivial `S`, conditioned on full row rank, gives

`Pr[disconnected | rank(A0)=n] <= min(1, (sum_{s=1}^{2n-1} binom(2n,s) p_s) / Pr[rank(A0)=n])`.

The union bound double-counts `S` and `S^c`; that only makes it looser. It is a rigorous upper bound under the uniform random-matrix model.

Selected values from the calculation:

| n | k=2n | Upper bound on disconnected probability |
|---:|---:|---:|
| 8 | 16 | 0.28280 |
| 10 | 20 | 0.08107 |
| 12 | 24 | 0.02370 |
| 16 | 32 | 0.001955 |
| 20 | 40 | 0.0001526 |
| 24 | 48 | 1.1444e-5 |
| 32 | 64 | 5.9605e-8 |
| 48 | 96 | 1.3643e-12 |
| 64 | 128 | 2.7756e-17 (approximately `2^-55`) |

These are upper bounds, not estimates of the true probability. For `n=4,6`, the union bound is trivial (1).

## 5. Finite experiments

The section-rank Monte Carlo used RNG seed `20261225`, random full-row-rank matrices, and these sample counts:

| n | trials | connected (`dim W=1`) | mean `dim W` | mean `rank(A0(W))` | canonical `rank(L_R)` mean |
|---:|---:|---:|---:|---:|---:|
| 4 | 100 | 39 | 2.11 | 1.31 | 3.57 |
| 6 | 100 | 64 | 1.52 | 1.17 | 5.80 |
| 8 | 80 | 67 | 1.175 | 1.0125 | 7.9875 |
| 10 | 50 | 49 | 1.02 | 1.02 | 9.98 |
| 12 | 30 | 30 | 1.00 | 1.00 | 12.00 |
| 16 | 12 | 12 | 1.00 | 1.00 | 16.00 |
| 24 | 10 | 10 | 1.00 | 1.00 | 24.00 |
| 32 | 8 | 8 | 1.00 | 1.00 | 32.00 |
| 48 | 4 | 4 | 1.00 | 1.00 | 48.00 |
| 64 | 2 | 2 | 1.00 | 1.00 | 64.00 |

The canonical section's full rank in samples is stronger than the theorem's `n-1` lower bound, but only the latter is proved for all linear sections in the connected case.

A separate verification enumerated every full-row-rank matrix for `(n,k)=(1,2)` and `(2,4)`, and 40 additional random `(3,6)` matrices. It checked all right-inverse sections in each tested case:

| n,k | Matrices | Sections checked | Violations of rank lower bound |
|---|---:|---:|---:|
| 1,2 | 3 | 6 | 0 |
| 2,4 | 210 | 3,360 | 0 |
| 3,6 | 40 | 20,480 | 0 |

These experiments are implementation checks; the theorem is the proof.

## 6. Consequences for multiple targets

For fixed `A` and one chosen linear section:

- all targets share the same degree-2 coefficient tensor;
- the `A1 V z` term is fixed;
- changing `y1` changes only constants;
- changing `y0` changes the linear coefficient vector through `L_R(y0)`, and Theorem 1/2 prevent all those differences from being removed simultaneously by choosing a better linear section when the matroid is connected.

The target-independent Macaulay high-degree block can still be precomputed and reused. Matrix-vector computation of `L_R(y0)` is cheap. What has not been shown is an asymptotic improvement to the target-specific MQ solve from processing many such linear variants together.

The correct conclusion is **partial amortization only**: fixed-matrix setup and the high-degree elimination structure can be reused, but the target-dependent MQ systems do not all collapse to one common polynomial differing only in constants under any single linear section for connected `A0`.

## 7. Status and limitations

- Matroid-component characterization of `W`: **PROVEN**.
- Section-independent rank lower bound: **PROVEN**.
- Random-matrix disconnectedness union bound: **PROVEN upper bound** under the uniform full-rank matrix model.
- Finite Monte Carlo frequencies: **EXPERIMENTALLY SUPPORTED**.
- Canonical section full rank in sampled cases: **EXPERIMENTALLY SUPPORTED**, not a theorem.
- No multi-target MQ speedup: **NOT PROVEN**.
- No inversion or endpoint shortcut: **NOT ESTABLISHED**.

This work refines Step 6's parameter and multi-instance analysis. It does not select parameters and does not advance the roadmap to Step 7.
