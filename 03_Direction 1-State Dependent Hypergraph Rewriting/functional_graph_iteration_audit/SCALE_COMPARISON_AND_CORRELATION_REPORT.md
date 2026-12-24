# Scaled Functional-Graph and Correlation Audit

**Date:** 2026-12-24  
**Target:** exact-binary map

\[
F_A(x)=-A G^{-1}(x)\pmod{q},\qquad q=2^\ell,\quad k=n\ell,
\]

with state space size \(N=q^n=2^k\).

## 1. Executive result

The scaled full-graph campaign produced a nuanced result:

1. **Mean functional-graph statistics are close to uniform random mappings** for the tested non-degenerate settings \(\ell\ge2\). In particular, the mean image-size profile after 1, 2, 4, ..., 2048 iterations is close at \(k=18\) and \(k=20\), and the initial \(k=22\) sample is also close.
2. **The lattice-map ensemble is not distributed like the random-mapping ensemble.** The across-matrix standard deviation of the one-step image ratio is about 33 times larger at \(k=18\) and \(k=20\). At \(k=22\) the ratio is about 93, but that comparison has only four lattice matrices and three completed random baselines. So the means match; the per-matrix variability does not.
3. **An exact pairwise-independence theorem explains some of the match.** For any two distinct nonzero binary inputs, their outputs under a uniformly random \(A\) are independent uniform elements of \(\mathbb Z_q^n\). The zero input is exceptional and is always fixed: \(F_A(0)=0\).
4. **The map is not a truly random function.** For XOR-related inputs there is an exact parity relation among outputs. Exhaustive testing over all 65,536 matrices in a small instance confirmed this relation and the predicted pairwise distributions.
5. **The degenerate parameter \(\ell=1\) is broken.** Then \(F_A\) is a linear map over \(\mathbb F_2\), and repeated iteration is computable by matrix exponentiation in logarithmically many matrix multiplications.

The correct classification is therefore: **random-mapping-like in several averaged low-order graph statistics, but structurally correlated and much more variable across matrices.** This is not a sequentiality proof and not a security result.

## 2. Full-graph experiment

Every tested map was enumerated on its complete domain. Functional graph statistics were computed in linear time using indegree peeling, cycle identification, and reverse-tree propagation. Image sizes \(|\operatorname{Im}(F_A^t)|\) were computed exactly from reverse-tree heights; the profile routine was checked against direct iteration on small random maps. The new Numba map builder was cross-checked against the earlier vectorized implementation on small parameter sets.

### 2.1 Completed campaign sizes

| \(k\) | Domain \(N=2^k\) | Random maps | Lattice matrices, \(\ell\ge2\) |
|---:|---:|---:|---:|
| 16 | 65,536 | 3 | 6 |
| 18 | 262,144 | 18 | 20 |
| 20 | 1,048,576 | 18 | 20 |
| 22 | 4,194,304 | 3 | 4 |

The \(k=16,\ell=1\) matrices are excluded from the primary comparison and treated separately in Section 5. The extended \(k=22\) rerun did not finish; incomplete rows are not included. The completed initial \(k=22\) run is included.

### 2.2 One-step image ratio: mean and variability

| \(k\) | Random-map mean (SD) | Lattice mean (SD) | Lattice/random SD ratio |
|---:|---:|---:|---:|
| 16 | 0.63255 (0.00220) | 0.64279 (0.01815) | 8.2× |
| 18 | 0.63207 (0.00055) | 0.63215 (0.01882) | 34.5× |
| 20 | 0.63193 (0.00035) | 0.63324 (0.01142) | 32.8× |
| 22 | 0.63205 (0.00011) | 0.63255 (0.01044) | 92.5× |

The random-mapping expectation is

\[
\mathbb E\frac{|\operatorname{Im}(f)|}{N}
=1-\left(1-\frac1N\right)^N
\longrightarrow 1-e^{-1}\approx0.63212.
\]

The means are close to this value. The unusually large lattice-map standard deviations are the important qualification: a typical sampled \(A\) is not as tightly concentrated around the random-map mean as a truly random function table.

### 2.3 Image-size profile over iterations

Mean image-size ratios at \(k=20\):

