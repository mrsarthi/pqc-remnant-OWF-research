# Step 6 — Rate-specific quantum ISD optimizer and exact shortening reduction

**Batch date:** 2026-12-25  
**Scope:** only the current rate-optimization batch. No historical Step 4/5 archives are included.

## Executive result

We completed the first rate-specific optimizer for the random-binary-code subproblems controlling the low-weight directions \(d_0,d_1\).

Two important results:

1. **Exact reduction (PROVEN):** both \(d_0\) and \(d_1\) can be expressed as a minimum over \(k\) punctured, ordinary random-syndrome-decoding instances. The apparently structured \(d_1\) syndrome \(A_0\mathbf1\) is uniform and independent of each punctured matrix \(H_j\), when conditioned on \(H_j\), because the deleted column remains uniform.
2. **Rate-specific costs (DERIVED / EXPERIMENTALLY OPTIMIZED):** on the five candidate rates, the Li–Wang–Pan QSS+QNN formula gives lower time exponents than Grover–Prange and Kachigar–Tillich MMTQW in the optimizer used here. These are continuous asymptotic formula optimizations, not proven lower bounds and not yet an exhaustive survey of every 2026 ISD attack.

No cryptographic parameters are frozen.

## 1. Exact reduction of both direction problems to random SD

Set \(A_0=A\bmod2\in\mathbb F_2^{n\times k}\), \(k=n\ell\), and define

\[
C=\ker A_0,\quad
d_0=\min_{0\ne s\in C}\operatorname{wt}(s),\quad
d_1=\min_{s\in C}\operatorname{wt}(\mathbf1+s).
\]

For each coordinate \(j\), let \(a_j\) be column \(j\) of \(A_0\), and \(H_j\) be \(A_0\) with column \(j\) removed. Let

\[
\mu(H,t)=\min\{\operatorname{wt}(z):Hz=t\}.
\]

Then

\[
d_0=1+\min_j\mu(H_j,a_j),
\qquad
d_1=\min_j\mu(H_j,A_0\mathbf1).
\]

The proof is included in `proof_d0_d1_shortening.md`.

For random iid \(A_0\), each \(H_j\) is independent of \(a_j\). Thus \(a_j\) is an independent uniform syndrome. Also

\[
A_0\mathbf1=H_j\mathbf1+a_j.
\]

Conditioned on \(H_j\), the right-hand side is uniform because \(a_j\) is uniform. Therefore each fixed-\(j\) \(d_1\) instance also has the ordinary random-syndrome distribution.

This resolves the earlier concern that the \(d_1\) target might be too structured for random-SD estimators. The \(k\) instances for different \(j\) are correlated with one another; the theorem is a statement about each instance's marginal distribution. A joint algorithm exploiting all \(k\) puncturings remains to be studied.

For \(k=n\ell\), the shortened SD code has length \(N=k-1\), redundancy \(n\), and rate

\[
R'=\frac{k-1-n}{k-1}\longrightarrow 1-\frac1\ell.
\]

Its GV relative weight approaches

