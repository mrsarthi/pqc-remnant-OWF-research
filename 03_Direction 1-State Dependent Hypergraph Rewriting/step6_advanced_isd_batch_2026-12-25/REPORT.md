# Step 6 — Advanced ISD literature and rate-envelope audit

**Batch date:** 2026-12-25  
**Scope:** Only the new advanced-ISD literature audit and rate-envelope calculations. This is not a cumulative research archive.  
**Status:** Step 6 remains **IN PROGRESS**. No parameter set is selected or certified.

## Executive result

The prior Step 6 screen used Grover–Prange as a quantum decoding reference. This batch checked more advanced quantum ISD literature and found that the comparison was incomplete:

1. Kachigar–Tillich (2017) give a quantum MMT + Grover + quantum-walk full-distance decoding exponent whose **maximum over all code rates** is 0.05869 per code length.
2. Li–Wang–Pan (2026) give a newer quantum BJMM/nearest-neighbor construction at one specific rate, **R = 0.454**, with time exponent 0.057866 and memory exponent 0.026094. That result is not a rate-matched result for our candidate rates, all of which are at least 0.5.
3. The 0.05869 figure is a global maximum over rates, not the exponent at each candidate rate. Multiplying it by each candidate's k gives only a coarse global envelope. It cannot certify 128-bit security at any particular candidate rate; the actual rate-specific attack exponent may be lower (and therefore the attack faster).
4. A separate audit shows that the previous minimum-distance/coset decoding estimates also need a careful distribution check. The d0 minimum-nonzero-codeword problem can be shortened to a standard syndrome-decoding instance. The d1 affine-coset problem has target syndrome A0·1, which is structurally derived from the public matrix. Applying a random-independent-syndrome ISD estimate to d1 without a reduction is not justified.
5. No candidate parameters should be frozen yet.

## 1. Mapping the binary kernel to a code-decoding problem

Let

\[
A_0=A\bmod 2\in\mathbb F_2^{n\times k},\qquad C=\ker(A_0),\qquad k=n\ell.
\]

For full row rank A0, C is a random-looking binary linear code of length k and dimension k−n, so its rate is

\[
R=\frac{k-n}{k}=1-\frac1\ell.
\]

The two quantities relevant to the directional-rank upper bound are

\[
d_0=\min_{0\ne s\in C}\operatorname{wt}(s),\qquad
 d_1=\min_{s\in C}\operatorname{wt}(1+s).
\]

Equivalently, d1 is the minimum weight in the affine set \(1+C\). If \(1\in C\), that set contains zero and d1=0; for a uniformly random full-row-rank A0 this exceptional event has probability \((2^{k-n}-1)/(2^k-1)\), approximately \(2^{-n}\). The typical case is \(A_0 1\ne0\).

For a random binary linear code of rate R, the first-moment Gilbert–Varshamov threshold for minimum distance and for distance from a fixed nonzero target vector to the code is

\[
\delta_{GV}(R)=H_2^{-1}(1-R)=H_2^{-1}(1/\ell).
\]

This is an ensemble threshold estimate, not a finite-size lower bound for every sampled A0. It also does not imply that the associated decoding instance has the same algorithmic distribution as ordinary random-syndrome decoding.
## 2. Important distinction: d0 versus d1 decoding distributions

### 2.1 d0: a legitimate shortening route

The d0 problem asks for a nonzero codeword of minimum weight. A nonzero codeword has some first nonzero coordinate j. Fixing that coordinate to 1 and shortening away the earlier zero coordinates turns the remaining condition into a syndrome equation whose target is the j-th column of the shortened parity-check matrix. For a uniformly random A0, that column is independent of the later columns.

Thus d0 can be attacked through a family of standard syndrome-decoding instances, with a polynomial (at most k) coordinate-choice overhead. This is a sound route for importing generic SD algorithms, subject to the exact shortening and finite-size parameters.

### 2.2 d1: do not silently assume an independent random syndrome

The d1 problem asks for a low-weight vector e in the affine coset

\[
1+C=\{1+s:s\in C\},\qquad A_0e=A_0 1.
\]

The right-hand side A0·1 is determined by the same public matrix A0. The usual random-syndrome SD distribution gives a uniformly random parity-check matrix together with an independently sampled syndrome. Those are not literally the same joint distribution.

It may be possible to prove an average-case equivalence or adapt an ISD algorithm to this planted/structured-coset distribution, but this batch has **not** supplied that reduction. Therefore:

- GV remains a useful random-code distance benchmark for d1.
- The previously reported d1 Grover–Prange / quantum-ISD work factors are **provisional algorithmic analogies**, not certified attacks on the exact d1 distribution.
- A valid d1 reduction or a direct algorithm for the structured coset is required before those numbers can influence parameter selection.

