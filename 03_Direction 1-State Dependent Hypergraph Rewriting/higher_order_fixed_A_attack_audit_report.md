# Fixed-Matrix Higher-Order Preprocessing Audit

**Date:** 2026-12-23  
**Target:** Exact-binary lattice iteration, toy parameters  
**Current verdict:** No sublinear-depth full-output break found in the tested attack families. A shallow-iteration partial-output leak is real; it does not by itself break the Goldreich–Levin TLP mask. This is not a security proof.

## 1. Function and attacker model

We tested the bit-coordinate map

\[
H_A(u)=G^{-1}(Au\bmod q),\qquad u\in\{0,1\}^{m},\quad q=2^\ell,\quad m=n\ell.
\]

For fixed public \(A\) and delay \(T\), the attacker may preprocess polynomially many input/output pairs before a fresh challenge \(u\) arrives. Its online task is only to output \(H_A^T(u)\); it is not required to output the intermediate trace.

All experiments below used \(q=8\) (\(\ell=3\)), small dimensions, and classical Python/NumPy. No quantum attack was implemented or tested.

## 2. Attack families

### A. Low-weight subset / truncated ANF preprocessing

For each fixed \(A,T\), evaluate \(H_A^T\) on all Boolean inputs of Hamming weight at most \(k\). Use the Boolean Möbius transform to recover the ANF coefficients through degree \(k\). Evaluate the resulting polynomial on fresh challenges.

This is a fixed-matrix preprocessing attack that predicts the final output, not the trace.

Findings:

- At \(T=2\), degree 4 recovers the least-significant bit of every residue coordinate exactly. For \(n=8,m=24\), the other 16 output bits had approximately 50% bit error.
- At \(T=4\) and \(T=8\), degree-4 predictors had approximately 50% error across the output in the tested instances; the \(T=2\) leakage did not persist at those delays.
- Increasing to degree 6 can recover additional bit positions in small dimensions, but the precomputation becomes a significant fraction of the full domain. At \(n=8,m=24\), 190,051 inputs (about 1.13% of the domain) were precomputed; no full-output matches were observed outside that support in four 4,000-challenge trials.

### B. Random-sample low-degree interpolation

For fixed \(A,T\), collect a polynomial number of random input/output pairs, fit a degree-4 polynomial over \(\mathbb F_2\), then evaluate it on fresh challenges.

This is a stronger extrapolation attempt than using only low-weight interpolation points.

| Dimension | Preprocessing features | Fresh unseen inputs | Full-output matches | Observed rate | Rate from guessing the remaining bits* |
|---|---:|---:|---:|---:|---:|
| \(n=6,m=18\) | 4,048 | 257,931 (exhaustive domain, excluding training inputs) | 52 | 0.0002016 | \(2^{-12}=0.0002441\) |
| \(n=7,m=21\) | 7,547 | 99,630 | 6 | 0.0000602 | \(2^{-14}=0.0000610\) |
| \(n=8,m=24\) | 12,951 low-weight ANF features | 99,922 | 3 | 0.0000300 | \(2^{-16}=0.0000153\) |

\*At \(T=2\), the predictor knows the \(n\) least-significant output bits exactly; if the other \(2n\) bits are guessed, complete-output success is \(2^{-2n}\). The n=8 result has only three matches, so it is consistent with this small-sample baseline rather than evidence of an improved predictor.

**Important correction:** an earlier raw count of full-output matches included test inputs already present in the preprocessing set. Those were memorization hits, not out-of-sample predictions. The table above excludes such repeats.

### C. Block-interaction preprocessing

Precomputed interactions touching at most \(r\) variable blocks, with multiple block partitions and delays \(T=2,4,8\). No complete out-of-support outputs were recovered; bit error remained near 50% in the tested settings. This is a limited toy audit, not an exhaustive attack search.

## 3. What the partial leakage means for the TLP mask

The lattice-TLP compiler uses a Goldreich–Levin predicate of the form

\[
 c=\langle r,y\rangle\oplus s,\qquad y=H_A^T(u),
\]

with fresh uniform \(r\). The attacker predicts \(s\) using its candidate output \(\hat y\):

\[
\hat s=c\oplus\langle r,\hat y\rangle.
\]

Let \(e=y\oplus\hat y\). For uniform independent \(r\):

- if \(e=0\), the prediction is correct;
- if \(e\ne0\), \(\langle r,e\rangle\) is a uniform bit, so the prediction succeeds with probability exactly \(1/2\).

Therefore