| \(t\) | Random mapping | Lattice map |
|---:|---:|---:|
| 1 | 0.63193 | 0.63324 |
| 2 | 0.46844 | 0.46988 |
| 4 | 0.31207 | 0.31342 |
| 8 | 0.18901 | 0.19018 |
| 16 | 0.10648 | 0.10739 |
| 32 | 0.05716 | 0.05773 |
| 64 | 0.02964 | 0.03003 |
| 128 | 0.01519 | 0.01541 |
| 256 | 0.00768 | 0.00791 |
| 512 | 0.00393 | 0.00411 |
| 1024 | 0.00215 | 0.00223 |
| 2048 | 0.00154 | 0.00138 |

At \(k=18\), the corresponding mean profiles also track closely. At \(k=22\), the initial four-matrix sample is close through the measured range, but the sample is too small to support a strong distributional conclusion.

### 2.4 Other graph statistics

At \(k=18\) and \(k=20\), the mean indegree variance is close to 1 for both ensembles. Mean sampled tail/cycle lengths and maximum tail/cycle lengths are on broadly similar scales, but the lattice maps exhibit larger across-matrix variation. Do not interpret agreement of means as equality of graph distributions.

## 3. Exact pairwise-independence theorem

Identify each state \(x\) with its binary decomposition

\[
b(x)=G^{-1}(x)\in\{0,1\}^k.
\]

Let \(b,c\) be distinct, nonzero binary vectors. Their supports are distinct nonempty subsets of \([k]\). There are indices \(i,j\) for which the two columns

\[
\begin{pmatrix}b_i&b_j\\c_i&c_j\end{pmatrix}
\]

have determinant \(\pm1\):

- if the supports are incomparable, choose one index in each set difference, giving columns \((1,0)\) and \((0,1)\);
- if one support is strictly contained in the other, choose one index in the intersection and one in the difference, giving \((1,1)\) and either \((0,1)\) or \((1,0)\).

A determinant \(\pm1\) is a unit modulo \(q=2^\ell\). Therefore, for each independent uniform row of \(A\), the pair of dot products with \(b,c\) is uniform on \(\mathbb Z_q^2\). The rows are independent, so

