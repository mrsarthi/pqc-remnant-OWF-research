# Step 4 Research Report: Global Structured Representations, Transition-Operator Rank, and Quantum Block Encodings

**Date:** 2026-12-25  
**Research track:** L1 fixed-A quantum-preprocessing / endpoint-fast-forwarding audit  
**Roadmap location:** Step 4 only. This report does not advance to Step 5.

## Executive result

We tested whether the complete iterated map

\[
F_A^T(x),\qquad F_A(x)=-A G^{-1}(x)\pmod{2^\ell},\quad k=n\ell,
\]

admits compact global representations missed by the earlier local/block analysis.

The new work covers:

1. Balanced-partition rank diagnostics for OBDDs and ordered read-once algebraic branching programs (ROABPs).
2. Exact rank and singular-value structure of the deterministic transition operator.
3. Walsh/Fourier sparsity and selected bit-flip displacement commutators.
4. Direct block-encoding, sparse-access block-encoding, unitary-dilation, and QSVT applicability.

**No polynomial-resource sublinear-depth quantum fast-forwarding algorithm was found.** The results are mostly evidence against a few restricted compact-representation families. They are not lower bounds against arbitrary algebraic branching programs, general Boolean circuits, or quantum circuits.

---

## 1. Balanced-partition rank: OBDD and ROABP diagnostics

### 1.1 Rank certificates

For a selected output bit of \(F_A^T\), regard the bit as a Boolean function

\[
p:\{0,1\}^k\to\{0,1\}.
\]

For a balanced partition of input variables \(L\sqcup R=[k]\), construct its truth/communication matrix

\[
M_{a,c}=p(a,c),\qquad a\in\{0,1\}^{|L|},\ c\in\{0,1\}^{|R|}.
\]

Over \(\mathbb F_2\), its rank lower-bounds the width of a deterministic OBDD whose variable order has this cut: the state after reading the variables in \(L\) can take at most \(w\) values, so the communication matrix has rank at most \(w\).

Also construct the ANF coefficient flattening matrix \(C_{S,T}\), whose entry is the coefficient of monomial \(x_Sx_T\) in the canonical multilinear ANF of \(p\). The Boolean zeta/Möbius evaluation matrices on the two sides are invertible over \(\mathbb F_2\), so

\[
M=Z_L C Z_R^{\mathsf T},\qquad \operatorname{rank}(M)=\operatorname{rank}(C).
\]

The coefficient-matrix rank is the standard cut-rank characterization of ROABP width for the relevant variable order. This lets the same finite computation diagnose both OBDD truth-table width and ROABP width.

### 1.2 Experiment design

- Candidate maps were generated from uniformly sampled small matrices \(A\).
- Controls were uniformly random maps on the same domain, conditioned to fix zero.
- Three output bits were selected: bit 0, bit \(\lfloor k/2\rfloor\), and bit \(k-1\).
- Iterations \(T=1,2,3\) were tested.
- For \(k=12\), all \(\binom{12}{6}=924\) balanced left/right partitions were exhaustively evaluated.
- For \(k=16,18,20\), only 8 or 4 balanced partitions were sampled. These larger tests are descriptive only; they do not minimize over every possible variable order.

### 1.3 Results

For \(k=12\) (\(n=2,\ell=6\)), the mean over six candidate matrices of the *minimum over all 924 balanced partitions* for each selected output bit was:

| Iteration | Output bit 0 | Output bit 6 | Output bit 11 | Maximum over the 3 selected bits |
|---:|---:|---:|---:|---:|
| 1 | 1.3/64 | 1.8/64 | 13.3/64 | 13.3/64 |
| 2 | 19.2/64 | 22.5/64 | 56.2/64 | 56.2/64 |
| 3 | 55.8/64 | 56.2/64 | 56.2/64 | 56.2/64 |

The matched random-map controls were around 61/64 for all three bits and all tested iterations.

The interpretation is deliberately narrow:

