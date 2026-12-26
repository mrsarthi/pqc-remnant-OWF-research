# Exact first-quadratic-layer distribution result

## Setting

Let

\[
A=A_0+2A_1 \pmod 4,\qquad A_0,A_1\in\mathbb F_2^{n\times k},
\]

with `rank(A0)=n`. Let `y0 != 0` be the target low-bit vector and choose

\[
A_0 b_0=y_0,\qquad V:\mathbb F_2^{d}\to\ker(A_0),\qquad d=k-n.
\]

Every low-bit solution is

\[
b=b_0+Vz.
\]

For one row of `A`, the first higher-bit (mod-4) equation is a polynomial

\[
p(z)=q(z)+\ell(z)+c
\]

of degree at most 2.

## Exact distribution lemma

For fixed `A0,y0`, with `y0 != 0`, the map

\[
a_1\longmapsto (a_1V,\;a_1b_0)
\]

is surjective onto \(\mathbb F_2^{d+1}\).

Reason:

* `rank(V)=d`.
* `b0` is not in `ker(A0)` because `A0 b0=y0 != 0`.
* Therefore the columns of `[V b0]` are linearly independent and have rank `d+1`.

Hence for uniformly random row `a1`, the linear and constant coefficients induced by `a1` are uniform over all `d+1` affine coefficients.

The quadratic part `q` is fixed once `A0,V,b0` are fixed. Thus the conditional polynomial distribution is exactly

\[
q+\text{UniformAffine}_d.
\]

### Shift invariance

For any shift `s`,

\[
q(z+s)=q(z)+L_s(z)+q(s)
\]

for some affine polynomial `L_s`. Adding a uniform affine polynomial preserves the uniform-affine distribution. Therefore the distribution is exactly shift-invariant.

### 2-wise independence

For distinct `x != y`, the random affine coefficients give two independent uniform values because the evaluation map

\[
(c,c_0)\mapsto (q(x)+c\cdot x+c_0,\;q(y)+c\cdot y+c_0)
\]

has rank 2. Thus `(p(x),p(y))` is uniform on `F2^2`.

### Row independence

Conditioned on `A0,y0`, the rows of `A1` are independent. Therefore the resulting row-polynomials are independently sampled from their respective conditional distributions.

### Exceptional case

If `y0=0`, a canonical choice may have `b0 in ker(A0)`, so the `d+1` surjectivity argument need not hold. For a uniformly random low-bit target, `Pr[y0=0]=2^{-n}`. This must nevertheless be handled separately in a worst-case security proof.

## Experimental verification

For `n=2,k=4`, every full-row-rank `A0` and every nonzero `y0` were checked, with all possible `A1` rows. The exact shift-invariance and 2-wise-independence tests passed with zero violations.

## Important limitation

The polynomial-side hypotheses of Briaud–Dinur–Ghosal–Jain–Lou–Sahai are therefore plausibly met (indeed exactly met conditionally for the first quadratic layer when `y0 != 0`).

However, their 2024/2026 quantum algorithm is not a generic solver for arbitrary underdetermined MQ systems. It additionally uses a very specific global linear-code structure: the polynomial equations are on disjoint variable blocks and are coupled by a Reed–Solomon/generalized Reed–Solomon code constraint over an extension field. Our residual system has neither that block-separable polynomial architecture nor the required code constraint.

Therefore the published polynomial-time quantum algorithm **does not directly apply** to our first-stage system.

The 2024 quadratic precursor was withdrawn after the authors were informed of a classical attack; the 2026 SODA paper is the revised degree-general framework. This batch does not rely on the withdrawn result.

Status:
- polynomial-side shift invariance: PROVEN (conditional on nonzero y0)
- polynomial-side 2-wise independence: PROVEN (conditional on nonzero y0)
- row-wise independence: PROVEN (conditional on A0,y0)
- direct applicability of the B/D/G/J/L/S quantum algorithm: REJECTED
- potential custom adaptation to our system: UNRESOLVED
