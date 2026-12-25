## 40. Rate-Specific Quantum ISD Optimization and Exact d0/d1 Shortening Reduction

**Date:** 2026-12-25  
**Roadmap:** Step 6 — parameter selection, still IN PROGRESS.  
**Scope:** current rate-optimization batch only. No historical archives are included in its ZIP.

### 40.1 Exact reduction of both low-weight direction problems

Let \(A_0=A\bmod2\in\mathbb F_2^{n\times k}\), \(k>n\),

\[
C=\ker A_0,\qquad d_0=\min_{0\ne s\in C}\operatorname{wt}(s),
\qquad d_1=\min_{s\in C}\operatorname{wt}(\mathbf1+s).
\]

For each coordinate \(j\), let \(a_j\) be column \(j\) of \(A_0\), and let \(H_j\) be \(A_0\) with column \(j\) deleted. Define

\[
\mu(H,t)=\min\{\operatorname{wt}(z):Hz=t\},
\]
with \(+\infty\) if unsolvable. Then the exact identities are

\[
\boxed{d_0=1+\min_j\mu(H_j,a_j)},\qquad
\boxed{d_1=\min_j\mu(H_j,A_0\mathbf1)}.
\]

The proofs are algebraic and included in `proof_d0_d1_shortening.md`.

For iid-uniform \(A_0\), each fixed \(H_j\) is independent of its deleted column \(a_j\). Thus \((H_j,a_j)\) is exactly a random parity-check matrix and independent uniform syndrome. Since

\[
A_0\mathbf1=H_j\mathbf1+a_j,
\]
conditioned on \(H_j\), the \(d_1\) syndrome is also uniform and independent. This resolves the earlier concern that the \(d_1\) target might be structurally unsuitable for a random-syndrome-decoding estimate.

**Important:** the \(k\) punctured instances are correlated with one another. The exact result concerns each fixed-coordinate marginal distribution. It does not rule out a joint algorithm exploiting all puncturings at once. Conditioning the original ensemble on full row rank changes the iid distribution by at most the negligible rank-failure probability \(<2^{n-k}\); the corresponding punctured-matrix rank-failure probability is \(<2^{n-k+1}\).

### 40.2 Exhaustive validation

The implementation enumerates every full-row-rank binary matrix for:

- \(n=1,k=3\): 7 matrices;
- \(n=2,k=4\): 210 matrices.

Both shortening identities pass all 217 checks with zero mismatches. The algebraic proof is the basis of the theorem; the exhaustive test checks the implementation.

### 40.3 Quantum ISD algorithms optimized at the actual code rates

For \(k=n\ell\), the shortened syndrome-decoding instance has length \(N=k-1\), redundancy \(n\), and asymptotic rate

\[
R=1-\frac1\ell.
\]

The optimizer compares:

1. Grover–Prange;
2. Kachigar–Tillich quantum MMTQW, using their rate-specific constrained expression (not the global worst-rate exponent as if it applied to every rate);
3. Li–Wang–Pan quantum subset-sum plus quantum nearest-neighbor formulas.

The Li–Wang–Pan values at \(R\in\{0.5,2/3,3/4,5/6,7/8\}\) are formula-driven optimizations performed in this project. Their paper gives a numerical example at \(R=0.454\); our implementation reproduces its published time and memory exponents to rounding precision. The results at our rates are not tabulated values copied from the paper.

| \(\ell\) | \(R\) | GV weight | Grover–Prange time exponent | KT MMTQW time exponent | LWP derived time exponent | LWP memory exponent |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 0.5000 | 0.110028 | 0.059933 | 0.058272 | 0.056529 | 0.032193 |
| 3 | 0.6667 | 0.061490 | 0.051706 | 0.050179 | 0.047987 | 0.029908 |
| 4 | 0.7500 | 0.041693 | 0.043717 | 0.042316 | 0.040197 | 0.026233 |
| 6 | 0.8333 | 0.024623 | 0.032987 | 0.031780 | 0.029995 | 0.020460 |
| 8 | 0.8750 | 0.017129 | 0.026475 | 0.025404 | 0.023914 | 0.016627 |

Exponents are asymptotic log-time/log-memory rates per shortened code length \(N\). The LWP formula optimizer found lower time exponents than the two other included algorithm families at all five rates. This is a comparison among these included algorithms only—not proof that LWP is globally optimal or that no better quantum ISD attack exists.

### 40.4 Illustrative direction-discovery size screen

Using the LWP derived time exponent, finite shortened rate \(R'=(k-1-n)/(k-1)\), and rounding \(k\) to a multiple of \(\ell\), the illustrative 128-bit direction-discovery screen is:

| \(\ell\) | \(n\) | \(k\) | \(N=k-1\) | Explicit full \(A\) storage |
|---:|---:|---:|---:|---:|
| 2 | 1,133 | 2,266 | 2,265 | 641,845 bytes |
| 3 | 890 | 2,670 | 2,669 | 891,113 bytes |
| 4 | 797 | 3,188 | 3,187 | 1,270,418 bytes |
| 6 | 712 | 4,272 | 4,271 | 2,281,248 bytes |
| 8 | 670 | 5,360 | 5,359 | 3,591,200 bytes |

Full explicit \(A\) storage is \(k^2/8\) bytes. The package also contains 192-bit and 256-bit screens.

These values target only the low-weight direction-discovery decoding subproblem under the selected algorithm/formula. They are not security parameters for the complete \(F_A^T\) endpoint function, are not lower bounds, and do not imply that an attacker who finds a direction can invert \(F_A\) or fast-forward it.

### 40.5 Status and limitations

- **PROVEN:** exact \(d_0,d_1\) puncturing identities.
- **PROVEN:** for iid-uniform \(A_0\), each fixed-coordinate punctured instance has the random-syndrome distribution, including the \(d_1\) instance.
- **EXPERIMENTALLY CHECKED:** 217 exhaustive small full-rank matrices, zero identity mismatches.
- **DERIVED / NUMERICALLY OPTIMIZED:** formula-based rate-specific exponents for three included quantum ISD families; LWP formula checked against its published numerical point.
- **UNRESOLVED:** joint exploitation of the correlated \(k\) puncturings; quantum lifting of 2026 progressive-sieving ISD; full multi-challenge fixed-\(A\) / DOOM analysis; circuit-level logical-qubit and depth accounting; end-to-end cost after directional-rank/MQ elimination.

**Step 6 remains IN PROGRESS. Do not freeze parameters and do not move to Step 7.**

### 40.6 Next work

1. Analyze the correlation and potential joint decoding speedup across the \(k\) punctured instances.
2. Audit the 2026 progressive-sieving ISD framework and determine what is known, or plausibly possible, for a quantum adaptation.
3. Analyze multi-challenge / decoding-one-out-of-many attacks for fixed public \(A\).
4. Combine direction-discovery cost with the subsequent directional-rank/MQ solver to obtain an end-to-end inversion estimate.
5. Translate abstract attack exponents into circuit-level time, logical qubits, and memory where source formulas support it.