- At \(T=2\), the high output bit had large minimum partition rank, while the lower two selected bits were less complex by this measure.
- At \(T=3\), all three selected bits had minimum rank around 56/64.
- Since every balanced cut was checked for \(k=12\), these are genuine min-partition results for the selected functions at this finite size. Any OBDD/ROABP variable order has a balanced middle cut, so the minimum over all balanced cuts is a width lower bound for each of these selected bits.

For larger dimensions, ranks across the **sampled** cuts were also high after two or three iterations:

| \(k\) and factorization | \(T=2\): mean best selected-bit min sampled rank | \(T=3\): mean best selected-bit min sampled rank | Maximum rank |
|---|---:|---:|---:|
| 16 (\(n=2,\ell=8\)) | 254.8 | 254.7 | 256 |
| 18 (\(n=3,\ell=6\)) | 509.7 | 509.7 | 512 |
| 20 (\(n=2,\ell=10\)) | 1018.0 | 1018.0 | 1024 |

For \(k=16,18,20\), the partitions were sampled rather than exhaustive. Thus these values show high rank at the tested cuts, **not** a min-over-all-orders lower bound.

### 1.4 What this says about branching programs

**EXPERIMENTALLY SUPPORTED:** after a few iterations, selected output bits become difficult to represent with small-width OBDDs/ROABPs for the tested partitions; for \(k=12\), exhaustive balanced-cut enumeration supports an actual restricted-model lower bound at that size.

**NOT ESTABLISHED:** no lower bound is obtained for arbitrary ABPs, unrestricted algebraic circuits, Boolean circuits, or quantum circuits. A general ABP may revisit variables and is not covered by the ROABP rank theorem. The 2026 algebraic-complexity literature itself emphasizes that strong general multilinear-ABP lower bounds remain difficult.

A relevant 2026 ITCS result proves non-closure under powering for **some** ROABP polynomial families. That supports the plausibility that iteration can destroy ROABP compactness, but it is not a theorem about our particular \(F_A\) functions.

Status: **RESTRICTED MODEL DIAGNOSTIC COMPLETED; GENERAL ABP ROUTE UNRESOLVED.**

---

## 2. Exact rank and singular values of the transition operator

For any finite map \(f:[N]\to[N]\), define

\[
P_t[y,x]=\mathbf 1[y=f^t(x)].
\]

Each column has exactly one nonzero entry. Let

\[
d_y(t)=|\{x:f^t(x)=y\}|,\qquad \Delta_t=\max_y d_y(t).
\]

Then the following identities are exact:

\[
P_tP_t^\dagger=\operatorname{diag}(d_y(t)),
\]

\[
\operatorname{rank}(P_t)=|\operatorname{Im}(f^t)|,
\]

and the nonzero singular values of \(P_t\) are precisely

\[
\sigma_y(P_t)=\sqrt{d_y(t)}.
\]

Therefore

\[
\|P_t\|_2=\sqrt{\Delta_t},\qquad
\sigma_{\min}^{+}(P_t)=1.
\]

If \(f^t\) is non-injective, \(P_t\) is non-normal: \(P_tP_t^\dagger\) is diagonal, whereas \(P_t^\dagger P_t\) has off-diagonal ones for distinct inputs sharing an image.

### 2.1 Approximate-rank implication

By the Eckart–Young theorem, any rank-\(r\) approximation with \(r<\operatorname{rank}(P_t)\) has spectral-norm error at least the smallest nonzero singular value, namely 1. For a normalized block encoding \(P_t/\alpha\), the corresponding gap is \(1/\alpha\).

This rules out a **spectrally accurate low-rank approximation** below that error threshold. It does not rule out other structured representations of the same operator.

### 2.2 Finite experiments

We exhaustively evaluated candidate maps and matched random-fixed-zero controls for \(k=12,16,18\), with \(T=1,\ldots,5\).

Representative \(k=18\) results:

