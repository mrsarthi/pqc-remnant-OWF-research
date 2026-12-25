## 39. Advanced ISD Literature and Rate-Specific Security Audit (Step 6)

This update records only the advanced-ISD work completed in the December 25, 2026 batch. It supersedes any interpretation of the previous Step 6 Prange-only screen as a complete decoding-attack estimate.

### 39.1 Code mapping

Let \(A_0=A\bmod2\in\mathbb F_2^{n\times k}\), \(C=\ker A_0\), and assume \(A_0\) has full row rank. Then \(C\) is a binary \([k,k-n]\) code with rate

\[
R=1-\frac1\ell.
\]

The relevant distances are

\[
d_0=\min_{0\ne s\in C}\mathrm{wt}(s),\qquad
 d_1=\min_{s\in C}\mathrm{wt}(1+s),
\]

The affine set \(1+C\) contains zero only in the exceptional case \(1\in C\), whose probability for uniform full-row-rank A0 is \( (2^{k-n}-1)/(2^k-1)\approx2^{-n}\). The first-moment GV threshold for distance to a fixed nonzero target vector is \(\delta_{GV}=H_2^{-1}(1/\ell)\), but that does not make its decoding distribution identical to independent-syndrome SD.

### 39.2 Important decoding-distribution correction

- **d0:** minimum nonzero codeword search can be reduced by coordinate shortening to standard syndrome-decoding instances: fix the first nonzero coordinate to 1 and solve on the remaining columns. The fixed column is independent of the remaining random columns. A polynomial coordinate-choice overhead is sufficient.
- **d1:** the affine coset problem is \(A_0e=A_0 1\). The syndrome is derived from the same public matrix; it is not literally an independently sampled random syndrome. A random-syndrome ISD exponent must not be applied without an explicit reduction or a solver analysis for this structured coset. Previous d1 ISD work factors are provisional analogies pending this proof.

### 39.3 Quantum ISD literature

- Kachigar–Tillich (2017) report a quantum MMT + Grover + quantum-walk GV exponent of 0.05869, but this is the **maximum over all rates**. Multiplying by k is only a coarse global envelope. It is not the rate-specific exponent and cannot certify security.
- Li–Wang–Pan (2026), Theorem 4, report \(T_Q=O(2^{0.057866N})\), \(M_Q=O(2^{0.026094N})\) at \(R=0.454\), \(\delta=0.125869\). Our candidate rates are 0.5, 2/3, 0.75, 5/6, and 7/8; this single point cannot be transplanted to them.
- The original Both–May 2018 full-distance exponent near 0.0885 is invalidated by a flaw in the analysis. Corrected BM18 full-distance exponent is around 0.0950–0.0951; BM17 is around 0.0953.
- 2026 progressive sieving-ISD reports concrete NIST-KEM improvements but leaves worst-case full-distance asymptotics open.
- Quantum code-sieving work reports that a natural quantum sieving-ISD construction does not beat the first quantum ISD algorithm.
- 2026 quantum circuit improvements lower the resource count of Grover-ISD elimination oracles, but do not give a rate-specific full-distance MMT/BJMM exponent for our candidates.

### 39.4 Coarse global envelope only

The prior candidates and the coarse \(0.05869k\) products are:

| ell | q | n | k | R | GV delta | 0.05869k (bits) |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 4 | 1068 | 2136 | 0.5000 | 0.110028 | 125.36 |
| 3 | 8 | 826 | 2478 | 0.6667 | 0.061490 | 145.43 |
| 4 | 16 | 732 | 2928 | 0.7500 | 0.041693 | 171.84 |
| 6 | 64 | 647 | 3882 | 0.8333 | 0.024623 | 227.84 |
| 8 | 256 | 605 | 4840 | 0.8750 | 0.017129 | 284.06 |

These are not rate-specific work factors or lower bounds. The threshold \(\lceil128/0.05869\rceil=2181\) (rounded to legal multiples of ell) is only an envelope bookkeeping point, **not a security recommendation**. A narrower consequence is that d0 can be shortened to standard SD, so for ell=2 this coarse Q-MMTQW envelope is only about 125.36 bits at full length k (and shortening cannot increase the length); ell=2 therefore misses a standalone 128-bit d0-discovery screen under this asymptotic algorithm estimate. That is not an endpoint break: the full directional-rank/MQ inversion step still has to be attacked. For ell>=3 the envelope is too loose to certify anything because the rate-specific attack exponent may be smaller.

### 39.5 Multi-target caveat

A 2026 multi-instance code-based analysis shows that multiple syndromes under one public key can enable DOOM speedups. This does not automatically break a single specified endpoint challenge. The protocol must specify whether one fixed A may be used for many challenges, whether many target syndromes are exposed, and whether the attacker may solve any one target or must solve a designated target.

### 39.6 Status / next actions

**Step 6 remains IN PROGRESS. No parameters are frozen.** Next:

1. Numerically optimize Li–Wang–Pan's quantum BJMM/SS/NN formulas at each of our candidate rates.
2. Rate-match Kachigar–Tillich quantum MMTQW and time–space variants.
3. Finish a valid d0 finite-size ISD analysis and derive a direct algorithm/reduction for d1's structured coset.
4. Compare logical qubits, Toffoli count/depth, memory and time–space tradeoffs.
5. Reassess multi-target fixed-A exposure and then combine decoding with the full mod-4 MQ inversion cost.

Evidence labels: d0 shortening reduction **PROVEN** under the random full-row-rank model; d1 random-syndrome equivalence **UNRESOLVED**; published exponents are attack-algorithm estimates, never lower bounds; no candidate has 128-bit endpoint or decoding security established.
