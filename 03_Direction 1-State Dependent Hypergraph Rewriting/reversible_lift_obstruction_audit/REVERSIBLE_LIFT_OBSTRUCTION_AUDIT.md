# Reversible Fixed-Lift Obstruction Audit

**Date:** 2026-12-24  
**Target:** exact-binary lattice map

\[
F_A(x)=-A G^{-1}(x)\pmod q,
\qquad q=2^\ell,
\qquad k=n\ell.
\]

## Executive result

The previously constructed partial-sum/carry lift is an **exact classical redundant representation**, but it must not be described as a reversible fixed-width quantum transition.

If \(F_A\) is non-injective, then for any injective encoding \(\Lambda\), the proposed transition

\[
\Lambda(x)\longmapsto \Lambda(F_A(x))
\]

is non-injective and therefore cannot be implemented by a unitary circuit on the encoded state alone.

This is a mathematical obstruction, not a numerical observation.

The correct quantum implementation must preserve enough information to distinguish colliding predecessors. In the simplest history-preserving construction this means retaining prior state information rather than overwriting it with the next state.

### New positive result

For uniformly random \(A\), the family \(F_A\) has an exact pairwise-collision property:

\[
\Pr_A[F_A(x)=F_A(x')]=2^{-k}
\]

for every distinct \(x,x'\in\mathbb Z_q^n\).

Therefore the expected number of colliding unordered input pairs is

\[
\binom{2^k}{2}2^{-k}=\frac{2^k-1}{2}.
\]

So collision structure is not an accidental corner case of the toy examples; it is built into the random-\(A\) family.

---

## 1. Reversible obstruction theorem

Let \(X\) be the original state space and let \(F:X\to X\) be non-injective. Let \(\Lambda:X\to\mathcal H\) be injective.

Suppose a reversible/quantum transition \(U\) were to satisfy

\[
U\lvert\Lambda(x)\rangle
=
\lvert\Lambda(F(x))\rangle
\]

for every valid encoded state.

Choose \(x\neq x'\) with

\[
F(x)=F(x').
\]

Because \(\Lambda\) is injective,

\[
\lvert\Lambda(x)\rangle\neq\lvert\Lambda(x')\rangle
\]

and the corresponding computational-basis states are orthogonal.

But the proposed transition sends both to the same basis state

\[
\lvert\Lambda(F(x))\rangle
=
\lvert\Lambda(F(x'))\rangle.
\]

A unitary preserves inner products, so this is impossible.

### Consequence

The phrase **“the lift is closed under iteration”** is valid as a classical representation identity, but **does not imply a reversible quantum update**.

The earlier lift therefore remains useful as a representation of one map evaluation, but not as a fixed-width in-place quantum state machine unless \(F_A\) happens to be injective.

---

## 2. Exact pairwise-collision calculation for random A

Write

\[
b=G^{-1}(x),\qquad b'=G^{-1}(x'),
\]

with \(b,b'\in\{0,1\}^k\) and \(b\neq b'\).

Let

\[
d=b-b'\in\{-1,0,1\}^k.
\]

Because \(b\neq b'\), at least one coordinate of \(d\) is \(+1\) or \(-1\).

For one output row \(r\), a collision requires

\[
A_r d\equiv0\pmod q.
\]

Choose a nonzero coordinate \(j\) of \(d\). Since \(d_j=\pm1\) and \(A_{r,j}\) is uniform in \(\mathbb Z_q\), the value

\[
A_{r,j}d_j
\]

is uniform in \(\mathbb Z_q\). Adding the contributions from the remaining coordinates preserves uniformity. Hence

\[
\Pr[A_r d=0]=\frac1q.
\]

The \(n\) rows are independently sampled, so

\[
\boxed{\Pr_A[F_A(x)=F_A(x')]=q^{-n}=2^{-k}.}
\]

This holds for every distinct pair \(x,x'\).

Thus the random-\(A\) family is pairwise-universal with respect to collisions on the binary domain.

---

## 3. Expected collision count

There are \(N=2^k\) possible inputs. Define one indicator for every unordered pair \(\{x,x'\}\) that collides.

There are

\[
\binom N2
\]

pairs and each collides with probability \(1/N\). Therefore

\[
\mathbb E[C]
=
\binom N2\frac1N
=
\boxed{\frac{N-1}{2}}.
\]

For example:

| \(n\) | \(\ell\) | \(k\) | \(N=2^k\) | Expected colliding pairs |
|---:|---:|---:|---:|---:|
| 2 | 2 | 4 | 16 | 7.5 |
| 2 | 3 | 6 | 64 | 31.5 |
| 4 | 2 | 8 | 256 | 127.5 |
| 3 | 3 | 9 | 512 | 255.5 |

This does not by itself prove a high-probability non-injectivity theorem, but it establishes a large expected collision population exactly.

---

## 4. Exhaustive random-A experiment

The test enumerated the entire \(2^k\)-element domain for every sampled matrix and counted distinct outputs.

| \(n\) | \(\ell\) | trials | injective matrices | injective fraction |
|---:|---:|---:|---:|---:|
| 2 | 2 | 200 | 14 | 7.0% |
| 2 | 3 | 2,000 | 7 | 0.35% |
| 4 | 2 | 1,000 | 2 | 0.20% |
| 3 | 3 | 1,000 | 0 | 0.0% |

These are finite-instance experiments, not an asymptotic probability proof. They are nevertheless consistent with the exact collision expectation above.

---

## 5. Iterated images become progressively non-injective

For sampled matrices, the exact image size of \(F_A^T\) was measured by exhaustive enumeration of all inputs.

Mean image sizes over independent random matrices:

| case | \(T=0\) | \(T=1\) | \(T=2\) | \(T=4\) | \(T=8\) |
|---|---:|---:|---:|---:|---:|
| \(n=2,\ell=3\) | 64 | 40.44 | 31.42 | 22.73 | 15.72 |
| \(n=3,\ell=3\) | 512 | 313.53 | 236.00 | 161.70 | 102.87 |
| \(n=4,\ell=2\) | 256 | 163.40 | 124.13 | 84.50 | 53.80 |

Mean maximum preimage multiplicity also increased with iteration. For example, in the \((n,\ell)=(3,3)\) case it rose approximately

\[
1\to3.9\to7.1\to10.0\to17.6\to21.0
\]

for \(T=0,1,2,3,6,8\) in the sampled campaign.

This is evidence that repeated iteration increases many-to-one structure rather than removing it.

---

## 6. What this changes for the cascade attack

The previous partial-sum lift suggested a closed transition

\[
\Lambda_A(x)\to\Lambda_A(F_A(x)).
\]

That transition cannot be treated as a reversible quantum cascade when \(F_A\) is non-injective.

A valid quantum attack must instead use a **history-preserving / garbage-preserving** computation, for example a sequence conceptually of the form

\[
|x_0\rangle|0\rangle|0\rangle\cdots
\to
|x_0\rangle|x_1\rangle|x_2\rangle\cdots,
\qquad x_{t+1}=F_A(x_t).
\]

The endpoint \(x_T\) can then be read while the earlier state information remains somewhere in the reversible workspace.

This does **not** prove that an \(o(T)\)-depth attack is impossible. Polynomial space in \(T\) is still allowed by the current attack model, and reversible computation can trade space against recomputation.

It does, however, eliminate one tempting route: a fixed-width canonical lift that simply overwrites the current encoded state with the next encoded state.

---

## 7. Research consequence

The next useful question is no longer:

> Can the canonical partial-sum lift itself be made into a repeated reversible cascade?

That route fails whenever \(F_A\) is non-injective.

The sharper question is:

> **Can the history-preserving computation of \(F_A^T\), including its required garbage/history, be reorganized into a fixed-dimensional cascade with polynomial resources and sublinear online depth?**

This is a materially stronger attack target.

The immediate structural obstacle is that arithmetic outputs such as XOR/parity and majority are not themselves single-pattern MultiC1 updates. A future cascade-friendly encoding would therefore need either:

1. a genuinely closed redundant representation of those local results, or
2. a controlled way to preserve the necessary history while avoiding exponential expansion of local alternatives.

---

## 8. Classification

| Claim | Status |
|---|---|
| Classical partial-sum lift is an exact representation | **PROVEN** |
| Lift is injective | **PROVEN** |
| Lift's canonical next-state map is reversible | **DISPROVEN when \(F_A\) is non-injective** |
| Random-A pairwise collision probability is \(2^{-k}\) | **PROVEN** |
| Expected colliding input pairs = \((2^k-1)/2\) | **PROVEN** |
| Random-A matrices are typically non-injective | **EXPERIMENTALLY SUPPORTED; asymptotic probability unresolved** |
| Iterated map becomes increasingly many-to-one in tested instances | **EXPERIMENTALLY SUPPORTED** |
| History-preserving cascade attack exists | **UNRESOLVED** |
| \(o(T)\) endpoint algorithm | **UNRESOLVED** |
| Quantum sequentiality | **CONJECTURAL / UNPROVEN** |

**Decision: KEEP the lattice candidate. Reject the fixed-width canonical-lift route. Continue with history-preserving cascade analysis.**