\[
\Pr[\hat s=s]=\frac12+\frac12\Pr[\hat y=y].
\]

Knowing only a subset of output bits does not by itself give a Goldreich–Levin advantage. At \(T=2\), knowing \(n\) of \(3n\) bits while guessing the rest gives an advantage of about \(2^{-2n-1}\), negligible as \(n\) grows, assuming the remaining bits cannot be predicted better.

This conclusion depends on \(r\) being uniform, independent, and generated honestly. Biased or attacker-chosen masks need a separate analysis.

## 4. Structural degree observation

For one application, output bit \(b\) of a residue modulo \(2^\ell\) is a Boolean polynomial of degree at most \(2^b\) in the input bits. A conservative composition bound is

\[
\deg\big([H_A^T(u)]_{i,b}\big)
\leq
\min\!\left(m,\,2^b\,2^{(\ell-1)(T-1)}\right).
\]

For \(q=8\), this permits degree-4 least-significant output bits at \(T=2\), explaining the observed leakage. The bound grows rapidly with \(T\); it does not yield a fixed-degree shortcut for large delays.

## 5. Literature / proof-game gap — important

The function-coordinate relationship is exact. If

\[
F_A(x)=-A G^{-1}(x)\pmod q,
\]

and \(H_B(u)=G^{-1}(Bu)\), then with \(B=-A\):

\[
H_{-A}(G^{-1}(x))=G^{-1}(F_A(x)),
\]

so the two iterated maps are conjugate under the binary-decomposition bijection. This resolves the formula-orientation issue.

However, **the associated hardness games are not automatically equivalent**:

- The lattice-TLP paper defines sequentiality as an adversary being unable to output the endpoint \(f^T(x)\) in depth \(o(T)\). Its TLP uses the full endpoint in the Goldreich–Levin predicate.
- The LM23 / SALSAA SIS-Seq relation asks for the endpoint *and* a complete binary staircase witness/trace. Papercraft/SALSAA's extraction argument recovers that trace from a successful proof.
- We do not currently have a reduction showing that a fast endpoint-only algorithm can be converted into a fast trace-finding algorithm.

Thus the TLP paper's output-only sequentiality assumption is the exact assumption our compiler needs. The LM/SIS-Seq trace assumption is relevant evidence, but it does not by itself prove the output-only property.

## 6. Verdict

- **Direct fixed-A basis / higher-order ANF attack:** no full-output break found.
- **Random-sample degree-4 interpolation:** no advantage beyond the known partial output and guessing the remaining bits was established in the tested scaling points.
- **Block interactions:** no useful full-output shortcut found in the tested configurations.
- **T=2 partial leakage:** experimentally confirmed and algebraically explained; not by itself a Goldreich–Levin break when the mask is uniform.
- **T=4,8 low-degree tests:** no useful degree-4 shortcut found.
- **Massively parallel asymptotic security:** unresolved.
- **Quantum preprocessing / online attacks:** not tested.
- **Most important open proof obligation:** bridge the output-only sequentiality game required by TLP to the witness/trace-oriented SIS-Seq assumption, or formulate and justify output-only sequentiality as a separate assumption.

**Decision: KEEP the mathematical candidate. Do not claim it is a proven secure foundation.**

## 7. Reproducibility artifacts

The associated scripts and raw outputs are packaged in `higher_order_fixed_A_attack_audit.zip`.

Key individual files:

- `higher_order_fixed_A_attack.py`: truncated ANF attack.
- `anf_k6_multimatrix_attack.py`: higher-degree, multiple-matrix tests.
- `block_interaction_preprocessing_attack.py`: block-interaction preprocessing.
- `random_interpolation_preprocessing_attack.py`: random-sample polynomial interpolation.
- `interpolation_exhaustive_n6.py`: exhaustive n=6, m=18 check.
- `interpolation_n7_campaign.py`: n=7 out-of-sample campaign.
- `anf_n8_t2_scale_test.py`: n=8, m=24, 100,000 fresh challenges.

## 8. Source references

- Agrawal, Malavolta, Zhang, *Time-Lock Puzzles from Lattices* (ePrint 2025/047): https://eprint.iacr.org/2025/047
- Lai and Malavolta, *Lattice-Based Timed Cryptography* (ePrint 2024/540): https://eprint.iacr.org/2024/540
- SALSAA / Papercraft+ 2026 version, SIS-Seq definition and trace-witness relation: https://opencryptology.org/2025/2124/versions/20260825T183202Z.pdf
