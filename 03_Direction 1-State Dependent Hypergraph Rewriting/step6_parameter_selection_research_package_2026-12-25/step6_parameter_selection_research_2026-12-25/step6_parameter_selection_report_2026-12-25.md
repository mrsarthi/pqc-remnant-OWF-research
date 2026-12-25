# Step 6 — Parameter Selection: First Security/Cost Screen
Date: 2026-12-25

## Executive result

**Step 6 is IN PROGRESS. No final parameter set is justified yet.** The work so far gives a reproducible screening framework and identifies a significant tension between generic input-width floors, low-weight kernel-direction attacks, and iteration cost.

The frozen construction is

\[
F_A(x)=-A G^{-1}(x)\pmod q,\qquad q=2^\ell,\qquad k=n\ell,
\]

where \(A\in\mathbb Z_q^{n\times k}\), \(x\in\mathbb Z_q^n\), and \(G^{-1}\) is exact coordinate-wise binary decomposition. We retain \(\ell\ge2\); \(\ell=1\) is excluded as degenerate.

The purpose of Step 6 is not to select the biggest dimensions that fit. It is to justify \((n,\ell,q,T)\), distributions, randomness, attack cost and performance together.

## 1. Exact accounting

Since \(k=n\ell\), the explicit matrix contains

\[
nk\ell=k^2
\]

bits, so its raw storage is \(k^2/8\) bytes. The input and output state each contain \(k\) bits.

A direct iteration computes \(n\) modular sums, each selecting among \(k\) coefficients. This is \(nk\) coefficient-addition operations per round, each on \(\ell\)-bit values. A simple bit-operation proxy is

\[
C_{\rm round}=\Theta(nk\ell)=\Theta(k^2),\qquad
C_{\rm total}=\Theta(Tk^2).
\]

This is a cost proxy, not a measured cycle count. The previously constructed parallel arithmetic implementation has a polylogarithmic per-round circuit depth, while the sequentiality conjecture concerns whether the *T-round endpoint* can be computed with sublinear-in-T online depth.

## 2. Generic input-width floor

If a later security use requires generic preimage resistance for a k-bit input/output function, Grover search gives the basic yardstick \(2^{k/2}\). Thus \(k=256,384,512\) correspond to generic quantum preimage-search work factors of roughly 128, 192, and 256 bits.

This is only a generic search yardstick. It does not establish one-wayness of this structured function, and it does not prove endpoint sequentiality. A collision-search target may demand more output bits than this preimage floor; the relevant generic quantum collision yardstick is approximately \(2^{k/3}\), not \(2^{k/2}\), in the idealized black-box setting.

## 3. Matrix shape and the binary kernel code

Reducing \(A\) modulo 2 gives an \(n\times k\) binary matrix \(A_0\). When it has full row rank, \(\ker A_0\) has dimension \(k-n\), so its rate is

\[
R=\frac{k-n}{k}=1-\frac1\ell.
\]

For a random binary linear code, the GV estimate \(\delta\) solves

\[
H_2(\delta)=1-R=\frac1\ell.
\]

Therefore the expected minimum-weight scale is approximately \(\delta k\), or \(\ell\delta n\). The reproducible table shows that as \(\ell\) increases, the kernel-code rate increases and its GV relative distance decreases:

| ell | q | kernel rate | GV relative distance | weight / n |
|---:|---:|---:|---:|---:|
| 2 | 4 | 0.500 | 0.11003 | 0.22006 |
| 3 | 8 | 0.667 | 0.06149 | 0.18447 |
| 4 | 16 | 0.750 | 0.04169 | 0.16677 |
| 6 | 64 | 0.833 | 0.02462 | 0.14774 |
| 8 | 256 | 0.875 | 0.01713 | 0.13703 |
| 16 | 65536 | 0.938 | 0.00733 | 0.11723 |
| 32 | 4294967296 | 0.969 | 0.00321 | 0.10286 |

These are asymptotic random-code estimates, not measurements of the nonlinear endpoint function. The exact directional-rank identity and mod-4 MQ analysis from Step 4 apply specifically to the \(\ell=2\) setting explored so far. Do not extrapolate their finite-instance results to \(\ell>2\) without new proofs and experiments.

## 4. The low-weight-direction attack affects the screening

For \(\ell=2\), the binary kernel is a random-looking \([k,k/2]\) code. A 2025 paper reports a quantum full-distance ISD exponent of approximately \(2^{0.058326N}\) for code length \(N\). In our setting \(N=k=2n\), giving the rough exponent

\[
0.058326k=0.116652n.
\]

If we use this only as a *screening estimate* for the work needed to find a minimum-weight kernel vector, then a 128-bit exponent calls for approximately

\[
k\approx2196,\quad n\approx1098,\quad \ell=2,\quad q=4.
\]

The corresponding explicit matrix is about 602,802 bytes (about 0.575 MiB), and a round has a simple coefficient-addition proxy of 1,205,208. For 192 and 256-bit screening exponents, the table gives larger dimensions.

**Critical caveats:**