\[
\boxed{F_A(x),F_A(x')\text{ are independent uniform in }\mathbb Z_q^n}
\]

for every pair of distinct nonzero inputs \(x,x'\).

For one nonzero input, a coefficient with multiplier 1 makes the output uniform. But

\[
\boxed{F_A(0)=0}
\]

for every \(A\). Thus this is a pairwise-independent function family on the nonzero domain, with a fixed zero state—not a uniform random-function family.

### 3.1 Consequence for pair collisions

For every pair \(x\ne x'\), including pairs containing zero,

\[
\Pr_A[F_A(x)=F_A(x')]=1/N.
\]

If \(d_y=|F_A^{-1}(y)|\), then the number of colliding unordered input pairs is

\[
C_2=\sum_y\binom{d_y}{2}.
\]

Consequently,

\[
\boxed{\mathbb E_A[C_2]=\binom N2/N=(N-1)/2,}
\]

exactly the random-mapping expectation. This explains why the first collision moment agrees even though individual lattice maps vary much more widely.

## 4. Higher-order correlation: exact XOR parity relation

For binary vectors \(b,c\), let \(w=b\oplus c\) and let \(p=b\wedge c\) denote coordinatewise AND, interpreted as an integer binary vector. Then

\[
w=b+c-2p.
\]

By linearity of the expression \(-A(\cdot)\) over the integer ring,

\[
F(w)=F(b)+F(c)-2F(p)\pmod q.
\]

Reducing coordinatewise modulo 2 gives

\[
\boxed{F(w)\bmod2=(F(b)\bmod2)\oplus(F(c)\bmod2).}
\]

So the outputs on XOR-related inputs are not jointly independent. Their least-significant-bit vectors obey a deterministic relation.

### 4.1 Exhaustive verification

For \((n,\ell)=(2,2)\), all

\[
4^{2\cdot4}=65,536
\]

possible matrices \(A\) were enumerated.

- Three different pair geometries (disjoint supports, nested supports, and overlapping incomparable supports) each produced all 256 possible joint output pairs exactly 256 times.
- For a chosen XOR-related triple, the parity relation held for every matrix.
- Only 1,024 of the 4,096 possible output triples occurred; each occurred 64 times.
- The all-three-equal event occurred 256 times, exactly \(1/N^2\) of the matrices.

This is an exact finite exhaustive check consistent with the algebraic proof.

### 4.2 Triple-collision expectation

Despite the parity correlation, the probability that any three distinct inputs all collide is still \(1/N^2\):

- if the three binary inputs are linearly independent over \(\mathbb F_2\), their outputs are independent uniform;
- if they are dependent, the third is the XOR of the first two. The identity above shows that the diagonal event still has probability \(q^{-2}\) per output row, hence \(q^{-2n}=N^{-2}\);
- if one input is zero, pairwise independence gives the same probability.

Therefore

\[
\boxed{\mathbb E\left[\sum_y\binom{d_y}{3}\right]=\binom N3/N^2,}
\]

also matching a uniform random mapping. This is a useful correction to an initially explored but incorrect enhancement hypothesis; the missing condition in that calculation was the exact equation \(X=Y=2Z\), not merely that \(X\) is even.

Fourth and higher collision moments are not settled by this result. The measured fourth-moment samples were highly variable and are exploratory only.

## 5. Parameter edge case: \(\ell=1\) is algebraically broken

When \(\ell=1\), \(q=2\) and \(k=n\). Binary decomposition is the identity and minus equals plus modulo 2:

\[
F_A(x)=Ax\pmod2.
\]

Thus

\[
F_A^T(x)=A^T x\pmod2.
\]

Square-and-multiply computes \(A^T\) using \(O(\log T)\) matrix multiplications, each polynomial in \(k\). A small executable check compared this against direct iteration for several exponents and computed \(T=10^{12}\) using only 52 matrix multiplications at \(k=16\).

**Decision:** exclude \(\ell=1\) from any sequentiality candidate. In the graph campaign, the two tested \(k=16,\ell=1\) maps had image ratios 0.5 and 1.0, unlike the ordinary random-mapping profile; these are linear-map rank outcomes, not random-function behavior.

## 6. Structural interpretation

The image can be written as a subset-sum set in the finite abelian group \(G=\mathbb Z_q^n\):

\[
\operatorname{Im}(F_A)=
\left\{-\sum_{j=0}^{k-1}b_j A_{\cdot j}:b_j\in\{0,1\}\right\}.
\]

The domain size is exactly \(2^k=|G|\). The map is therefore a random binary subset-sum encoding into a group of the same size.

This explains the combination of observations:

- pairwise collision probabilities match a random function exactly;
- some low-order collision expectations match a random function exactly;
- XOR/parity constraints prove that higher-order output tuples are correlated;
- individual matrices have a much wider spread of image ratios and collision moments than random function tables.

The mean random-mapping profile is therefore not evidence that the family is itself a random mapping. The important object is the additive structure of the columns of \(A\).

## 7. Current classification

| Claim | Status |
|---|---|
| Pairwise independent uniform outputs for distinct nonzero inputs | **PROVEN** |
| Fixed zero state | **PROVEN** |
| Exact pair collision probability \(1/N\) | **PROVEN** |
| Expected pair-collision count matches random mapping | **PROVEN** |
| XOR parity relation for output LSBs | **PROVEN** |
| Non-3-wise independence | **PROVEN** |
| Expected triple-collision count matches random mapping | **PROVEN** |
| Mean image-size profile close to random mapping at tested sizes | **EXPERIMENTALLY SUPPORTED** |
| Across-matrix image-ratio variance much larger than random mappings | **EXPERIMENTALLY SUPPORTED** |
| Complete functional-graph distribution equals random mapping | **NOT ESTABLISHED** |
| Higher collision moments / component distribution | **UNRESOLVED** |
| \(\ell=1\) sequentiality | **DISPROVEN** |
| \(\ell\ge2\) sublinear-depth endpoint algorithm | **UNRESOLVED** |
| Exact-binary quantum sequentiality | **CONJECTURAL / UNPROVEN** |

## 8. Next mathematical target

Do not return immediately to generic cascade layouts. First characterize the additive structure of the subset-sum map.

1. Study collision relations
   \[
   A d=0\pmod q,\qquad d\in\{-1,0,1\}^k\setminus\{0\},
   \]
   and determine why the number of distinct image points varies much more across sampled matrices than for random functions.
2. Relate the signed-relation spectrum to image size, indegree moments, cycle nodes, and tail/cycle lengths.
3. Extend the output-correlation analysis beyond pairwise/triple collisions, using the Smith normal form or 2-adic invariant factors of matrices formed from input-difference vectors.
4. Then study adaptive orbit behavior: when the sequence of binary state vectors becomes linearly dependent over \(\mathbb F_2\), and what exact information this reveals about subsequent output bits.
5. Only after these structures are understood should we return to a history-preserving quantum cascade construction.

Do not call random-mapping-like average statistics a sequentiality proof. The next objective is to identify the correlations that the functional-graph averages hide.