| Configuration | Type | Rank fraction at T=1 | T=2 | T=3 | T=4 | T=5 |
|---|---|---:|---:|---:|---:|---:|
| \(n=3,\ell=6\) | Candidate | 0.636 | 0.473 | 0.379 | 0.316 | 0.272 |
| \(n=3,\ell=6\) | Random fixed-zero | 0.632 | 0.469 | 0.374 | 0.312 | 0.268 |
| \(n=2,\ell=9\) | Candidate | 0.633 | 0.470 | 0.375 | 0.313 | 0.269 |
| \(n=2,\ell=9\) | Random fixed-zero | 0.632 | 0.468 | 0.374 | 0.312 | 0.267 |

At \(k=18,T=5\), image rank is still about 0.27\(N\). The candidate and random-map controls are close. The \(k=12\) and \(k=16\) results show the same broad pattern.

**EXPERIMENTALLY SUPPORTED:** the transition matrices retain large exact rank for these finite dimensions and short iteration counts; their rank profile is close to the matched random-map baseline.

**PROVEN:** the rank/singular-value identities above.

**NOT ESTABLISHED:** no theorem follows for cryptographic \(k\), growing \(T\), or arbitrary compressed circuit representations. A matrix with high rank can still have a compact circuit description.

---

## 3. Walsh/Fourier representation and selected displacement commutators

### 3.1 Walsh transform

Let \(H\) be the normalized Walsh–Hadamard transform. We inspected

\[
\widetilde P_t=H P_t H.
\]

Its \((u,v)\) entry is the normalized Walsh coefficient

\[
(\widetilde P_t)_{u,v}
=2^{-k}\sum_x(-1)^{u\cdot f^t(x)+v\cdot x}.
\]

The row indexed by \(u\) is the Fourier spectrum of the Boolean character \((-1)^{u\cdot f^t(x)}\). A sparse or highly compressible Walsh representation could have provided an alternate basis for fast composition.

For \(k=12\), across three candidate matrices, Walsh matrix density was approximately 0.9375–0.9616 at one iteration and 0.9866–0.9872 at iterations two and three. Matched random maps were approximately 0.9873 at all three iterations.

Thus, after two iterations, the tested Walsh representations were nearly as dense as the random controls. No sparse Fourier superstep was identified.

**Small-instance anomaly disclosed:** for \(k=10\), one of the three generated matrices had a zero column (the corresponding input bit did not affect \(F_A\)). Its Walsh density was unusually low. This is a genuine degenerate sample, not a software failure. The matrix was

\[
A=\begin{pmatrix}
0&8&22&21&24&13&13&9&12&23\\
0&29&18&12&31&6&8&4&25&18
\end{pmatrix}.
\]

The anomalous case is retained in the raw data and excluded from any claim about typical density. A production parameter-generation procedure should specify whether such degenerate matrices are rejected or simply bounded by their sampling probability.

### 3.2 Hypercube bit-flip commutators

For each input-bit flip permutation \(S_i|x\rangle=|x\oplus e_i\rangle\), we computed over \(\mathbb F_2\)

\[
[P_t,S_i]_{+}=P_tS_i+S_iP_t.
\]

This is a selected first-order displacement diagnostic, not a universal displacement-rank measure.

At \(k=12\), the mean commutator rank divided by \(N\) was:

| Type | T=1 | T=2 | T=3 |
|---|---:|---:|---:|
| Candidate | 0.714 | 0.714 | 0.627 |
| Random fixed-zero | 0.838 | 0.706 | 0.604 |

The ranks remain a constant fraction of \(N\); no low-rank displacement structure appeared. Candidate values are somewhat below the control at some iterations, but still extensive.

Status: **EXPERIMENTALLY SUPPORTED NO SPARSE WALSH OR LOW-RANK SELECTED COMMUTATOR STRUCTURE IN THESE TESTS.** This is not a general lower bound on every possible basis or displacement operator.

---

## 4. Quantum block encodings and unitary dilations

### 4.1 Direct projection from the reversible forward evaluator

For \(f:[N]\to[N]\), a clean reversible forward evaluator is