1. The 0.058326 exponent is an asymptotic algorithmic estimate for full-distance decoding/codeword search, not a lower bound.
2. It is not a full inversion attack on \(F_A\), and finding a low-weight direction has not been shown to produce an endpoint shortcut.
3. It estimates the \(\ell=2\) binary-kernel subproblem only. It must not be applied unchanged to \(\ell>2\) or to the \(d_1\) coset problem.
4. Finite-parameter concrete costs, memory, quantum gate costs and possible multi-instance improvements still need modelling.
5. Therefore \(n\approx1098\) is a conservative *direction-finding screen*, not a proven minimum security parameter for the construction.

A further caution is that 2026 work on progressive sieving-ISD reports concrete improvements for code-based cryptosystems. Its applicability to the precise minimum-distance task here and any quantum lift need a dedicated review before the ISD exponent is frozen.

## 5. Initial candidate families

Three intentionally different families are retained:

### Family A — compact-dimension baseline

For 128-bit generic quantum preimage search: \(k=256\), with trial shapes

- \((n,\ell,q)=(128,2,4)\)
- \((64,4,16)\)
- \((32,8,256)\)

The explicit matrix is 8 KiB in all three, because its raw bit count is \(k^2\). The \(\ell=2\) variant is the only one with directly relevant mod-4 directional-rank experiments. None is a defensible 128-bit sequentiality parameter set: the low-weight ISD screen for \(\ell=2\) is only about 14.93 exponent bits at \(k=256\).

### Family B — conservative low-weight-direction screen

For \(\ell=2\), choose \(k\) so the published asymptotic quantum ISD exponent reaches 128 bits: \((n,\ell,q,k)=(1098,2,4,2196)\). This is a useful benchmark point, not a recommended final deployment set. It substantially increases the matrix/workspace and per-round arithmetic cost.

### Family C — higher security levels

The same formula gives rough ell=2 screens at 192 and 256 exponent bits. These are deliberately included as scale references. They are not concrete security claims and are not yet appropriate for a final design.

## 6. T is a separate deployment knob

The sequentiality assumption is stated for polynomially bounded \(T\), but that does not choose a practical value. The work per honest evaluation scales as \(T\) times the per-round cost. The context's earlier experimental choice \(T=k^2\) is a research scaling point, not a final parameter.

For every candidate \(k\), evaluate at least:

- a small correctness/benchmark depth (e.g. \(T=2^{10}\));
- a medium stress depth (e.g. \(T=2^{16}\));
- the intended deployment delay (to be selected from measured wall-clock latency).

Do not equate a large T with a higher conventional security level. T controls sequential work; n/ell and the distribution control the instance family and algebraic attack surfaces.

## 7. Randomness and matrix distribution

There are two materially different choices:

**Uniform explicit A:** sample all \(k^2\) bits uniformly. This matches the mathematical game most cleanly, but requires \(k^2/8\) bytes to transmit/store per instance unless the matrix is a shared public parameter.

**Seed-expanded A:** publish a seed and expand it with a quantum-resistant XOF such as SHAKE256. This compresses the representation, but changes the distribution from information-theoretically uniform A to computationally pseudorandom A. The security argument needs a PRG/XOF hybrid under the chosen quantum model. A fixed seed also makes A fixed: preprocessing against that seed remains allowed in Model A. Per-instance seeds can reduce cross-instance reuse, but they do not prevent an attacker from preprocessing after seeing the seed and before the fresh x, unless the protocol releases the seed only together with x.

The exact placement/release of A must be fixed by the actual TLP protocol before selecting the Model A or Model B parameter row. A seed does not magically convert public fixed-A security into fresh-A security.

## 8. Multi-instance and key reuse

The Step-4 fixed-A work means that reusing one A across many puzzles is not automatically acceptable. Step 6 must compare:

- one global A for all users/puzzles;
- one A per user/key;
- one fresh A per puzzle;
- independently seeded matrices versus correlated derivations.

The current conservative protocol direction is independent per-puzzle A seeds, with seed and challenge released together when Model B is intended. If the selected SRE/TLP format reveals A before x, use the stronger fixed-A offline-preprocessing assumption instead. Neither option has a completed complete-protocol proof yet.

## 9. Ed25519 comparison and feasibility

The frozen aspirational goal remains 32-byte seed, 32-byte public key, 64-byte signature. These are not consequences of choosing k. At most, a 32-byte seed can describe a pseudorandom matrix; the complete signature, proof, nonce, public parameters and metadata still must be counted.

For context, RFC 8032 specifies a 32-octet Ed25519 private seed, 32-octet public key and 64-octet signature. Modern PQ standards illustrate the size tension: ML-DSA-44 uses a 1,312-byte public key and 2,420-byte signature; SLH-DSA-SHA2-128s has a 32-byte public key but a 7,856-byte signature. The 32/32/64 target is therefore an ambitious design target, not a reasonable assumption to build into the parameter choice.

Most importantly, this L1 iteration is a sequential-function/TLP core, not yet a signature scheme. Step 6 cannot establish Ed25519-like signing throughput or signature size before Steps 7–16 design and prove the complete signature construction.

## 10. Step 6 status and decisions

**Completed in this batch:**

