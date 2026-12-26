# Step 6 — 128-bit Security Gate

Date: 2026-12-26

## Conclusion

The 128-bit screening gate is passed by a conservative research candidate

- ell = 2
- n = 320
- k = n*ell = 640
- q = 4

This is NOT a proof of 128-bit security. It is a parameter-screening result against the concrete attack families currently established in the research record.

## Why n=256 fails

For ell=2, after solving the low-bit linear system, the exact preimage problem becomes a square Boolean quadratic system in n variables.

Generic Grover inversion: 2^(n/2).

At n=256: 2^128.

However, Faugere et al. give a Las-Vegas quantum MQ solver with average cost O(2^(0.462 n)) under a natural algebraic assumption. At n=256 this is about 2^118.27, so n=256 fails a conservative 128-bit screen.

## Minimum screened dimension

Thresholds:

- Grover >= 128 bits requires n >= 256.
- 0.462*n >= 128 requires n >= ceil(128/0.462) = 278.

Thus n=278 is the mathematical minimum to clear the known 0.462 exponent under its assumption.

## Recommended research candidate

n=320 is selected for the next stage because it gives margin:

- Grover: 160 bits.
- Faugere 0.462 exponent: 147.84 bits.
- 2026 Li-Wang-Pan quantum ISD direction-discovery screen: about 37.03 bits for a code of length k=640, but this is NOT an end-to-end inversion attack and therefore is not treated as a 37-bit break.
- Explicit A storage: k^2 bits = 51,200 bytes = 50 KiB.
- A 32-byte seed can still be an aspirational compact public representation, but seed-expansion security must be handled later.

## Candidate comparison

| n | k | Grover bits | MQ 0.462 bits | A size |
|---:|---:|---:|---:|---:|
| 256 | 512 | 128.00 | 118.27 | 32.0 KiB |
| 278 | 556 | 139.00 | 128.44 | 37.74 KiB |
| 288 | 576 | 144.00 | 133.06 | 40.50 KiB |
| 304 | 608 | 152.00 | 140.45 | 45.13 KiB |
| 320 | 640 | 160.00 | 147.84 | 50.00 KiB |

## Other attack families

### ISD / low-weight kernel directions

For ell=2, the binary kernel code has length k=2n and rate 1/2. The latest screened quantum ISD exponent used in this research is approximately 0.057866 per code length in its best published asymptotic result. At k=640 this is only about 37.03 bits.

This does NOT constitute a 37-bit inversion attack. The kernel direction finding attack is a subroutine discovered in Step 4. We have not obtained a full inversion or endpoint algorithm from a low-weight direction alone. The resulting directional-rank elimination remained exponential and did not produce an end-to-end o(T) attack.

### Under-determined quantum MQ algorithms

For ell>=3, the first higher-bit layer becomes underdetermined (n equations in n(ell-1) variables) and modern work by Briaud et al. gives expected polynomial-time quantum algorithms for certain underdetermined polynomial distributions satisfying shift-invariance and 2-wise independence. Our earlier distribution audit showed that the first quadratic layer has related properties, but a full inversion theorem does not follow because the complete multi-bit inverse system is not the same as a single underdetermined layer and target/polynomial correlations must be handled.

For this reason ell=2 is the cleaner conservative candidate for the 128-bit gate.

### Fixed-A preprocessing / reverse graph

Step 4 found no polynomial-resource preprocessing algorithm giving o(T) endpoint depth. This remains an assumption/evidence boundary rather than a proof of sequentiality.

### Sequential endpoint security

128-bit one-step/preimage screening is separate from sequentiality. The endpoint claim still relies on the exact-binary SIS-Sequentiality / offline-preprocessing sequentiality assumption established in Step 5.

## 128-bit gate decision

PASS FOR RESEARCH CANDIDATE:

    (n, ell, k, q) = (320, 2, 640, 4)

Security status:

- 128-bit concrete attack screen: PASS, with margin against the known generic and conditional MQ attacks.
- Standard-assumption proof: NO.
- Exact-binary sequentiality: ASSUMED / conditionally reduced as in Step 5.
- Final parameter freeze: NOT YET.

The candidate is intentionally conservative. Step 7 can begin using this as the working parameter set, while Step 8/9 can revisit dimensions if implementation or signature-size constraints make it necessary.