\[
U_f:|x\rangle|0\rangle\mapsto|x\rangle|f(x)\rangle.
\]

Project the retained input register onto the uniform state \(|+\rangle=N^{-1/2}\sum_x|x\rangle\). With \(P_f[y,x]=\mathbf1[y=f(x)]\),

\[
(\langle+|\otimes I)U_f(|\psi\rangle\otimes|0\rangle)
=\frac{1}{\sqrt N}P_f|\psi\rangle.
\]

This is a valid block encoding with normalization

\[
\alpha=\sqrt N=2^{k/2}.
\]

For a basis input, the success probability is exactly \(1/N=2^{-k}\) for one application. Repeating the projected block for \(T\) iterations gives amplitude factor \(N^{-T/2}\), hence basis-input success probability \(N^{-T}=2^{-kT}\) without amplification.

Using standard amplitude amplification to compensate for this normalization costs on the order of \(\alpha=\sqrt N\) uses per transformation in the generic construction. This is not a fast-forwarding route; it is exponentially expensive in \(k\).

The small numerical checker verified the projection identity and singular-value formula to floating-point errors below \(5\times10^{-16}\) on five 16-state examples (constant, identity, cycle, random fixed-zero, and a genuine small candidate map). These are implementation checks of the algebraic identity, not quantum hardware experiments.

### 4.2 Sparse-access block encoding: apparent improvement, circular access requirement

The transition matrix \(P_t\) has:

- column sparsity exactly 1;
- row sparsity \(\Delta_t=\max_y| (f^t)^{-1}(y)|\).

A standard sparse-access block encoding can normalize by

\[
\alpha=\sqrt{1\cdot\Delta_t}=\sqrt{\Delta_t},
\]

but it requires both row- and column-index oracles. In this problem, the column oracle is easy (evaluate \(f^t(x)\)); the row oracle must enumerate inputs \(x\) satisfying \(f^t(x)=y\).

For one iteration, that row-preimage task is precisely the inverse problem already reduced to a group subset-sum instance. For later iterations it is an inverse-iterate/preimage problem. Therefore the apparently better normalization is not available for free from public \(A\). Constructing the row oracle may cost the hard work we are trying to avoid.

**Verdict:** sparse block encoding is not a valid shortcut unless an efficient, amortizable row-preimage oracle is first provided. The dependency is circular at present.

### 4.3 QSVT does not directly implement the iterate

For a general non-Hermitian matrix \(P=W\Sigma V^\dagger\), quantum singular-value transformation acts on its singular values, implementing transformations of the form

\[
W f(\Sigma)V^\dagger
\]

(or the corresponding even-parity form). It does not generally implement the matrix power \(P^T\).

Our transition operator is non-normal whenever \(f\) is non-injective. Thus the tempting substitution “use QSVT with polynomial \(z^T\)” is not valid as a direct method for computing \(P^T\). A Hermitian dilation can expose singular-value information, but it does not remove the row-preimage requirement or make the non-normal forward power into a singular-value polynomial.

### 4.4 Unitary dilation and history

The non-injective classical update cannot be made into a reversible in-place transition that discards the old state. A unitary implementation can retain the input and compute the output, or keep an environment/history register. Repeating it without clearing history recreates the storage cost already addressed by the history-preserving circuit and reversible-pebbling audit.

Status: **DIRECT POSTSELECTION BLOCK ENCODING REJECTED AS EXPONENTIALLY COSTLY; SPARSE-ACCESS ROUTE CIRCULAR WITHOUT PREIMAGE ORACLE; QSVT DOES NOT DIRECTLY MAP TO \(P^T\).**

---

## 5. Literature applicability notes