- Exact storage and arithmetic scaling formulas.
- Generic quantum preimage-width yardstick.
- Binary-kernel code-rate/GV scaling across \(\ell\).
- A conservative \(\ell=2\) low-weight-direction ISD screening table.
- Initial parameter families for further benchmark and cryptanalysis.
- Explicit distinction between per-instance and fixed-A distribution models.

**Still open:**

1. Concrete finite-size quantum ISD estimates for the exact \(d_0\) and \(d_1\) problems.
2. Applicability of 2026 progressive sieving and any quantum improvements to those specific tasks.
3. Attack costs for \(\ell>2\), including whether mod-4 projections preserve or worsen the attack.
4. Full MQ inversion cost after direction finding; no current mapping from ISD exponent to endpoint-break cost.
5. Quantum multi-instance degradation and shared-seed effects.
6. Concrete finite-gate estimates for the actual circuit model.
7. T selection from target latency and measured implementation.
8. Whether a seed-expanded A has a clean quantum-PRG hybrid in the complete protocol.
9. Complete TLP/signature size and benchmark accounting.

**Current recommendation:** keep \(\ell=2\) as the primary experimentally grounded branch; retain \(k=256\) only as a small baseline and \(k\approx2196\) as a conservative low-weight-direction benchmark point. Do not label either one “secure” yet. Benchmark both with multiple T values, then refine the codeword-search estimates and the complete inversion cost before choosing a deployment set.

## References

- Lai and Malavolta, *Lattice-Based Timed Cryptography*, ePrint 2024/540 (the exact-binary sequentiality lineage and discussion of relaxed vs exact variants): https://eprint.iacr.org/2024/540
- Peikert and Tang, *Cryptanalysis of Lattice-Based Sequentiality Assumptions and Proofs of Sequential Work*, ePrint 2023/1880: https://eprint.iacr.org/2023/1880
- Li, *From Subset-Sum to Decoding: Improved Classical and Quantum Algorithms via Ternary Representation Technique*, Information 16(10), 887 (2025): https://doi.org/10.3390/info16100887
- Yu et al., *Progressive Sieving-Style Information-Set Decoding Algorithm*, ePrint 2026/633: https://eprint.iacr.org/2026/633
- RFC 8032, Ed25519 key/signature sizes: https://www.rfc-editor.org/rfc/rfc8032
- NIST FIPS 204, ML-DSA: https://nvlpubs.nist.gov/nistpubs/fips/NIST.FIPS.204.pdf
- RFC 9958, PQC for Engineers (comparative PQ signature sizes): https://www.rfc-editor.org/rfc/rfc9958


## 11. Closest implemented benchmark: Papercraft (important comparison, not direct parameter transfer)

The 2025 Papercraft implementation is the closest practical reference point for a lattice-based VDF using exact-binary sequentiality. It reports a configuration with over six minutes of evaluation, about seven seconds of verification, roughly four hours of proving, and 15.38 MB communication. Its implementation measurements include evaluation rounds in the tens or hundreds of thousands, with roughly 0.9 ms per round on a large server-class machine. This is a strong warning about the gap between a compact round function and a compact *proof-bearing TLP/VDF*.

However, Papercraft is **not the same parameter set** as our current scalar-modulus candidate. It uses a cyclotomic-ring setting and chooses a prime modulus around 2^62 to satisfy ring-switching and challenge-set requirements. Its choice of modulus and proof compiler cannot be copied into our `q=2^ell` integer map without a construction-level equivalence proof. Conversely, our `q=4` branch cannot be assumed to satisfy Papercraft's ring/proof-system requirements.

The actionable conclusion is that Step 6 must track two parameter layers separately:

1. **Bare-function parameters:** `(n, ell, q, T)` for `F_A` and its sequentiality assumption.
2. **Compiler/protocol parameters:** ring, modulus, proof parameters, repetitions, proof/communication size, prover and verifier work.

Step 7 will determine whether the current `q=2^ell` function can be embedded into an existing exact-binariness proof system. If not, the function or modulus may need a new compiler or a carefully proved variant. This is a compatibility gate, not permission to change q silently.

Source: Papercraft reports its practical performance and exact-binary motivation in the full text; see the lines around the abstract/introduction and Section 7 parameter selection. https://opencryptology.org/2025/879/text

## 12. Seed length and public-parameter accounting

If a matrix is expanded from a public seed, the seed itself is part of the public statement/parameter accounting unless it is a genuinely global fixed parameter. A generic quantum brute-force yardstick of `2^lambda` against the seed suggests seed lengths of `2*lambda` bits: 32 bytes for 128-bit, 48 bytes for 192-bit, and 64 bytes for 256-bit generic quantum preimage resistance. This is not a proof of a quantum-secure XOF expansion, and it is only the seed's size—not the full public key or signature.

A single 32-byte global seed shared by all users may fit the byte target but creates one fixed matrix for all users, allowing matrix-specific offline preprocessing and cross-user amortization. A per-user seed avoids global reuse but still leaves a fixed public A per key (Model A). A fresh per-puzzle seed released atomically with x is the Model B design candidate; whether the chosen TLP/SRE protocol achieves that timing property is open.