\[
\omega_{\mathrm{GV}}=H_2^{-1}(1-R')\approx H_2^{-1}(1/\ell).
\]

The rank-deficiency probability of a random \(n\times(k-1)\) punctured matrix is at most \(2^{n-k+1}\); at candidate dimensions this is negligible. Conditioning \(A_0\) to have full row rank changes the iid ensemble by at most the corresponding negligible rank-failure probability.

### Exhaustive implementation check

`shortening_audit.py` tests every full-row-rank matrix in:
- \(n=1,k=3\): 7 matrices;
- \(n=2,k=4\): 210 matrices.

Both identities passed for all 217 matrices; zero mismatches. The algebraic proof—not the small exhaustive check—is the basis for the theorem.

## 2. Algorithms and formulas optimized

### A. Grover–Prange baseline

At GV weight \(\omega=H_2^{-1}(1-R)\),

\[
E_{\mathrm{GP}}(R)=\frac12\left[
H_2(\omega)-(1-R)H_2\left(\frac{\omega}{1-R}\right)
\right].
\]

### B. Kachigar–Tillich MMTQW

We implemented the constrained Theorem 4 optimization from Kachigar–Tillich (2017):

\[
E_{\mathrm{KT}}(R,\omega)=
\min_{(\pi,\Delta\pi,\lambda)\in\mathcal R}
\frac{\beta(R,\lambda,\pi,\Delta\pi)+
\gamma(R,\lambda,\pi,\omega)}2
\]

with the theorem's entropy functions and feasibility conditions. Code and parameters are in `optimizer.py` and `rate_optimizer_results.csv`.

The often-quoted \(0.05869\) exponent is the **maximum over code rates** in that paper, not the exponent at every rate. The current calculation minimizes the theorem's expression separately at each of our rates.

### C. Li–Wang–Pan quantum SS + quantum NN

Li–Wang–Pan (2026) provides:
- a quantum subset-sum (QSS) lemma, with \(T_{QSS}=V^{6/5}\) and \(M_{QSS}=V^{4/5}\) under its parameter relation;
- a quantum nearest-neighbour (QNN) lemma, with \(T_{QNN}=M_{QNN}=2^{(1-H(p_8)+H(p_4))m}\);
- the outer Grover/ISD success-probability formula.

We used the exact expressions in their paper and optimized the continuous asymptotic parameters. The paper's worked quantum theorem is at \(R=0.454\); values at our rates \(R\ge0.5\) are **our formula-driven extension**, not rate points printed in the paper.

The resulting total time exponent is

\[
E_{\mathrm{LWP}}=
\frac12 E_{\mathrm{succ}}+
(L-r_1)+
\max(E_{QSS},E_{QNN}),
\]

and the memory exponent is

\[
M_{\mathrm{LWP}}=\max(L/2,E_{QNN}).
\]

Here \(L\) denotes the normalized ISD extension parameter, not the modulus bit-width \(\ell\). The optimizer includes feasibility checks for the list-density and nearest-neighbour probability distributions. It searches the full \((L,w,u)\) parameterization, where \(u\in[0,1]\) describes the low-weight branch subject to \(r_1\le L\). For all five rates the optimized point lands at \(u=1\), i.e. \(r_1=L\).

### Published-point validation

At the Li–Wang–Pan published point \(R=0.454\), \(\omega=0.125869\), \(L=0.02300545\), \(w=0.01388464\), \(w_1=0.007811\), our implementation gives approximately:

| Quantity | Recomputed | Published |
|---|---:|---:|
| QSS time exponent | 0.01725409 | 0.01725412 |
| QNN time/memory exponent | 0.02609431 | 0.02609425 |
| Total time exponent | 0.05786611 | 0.05786596 |
| Memory exponent | 0.02609431 | 0.026094 |

The small differences are explained by rounded parameters. This is a strong formula-implementation check, not an independent proof of the algorithm.

The separate time-only optimization at \(R=0.454\) gives a lower time exponent about \(0.057170\) but requires a larger memory exponent about \(0.031770\). Thus the paper's published point is not dominated: it is a better-memory point on a time-memory trade-off.

## 3. Rate-specific results

All entries are asymptotic exponents per bit of the shortened code length \(N\). Smaller time exponent means a faster attack algorithm.

| Original \(\ell\) | Asymptotic code rate \(R=1-1/\ell\) | GV weight | Grover–Prange | KT MMTQW | LWP QSS+QNN time* | LWP memory* |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 0.5000 | 0.110028 | 0.059933 | 0.058272 | **0.056529** | 0.032193 |
| 3 | 0.6667 | 0.061490 | 0.051706 | 0.050179 | **0.047987** | 0.029908 |
| 4 | 0.7500 | 0.041693 | 0.043717 | 0.042316 | **0.040197** | 0.026233 |
| 6 | 0.8333 | 0.024623 | 0.032987 | 0.031780 | **0.029995** | 0.020460 |
| 8 | 0.8750 | 0.017129 | 0.026475 | 0.025404 | **0.023914** | 0.016627 |

\* LWP values are derived from the paper's published formulas and optimized here; they are not a rate table copied from the paper.

**Interpretation:** larger \(\ell\) makes the binary kernel code higher-rate and the GV direction weight smaller. Consequently the ISD time exponent falls. To maintain the same estimated direction-discovery work factor, \(k\) must increase substantially.

## 4. Illustrative 128-bit direction-discovery size screen

We re-evaluated the exponent using the finite shortened-code rate

\[
R'=(k-1-n)/(k-1)
\]

and rounded the original \(k=n\ell\) to a multiple of \(\ell\). The table uses the time-minimizing LWP point; the memory column is its abstract algorithmic memory exponent.

| \(\ell\) | \(n\) | Original \(k\) | Shortened \(N=k-1\) | Full q-ary \(A\) storage | LWP \(\log_2\) memory units |
|---:|---:|---:|---:|---:|---:|
| 2 | 1,133 | 2,266 | 2,265 | 641,845 B | 72.91 |
| 3 | 890 | 2,670 | 2,669 | 891,113 B | 79.84 |
| 4 | 797 | 3,188 | 3,187 | 1,270,418 B | 83.62 |
| 6 | 712 | 4,272 | 4,271 | 2,281,248 B | 87.40 |
| 8 | 670 | 5,360 | 5,359 | 3,591,200 B | 89.11 |

The full matrix \(A\) has \(k^2\) bits, so its explicit size is \(k^2/8\) bytes. The `finite_parameter_size_screen.csv` file also contains 192-bit and 256-bit screens.

These sizes target **only** the cost of the random-SD direction-discovery subproblem under this attack model. They are not parameter recommendations and do not mean the full endpoint function has 128-bit security. The memory column is an asymptotic abstract space count, not a physical-qubit estimate.

If \(A\) is a system-wide public parameter, its size need not be part of each user's public key. If \(A\) is compressed from a short seed, a quantum-secure pseudorandom generator assumption is added. This is not yet integrated into the signature design.

## 5. Memory trade-off example

At \(R=1/2\), optimizing the LWP expression with an explicit cap on its memory exponent gives this sample frontier:

| Memory exponent cap | Optimized time exponent |
|---:|---:|
| 0.015 | 0.057670 |
| 0.020 | 0.057137 |
| 0.025 | 0.056754 |
| 0.030 | 0.056551 |
| 0.032 | 0.056529 |

Three deterministic optimizer seeds found the same values to displayed precision. This is still a numerical Pareto search, not a proven exact frontier. The time-only point uses memory exponent around 0.03219.

## 6. What this does and does not mean

### Established
- **PROVEN:** exact \(d_0,d_1\) puncturing identities.
- **PROVEN:** for iid random \(A_0\), each fixed-coordinate shortened instance has a uniform independent syndrome, including the \(d_1\) target.
- **EXPERIMENTALLY CHECKED:** 217 exhaustive small matrices match both identities.
- **DERIVED / NUMERICALLY OPTIMIZED:** rate-specific KT and LWP exponents for our five candidate rates.
- **VALIDATED AGAINST LITERATURE:** the LWP formula implementation reproduces its published \(R=0.454\) theorem point to rounding precision.

### Not established
- These exponents are **not lower bounds** on all classical or quantum algorithms.
- A low-weight direction finder is not by itself an inversion attack on \(F_A\), much less an \(o(T)\) endpoint shortcut.
- The \(k\) punctured instances are correlated. A joint algorithm exploiting their shared origin is not yet analyzed.
- Progressive sieving-ISD (2026/633) is a new classical attack family and has not been quantum-lifted in this batch.
- Multi-instance/DOOM attacks under repeated public-\(A\) use need a separate model.
- No public-key, signature, or iteration parameter is frozen.

## 7. Step 6 status and next work

**Rate-specific quantum ISD optimizer: SUBSTANTIALLY COMPLETE.**  
**Step 6 parameter selection: IN PROGRESS.**

Next, in order:

1. Audit the 2026 progressive-sieving ISD framework against the punctured \(d_0/d_1\) instances and determine whether any quantum adaptation is known or plausible.
2. Analyze joint solving of the \(k\) correlated punctured syndrome instances and the multi-challenge fixed-\(A\) setting.
3. Revisit the directional-rank/MQ stage using the newly proven SD reduction; calculate the full end-to-end cost after direction discovery.
4. Translate abstract memory/time exponents into explicit logical-circuit resources where literature supports it.
5. Only then compare parameter families and decide whether any candidate deserves implementation benchmarking.

**Do not move to Step 7 or freeze parameters yet.**