1. Andrews et al., *On Closure Properties of Read-Once Oblivious Algebraic Branching Programs* (ITCS 2026), prove non-closure under powering for certain explicit ROABP polynomial families. The result is a useful precedent, not a theorem about the Boolean output polynomials of our \(F_A\).
2. Fabris, Limaye, Srinivasan and Yehudayoff, *Multilinear Algebraic Branching Programs and the Min-Partition Rank Method* (CCC 2026), analyze the limitations and potential of min-partition rank for multilinear ABPs. This reinforces that high rank for selected partitions should not be promoted to a general ABP lower bound.
3. Sparse block-encoding theorems require row and column index access oracles, and achieve normalization \(\sqrt{s_rs_c}\). The row oracle is the circular obstacle for our transition graph.
4. QSVT is a singular-value transformation defined through the SVD, not a generic functional calculus for arbitrary non-normal matrices.

References:

- Andrews et al. (2026), ITCS 2026: https://drops.dagstuhl.de/storage/00lipics/lipics-vol362-itcs2026/html/LIPIcs.ITCS.2026.9/LIPIcs.ITCS.2026.9.html
- Fabris et al. (2026), CCC 2026: https://drops.dagstuhl.de/storage/00lipics/lipics-vol383-ccc2026/html/LIPIcs.CCC.2026.22/LIPIcs.CCC.2026.22.html
- Sparse-access block encoding theorem and required row/column oracles: https://quantumalgorithms.org/chap-classical-data-quantum-computers.html#3.3.3.1
- Lin (2026), *Mathematical and Numerical Analysis of Quantum Signal Processing*: https://epubs.siam.org/doi/full/10.1137/25M1806120

---

## 6. Step 4 ledger update

| Attack / representation route | Result | Status |
|---|---|---|
| OBDD / ROABP partition-rank audit | High min-partition ranks for selected bits at k=12; high sampled-cut ranks for larger k | **RESTRICTED-MODEL EVIDENCE** |
| General algebraic branching programs | Not bounded by this audit | **UNRESOLVED** |
| Exact rank/singular values of \(P_t\) | Formula proved; extensive image ranks in tested instances | **PROVEN IDENTITY + EXPERIMENTAL PROFILE** |
| Walsh/Fourier sparse representation | Nearly dense after two iterations in k=12 tests | **NO SPARSE ROUTE FOUND** |
| Bit-flip displacement commutators | Rank remains a substantial fraction of N | **NO LOW-RANK ROUTE FOUND** |
| Direct projection block encoding | Normalization \(2^{k/2}\), basis-state success \(2^{-k}\) | **REJECTED AS PRACTICAL FAST-FORWARDING ROUTE** |
| Sparse-access block encoding | Needs row-preimage oracle; circular | **UNRESOLVED / NOT FREE** |
| QSVT polynomial fast-forward of \(P_t\) | SVD transform does not equal non-normal matrix power | **REJECTED AS DIRECT ROUTE** |
| Unitary dilation | Carries old state/history for non-injective map | **NO HISTORY-FREE ROUTE** |

The current work does not establish that every polynomial-size quantum computation of \(F_A^T(x)\) has linear depth. In particular, we have not ruled out arbitrary algebraic branching programs, tensor-network representations with adaptive ordering, low-complexity quantum circuit families, or a new preprocessing structure.

## 7. Immediate next Step 4 task

The next targeted question is whether a more general **operator/tensor-network representation** can bypass the limitations of the tested bases:

1. Compute operator-Schmidt ranks of the vectorized transition operator across input/output qubit bipartitions and test matrix-product-operator (MPO) bond dimensions for small exact instances.
2. Compare candidate matrices with matched random maps and identify whether any structured bit ordering gives polynomially smaller bond dimensions.
3. Test whether the sparse row-preimage oracle can be amortized across many targets using the fixed-A subset-sum preprocessing structures already audited.
4. Keep exact cost accounting for preprocessing, memory/QRAQM, online depth, and success probability.

Do not move to Step 5 until this remaining Step 4 attack work is sufficiently covered.

**Current central question remains:**

\[
\boxed{\text{Can the complete endpoint computation be reorganized with polynomial resources to }o(T)\text{ online depth?}}
\]

Status: **UNRESOLVED.**