This correction does not invalidate the exact directional-rank identity or finite distance measurements. It limits the decoding-cost interpretation.

## 3. Advanced quantum ISD results

### 3.1 Kachigar–Tillich 2017

Kachigar and Tillich analyze quantum information-set decoding, including a combination of MMT, Grover search, and quantum walks. At the GV/full-distance point, their table reports

\[
\max_{0\le R\le1}\alpha(R,\delta_{GV})=0.05869.
\]

This is the **maximum over all code rates** for that algorithm, not a rate-specific exponent. For a candidate code of length k, the product 0.05869k is a global envelope on the algorithm's exponent. Since the fixed-rate exponent can be smaller, the envelope can overstate the cost of attacking a particular candidate.

It is therefore incorrect to interpret 0.05869k as a proven lower bound on work or as a 128-bit security certificate.

### 3.2 Li–Wang–Pan 2026

Li, Wang, and Pan's 2026 paper gives a quantum variant of a depth-2 BJMM / nearest-neighbor ISD framework. Their Theorem 4 states one explicit point:

\[
R=0.454,\qquad \delta_{GV}=0.125869,
\]

with

\[
T_Q=O(2^{0.057866N}),\qquad M_Q=O(2^{0.026094N}).
\]

The theorem's numerical parameter choices are optimized for that point. Our candidates have rates

\[
R\in\{0.5,\ 2/3,\ 0.75,\ 5/6,\ 7/8\}.
\]

The 2026 theorem cannot be transplanted to these rates by copying its exponent or its internal parameters. The next proper task is to implement the paper's full parameter constraints and numerically optimize the time/memory exponent at each of our rates.

### 3.3 Corrected classical full-distance baseline

The original Both–May 2018 time exponent of about 0.0885 was based on an analysis later shown to be flawed. The corrected analyses report a worst-rate full-distance exponent around 0.0950–0.0951 for BM18; BM17 is around 0.0953. The older 0.0885 figure must be marked **REJECTED** for security estimation.

Classical full-distance sieving-ISD has also been studied. The EUROCRYPT 2024 analysis reports improvements over older deterministic sieving-ISD in the full-distance asymptotic setting. However, that does not create a quantum exponent automatically.

### 3.4 Newer progressive sieving-ISD

A 2026 progressive sieving-ISD paper reports concrete 5–12 bit improvements for code-based KEM parameter sets, but explicitly leaves the asymptotic worst-case full-distance complexity open. Its concrete low-weight results must not be transplanted to the GV/full-distance regime used in our kernel analysis.

### 3.5 Quantum code sieving

A 2025 study gives quantum-walk speedups for a code-sieving subroutine, but finds that a natural quantum version of the sieving-based ISD framework does not outperform the first quantum ISD algorithm. It is therefore not justified to assume that classical full-distance sieving exponents yield an improved quantum attack.

### 3.6 Quantum circuit improvements

A 2026 circuit paper reports reductions in qubit count and Toffoli resources for the elimination/oracle used in Grover-accelerated ISD on HQC and Classic McEliece instances. These are important concrete resource improvements, but they optimize the circuit cost of the Grover–Prange-style oracle; they do not directly replace the asymptotic exponent analysis of quantum MMT/BJMM ISD at our GV rates.

## 4. Global-envelope screen for the current candidates

The previous Step 6 batch considered these illustrative candidates:

| ell | q | n | k | R = 1 − 1/ell | GV delta | rounded t |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 4 | 1,068 | 2,136 | 0.5000 | 0.110028 | 235 |
| 3 | 8 | 826 | 2,478 | 0.6667 | 0.061490 | 152 |
| 4 | 16 | 732 | 2,928 | 0.7500 | 0.041693 | 122 |
| 6 | 64 | 647 | 3,882 | 0.8333 | 0.024623 | 96 |
| 8 | 256 | 605 | 4,840 | 0.8750 | 0.017129 | 83 |

Using only the Kachigar–Tillich global maximum 0.05869 gives:

| ell | k | 0.05869 k (bits) | ideal packed A size |
|---:|---:|---:|---:|
| 2 | 2,136 | 125.36 | 570,312 bytes |
| 3 | 2,478 | 145.43 | 767,561 bytes |
| 4 | 2,928 | 171.84 | 1,071,648 bytes |
| 6 | 3,882 | 227.84 | 1,883,741 bytes |
| 8 | 4,840 | 284.06 | 2,928,200 bytes |

These values are **not rate-specific attack costs**. They are only the result of multiplying each length by the worst exponent across all rates. In particular, a result above 128 bits does not show that the candidate has 128-bit decoding security.

