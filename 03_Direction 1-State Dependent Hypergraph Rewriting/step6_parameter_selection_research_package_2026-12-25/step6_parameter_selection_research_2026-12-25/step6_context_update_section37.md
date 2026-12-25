## 37. Step 6 — Initial Parameter-Selection Screen (2026-12-25)

Step 6 is **IN PROGRESS**. No final parameter set is justified yet.

Frozen L1 candidate:

```text
F_A(x) = -A G^-1(x) mod q
q = 2^ell
k = n*ell
A in Z_q^(n x k)
ell >= 2
```

### Exact cost accounting

- `A` has `n*k` coefficients of `ell` bits each, hence exactly `n*k*ell = k^2` raw bits, or `k^2/8` bytes.
- The state has `k` input bits and `k` output bits.
- One iteration computes `n*k` selected coefficient additions modulo `q`; a bit-operation proxy is `Theta(n*k*ell)=Theta(k^2)`.
- Total straightforward work is `Theta(T*k^2)`. This is a scaling estimate, not a wall-clock benchmark.

### Generic width yardstick

For generic quantum preimage search, the Grover yardstick is `2^(k/2)`. Thus k=256,384,512 correspond to about 128,192,256 bits respectively. This does not establish one-wayness or endpoint sequentiality. Generic collision search has a different yardstick (roughly `2^(k/3)` in the black-box model), so collision-sensitive applications may need wider outputs.

### Binary kernel code scaling

For `A0=A mod 2`, assuming full row rank, `ker(A0)` is a binary `[k,k-n]` code with rate `1-1/ell`. Its GV relative distance estimate solves `H2(delta)=1/ell`.

| ell | q | kernel rate | GV delta | estimated weight/n |
|---:|---:|---:|---:|---:|
| 2 | 4 | 0.500 | 0.11003 | 0.22006 |
| 3 | 8 | 0.667 | 0.06149 | 0.18447 |
| 4 | 16 | 0.750 | 0.04169 | 0.16677 |
| 6 | 64 | 0.833 | 0.02462 | 0.14774 |
| 8 | 256 | 0.875 | 0.01713 | 0.13703 |
| 16 | 65536 | 0.938 | 0.00733 | 0.11723 |
| 32 | 4294967296 | 0.969 | 0.00321 | 0.10286 |

The directional-rank identities and mod-4 MQ experiments from Step 4 were specific to ell=2; do not extrapolate their exact finite-instance results to larger ell.

### Low-weight direction search screen

For ell=2, the kernel code has length `N=k` and rate 1/2. A 2025 quantum full-distance ISD paper gives an asymptotic exponent estimate of `2^(0.058326*N)` for that codeword-search family. If used only as a rough screening estimate for low-weight kernel-vector discovery, a 128-bit exponent requires approximately:

```text
ell=2, q=4, n=1098, k=2196
explicit A storage = 602,802 bytes (~0.575 MiB)
per-round selected coefficient additions = 1,205,208
per-round bit-operation proxy = k^2 = 4,822,416
```

This is **not** an endpoint break, a lower bound, or a final security requirement. It only screens the cost of finding low-weight code directions. The exponent is asymptotic and the exact `d0` / `d1` problems, finite sizes, and applicability must be checked. 2026 progressive sieving-ISD results may change concrete codeword-search estimates and need a dedicated audit.

### Initial parameter families

- Baseline width family: `k=256` with `(n,ell,q)=(128,2,4),(64,4,16),(32,8,256)`. Raw `A` is 8 KiB. This is only a baseline; for ell=2 the low-weight ISD screen is about 14.93 exponent bits.
- Conservative direction-finding screen: `(n,ell,q,k)=(1098,2,4,2196)`. Use as a benchmark point, not as a secure deployment choice.
- Higher target screens: see `step6_directional_ISD_screen.csv` for rough 192/256-bit exponent dimensions.

### Matrix distribution and preprocessing

Uniform explicit `A` matches the random-matrix game but costs `k^2/8` bytes. Seed-expanding `A` with a PQ-secure XOF saves representation size but changes uniformity to computational pseudorandomness and requires a quantum PRG/XOF hybrid. A public seed still reveals a fixed `A`; if released before fresh `x`, Model A preprocessing applies. Releasing a fresh independent seed with the challenge may support Model B, subject to the complete TLP/SRE transcript and multi-instance proof.

### T selection

T is a deployment-delay knob, not a substitute for choosing n/ell. Earlier `T=k^2` is a research scaling point only. Benchmark at several T values and choose the deployment T only after measuring the full implementation. Work scales as `Theta(T*k^2)` under the straightforward implementation.

### Ed25519 target

The aspirational 32-byte seed / 32-byte public key / 64-byte signature remains frozen. These sizes do not follow from parameter selection. A 32-byte seed can encode a pseudorandom matrix description, but the signature, proof, nonce, global parameters and metadata must all be counted. RFC 8032 specifies Ed25519 sizes; ML-DSA-44 uses 1,312-byte public keys and 2,420-byte signatures, while SLH-DSA-SHA2-128s uses a 32-byte public key but a 7,856-byte signature.

### Status and next actions

**Completed:** storage/work formulas, generic quantum width yardstick, GV kernel-code scaling, ell=2 low-weight ISD screening, initial candidate families, fixed-A vs fresh-A distribution analysis.

**Open:** concrete finite-size decoding estimates for d0/d1; 2026 progressive-sieving applicability; ell>2 low-bit projection attacks; complete MQ inversion cost; multi-instance quantum effects; finite-gate estimates; T latency; PRG hybrid; complete TLP/signature sizes and benchmarks.

**Recommendation:** retain ell=2 as the primary experimentally grounded branch; keep k=256 as a small baseline and k≈2196 as a conservative low-weight-direction benchmark. Neither is presently a “secure parameter set.”


### Papercraft comparison (new parameter constraint)

Papercraft (2025) is a useful implemented exact-binariness lattice-VDF benchmark, not a direct parameter source for our scalar map. It reports >6 minutes evaluation, ~7 seconds verification, ~4 hours proving and 15.38 MB communication for one configuration. It uses a cyclotomic-ring construction and a prime modulus around 2^62 selected for ring-switching/challenge-set requirements. Our current map uses integer `q=2^ell`; these are not interchangeable without a proof. Step 7 must check compiler compatibility before Step 6 can be finalized.

### Seed lengths

For a generic quantum brute-force seed-search target of lambda bits, a simple seed-length yardstick is `2*lambda` bits (32/48/64 bytes for 128/192/256). This is only the compact matrix description; the complete public key, proof and signature sizes still need accounting. A shared global seed means shared fixed A and matrix-specific preprocessing; per-user seed still gives Model A; a fresh seed released with x is the candidate Model B timing rule.
