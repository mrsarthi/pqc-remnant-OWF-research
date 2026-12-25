# Sources and scope notes — Step 6 rate-specific ISD optimizer

## 1. Kachigar–Tillich (2017)

Ghazal Kachigar and Jean-Pierre Tillich, **“Quantum Information Set Decoding Algorithms,”** IACR ePrint 2017/213.

- PDF: https://eprint.iacr.org/2017/213.pdf
- The paper's introduction states the global worst-rate exponent \(0.05869\) for its MMT+representation+Grover+quantum-walk algorithm. That value is a maximum over rates, not a per-rate value.
- Theorem 4 gives the rate-specific exponent \(\alpha_{\mathrm{MMTQW}}(R,\omega)\) as a constrained minimization over \((\pi,\Delta\pi,\lambda)\). The included optimizer implements that theorem.
- Relevant live web references: `turn398622view0` (definitions and global envelope), `turn726845view0` (Theorem 4 formula and constraints).

## 2. Li, Wang and Pan (2026)

Yu Li, Li-Ping Wang and Xiangyu Pan, **“A novel improved information set decoding algorithm via nearest neighbor search,”** *Cybersecurity* 9, article 85 (published 11 June 2026).

- Article: https://link.springer.com/article/10.1186/s42400-025-00469-z
- DOI: https://doi.org/10.1186/s42400-025-00469-z
- The paper supplies quantum subset-sum (QSS) and quantum nearest-neighbor (QNN) formulas and a concrete theorem at \(R=0.454\), \(\omega=0.125869\), with time exponent \(0.057866\) and memory exponent \(0.026094\).
- The article's printed numerical theorem is for that single rate. The rates \(R\in\{0.5,2/3,3/4,5/6,7/8\}\) in this package are a **derived extension**: we implement the stated QSS/QNN formulas and optimize their continuous asymptotic parameters. They are not numbers directly tabulated by the paper.
- Our formula implementation was validated by substituting the paper's published \(R=0.454\) parameter set. It reproduces \(QSS=0.0172541\), \(QNN=0.0260943\), time exponent \(0.0578661\), and memory exponent \(0.0260943\), matching the paper within rounding.
- Relevant live web references: `turn791500view2` (paper date, abstract, claimed asymptotic result), `turn503068view1` (QSS and QNN lemmas), `turn624972view0` (algorithm and complexity formula), `turn503068view0` and `turn726845view2` (published numerical theorem and its parameters).

## 3. 2026 quantum circuit-level ISD

**“Improved Quantum Circuits for Information Set Decoding with Application to Code-Based Cryptography,”** Open Cryptology 2026/1411.

- Full text: https://opencryptology.org/2026/1411/text
- This is a circuit-level resource improvement for a Grover/Prange-style ISD oracle. It reports concrete logical-resource analyses for selected code-based schemes.
- It is relevant for later physical/circuit cost modelling, but it is not the same asymptotic quantum-walk MMTQW or QSS+QNN exponent optimizer used in this batch.
- Relevant live web reference: `turn726845view3` (resource comparisons and circuit-level discussion).

## 4. Important newer classical ISD work not included in the quantum exponent minimum

Tong Yu et al., **“Progressive Sieving-Style Information-Set Decoding Algorithm,”** IACR ePrint 2026/633.

- Full-text mirror: https://opencryptology.org/2026/633
- ePrint PDF: https://eprint.iacr.org/2026/633
- It gives a progressive sieving-ISD framework, including a decoding-one-out-of-many variant, under a binary-sieve heuristic and reports improved classical attack estimates for selected code-based schemes.
- The current batch does not quantum-lift this algorithm, and therefore does not claim the included quantum algorithms exhaust all possible quantum ISD attacks.
- Relevant live web reference: `turn696475search0`.

Alexander May and Gabriel Sá Diogo, **“Multi-Instance Security Degradation of Code-Based KEMs,”** IACR ePrint 2026/517.

- ePrint: https://eprint.iacr.org/2026/517
- The work studies DOOM/multi-instance speedups when many syndromes are available under reused public keys. It motivates a separate audit of challenge volume and shared-\(A\) use. It is not automatically an attack on the present single-shortened-instance reduction.
- Relevant live web reference: `turn696475search1`.

## 5. Scope and interpretation

The calculated exponents are asymptotic average-case attack costs for random binary linear codes and random syndromes, applied to the shortened instances described in `proof_d0_d1_shortening.md`.

They are **algorithm cost estimates**, not lower bounds and not security proofs. They do not prove the endpoint iteration \(F_A^T(x)\) is fast-forwardable. A solver for \(d_0\) or \(d_1\) must still be combined with the directional-rank/MQ stage to produce an actual inversion or endpoint attack.

The Li–Wang–Pan extension is a formula-driven research calculation. It needs independent implementation review and further circuit-level analysis before it can be used as a parameter-selection claim.