There is one narrower use of this envelope. Because d0 can be shortened to a standard syndrome-decoding instance, the Kachigar–Tillich algorithm family supplies a coarse asymptotic **upper bound on the cost of a d0-finding attack** (up to polynomial coordinate-choice overhead and the shortening details). For ell=2, the full-length envelope is only about 125.36 bits before shortening; the shortened length is no greater than k. Thus ell=2 does **not** meet a 128-bit standalone d0-discovery screen under this algorithmic upper-bound model. This does not itself break the endpoint function: the remaining directional-rank/MQ inversion attack must still be shown to benefit from the discovered codeword. For ell>=3, the envelope exceeds 128, but it is too loose to certify the candidates because the rate-specific exponent may be appreciably smaller. This d0 reading is asymptotic and does not replace finite-size analysis or an actual circuit/resource estimate.

The nominal length at which this global envelope reaches 128 is

\[
k\ge\left\lceil\frac{128}{0.05869}\right\rceil=2181.
\]

Rounding k to a multiple of ell gives k = 2182, 2181, 2184, 2184, 2184 for ell = 2, 3, 4, 6, 8 respectively. This is a bookkeeping threshold for the envelope only, **not a parameter recommendation**.

## 5. Multiple targets / same public matrix

The protocol-level target multiplicity must be stated before decoding estimates are used. A 2026 multi-instance code-based analysis shows that multiple syndromes under one public key can enable Decoding-One-Out-of-Many speedups, and that security can degrade as the number of sessions grows.

This does not automatically attack a single, specified endpoint challenge. It becomes relevant if a verifier or protocol exposes many target syndromes for the same fixed A and an attacker is allowed to solve any one of them, or if the security game gives the attacker a multi-target objective. We must specify whether the construction ever releases multiple challenges under the same A, and whether the adversary must answer one designated challenge or any challenge.

## 6. Evidence labels and corrections

| Claim | Status |
|---|---|
| Code rate of ker(A0) is 1 − 1/ell when A0 has full row rank | **PROVEN** |
| GV distance formula for the random-code ensemble | **THEORETICAL ENSEMBLE BENCHMARK** |
| Finite seeded measurements of d0 and d1 | **EXPERIMENTALLY SUPPORTED** (finite samples only) |
| d0 reduces by coordinate shortening to standard syndrome-decoding instances | **PROVEN** (under the stated full-rank/random-matrix model) |
| ell=2 d0 discovery has a coarse Q-MMTQW asymptotic upper envelope of about 125.36 bits (before shortening) | **ALGORITHMIC SCREEN; finite-size and circuit costs not evaluated** |
| d1 has the same input distribution as ordinary independent-syndrome SD | **UNRESOLVED; DO NOT ASSUME** |
| Kachigar–Tillich 0.05869 exponent | **PUBLISHED ALGORITHM UPPER-BOUND EXPONENT, GLOBAL MAX OVER RATES** |
| Li–Wang–Pan 0.057866 exponent at R = 0.454 | **PUBLISHED RATE-SPECIFIC RESULT; NOT OUR RATE** |
| Corrected BM18 full-distance exponent around 0.0950–0.0951 | **PUBLISHED CORRECTED CLASSICAL BASELINE** |
| 2026 progressive sieving gives an improved full-distance asymptotic exponent | **UNRESOLVED / NOT CLAIMED** |
| Any current candidate has 128-bit endpoint or decoding security | **NOT ESTABLISHED** |

## 7. Step 6 decision

**Do not freeze n, ell, q, k, or T.**

The correct next work is:

1. Implement the Li–Wang–Pan quantum BJMM/SS/NN formulas and optimize them at each exact candidate rate and GV weight.
2. Rate-match the Kachigar–Tillich quantum MMTQW algorithm at the same rates, with realistic time–space tradeoffs.
3. Re-evaluate d0 with a shortened-instance ISD analysis and derive an explicit solver for d1's structured affine-coset distribution. Do not use generic random-syndrome exponents for d1 until this is justified.
4. Compare all attacks in actual quantum resources: logical qubits, Toffoli count/depth, memory, preprocessing, and multi-target conditions.
5. Only then combine direction-finding cost with the full mod-4 MQ inversion cost and ask whether it affects the endpoint-sequentiality game.
6. Benchmark the exact F_A implementation on the user's local hardware and, separately, benchmark the intended proof-system implementation. The prior cloud CPU microbenchmark is not a local-device result.

Step 6 remains **IN PROGRESS**. The purpose of this batch is to correct the attack model and identify the missing rate-matched optimizer, not to recommend parameters.
