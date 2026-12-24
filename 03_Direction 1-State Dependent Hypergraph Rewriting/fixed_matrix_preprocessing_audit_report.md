# Fixed-Matrix Preprocessing Audit — First Pilot

**Status:** exploratory attack audit; no security proof.

## 1. Function family and coordinate conversion

Let `p = 2`, `q = 2^ell`, `m = n*ell`, and let `g = G^{-1}` be the unique bit-decomposition map from `Z_q^n` to `{0,1}^m`. For uniform `A` in `Z_q^(n x m)`, define

`F_A(x) = -A*g(x) mod q`.

The TLP presentation is `H_B(u) = g(B*u)`. Set `B = -A`. Then

`H_{-A}(g(x)) = g(F_A(x))`,

and by induction

`H_{-A}^T(g(x)) = g(F_A^T(x))`.

When `q = 2^ell`, `g` is a bijection, so uniform `x` and uniform bitstring `u=g(x)` correspond exactly. Since `-A` is uniform whenever `A` is uniform, the two iteration families are distributionally equivalent on the required input space. This resolves the formula orientation for this parameter setting; it does **not** establish sequentiality.

## 2. Required two-stage attacker game

For security parameter `lambda`, delay `T`, and a polynomial number `N` of uses:

1. Sample one public matrix `A` uniformly and keep it fixed.
2. Before any challenge arrives, the attacker runs preprocessing `P(A,T,N)` and retains advice `z`.
3. The preprocessing may use polynomial total work and polynomial storage in `(lambda,T,N)`; its depth is not charged to the post-challenge delay. This explicitly models A-dependent work done in advance.
4. After preprocessing is complete, sample fresh independent uniform challenges `x_1,...,x_N`.
5. The online attacker receives `A,z` and the challenges, and outputs `y_1,...,y_N`.
6. It wins on challenge `i` exactly when `y_i = F_A^T(x_i)`. It is **not** required to output a binary trace or proof.

The target assumption is that every polynomial-resource preprocessing/online adversary whose online circuit depth is `o(T)` has negligible probability of solving any of the polynomially many fresh challenges.

For the quantum version, preprocessing may output a polynomial-qubit advice state depending on `A`; the online stage is a polynomial-size quantum circuit, and depth counts quantum gate layers after the challenge arrives. The same fresh-challenge and online-depth condition applies.

This is stronger and more specific than simply measuring the depth of one circuit that receives `(A,x)` together: it separates work completed before `x` is known from the delay after `x` arrives.

## 3. First fixed-A attack tested: basis-trajectory recombination

**Preprocessing:** For fixed `A`, compute and store the full `T`-step trajectory from each of the `m` digit-basis inputs `2^j e_i`.

**Online:** Decompose the fresh `x` into its `m` bits `c_k` and guess the output as the linear combination of stored outputs:

`y_hat = sum_k c_k * F_A^T(2^j e_i) mod q`.

This has low online depth (parallel additions), while preprocessing costs `m` independent `T`-step trajectories. For `T=1`, it is exact because the first map is linear in the bits. For `T>=2`, binary decomposition after the matrix multiplication introduces nonlinearity.

### Toy results

Parameters: `q=8`, `ell=3`, `m=3n`; `T in {1,2,4,8}`. For `n<=4`, all inputs were enumerated for 10 random matrices. For `n=5,6`, 4,000 fresh inputs were sampled for each of 8 random matrices (32,000 samples per `T`).

| n | m | T | output matches | exact-binary combined traces | weight<=1 input fraction |
|---:|---:|---:|---:|---:|---:|
| 5 | 15 | 2 | 13/32,000 (0.000406) | 13/32,000 | 0.000488 |
| 5 | 15 | 4 | 16/32,000 (0.000500) | 15/32,000 | 0.000488 |
| 5 | 15 | 8 | 11/32,000 (0.000344) | 10/32,000 | 0.000488 |
| 6 | 18 | 2 | 5/32,000 (0.000156) | 5/32,000 | 0.0000725 |
| 6 | 18 | 4 | 3/32,000 (0.000094) | 3/32,000 | 0.0000725 |
| 6 | 18 | 8 | 4/32,000 (0.000125) | 4/32,000 | 0.0000725 |

The success rates are very small and close to the low-Hamming-weight cases where recombination is naturally valid. The few output matches without an exact-binary combined trace are possible output collisions. Samples are far too small to establish an asymptotic bound.

For the exact-binary trace event after the first recombination step, if the challenge has Hamming weight `w`, the probability over random `A` that all `m` coordinates remain binary is

`((w+1)/2^w)^m`.

Averaging over uniform `m`-bit challenges gives

`2^(-m) * sum_{w=0}^m binom(m,w) * ((w+1)/2^w)^m`.

This is a bound for this particular recombined-trace attack, **not** for arbitrary output-only attacks.

## 4. Second diagnostic: exact Boolean ANF degree

For small dimensions, the truth table of the TLP-coordinate map `H_A^T` was computed and each output bit's algebraic normal form over `GF(2)` was recovered by a Möbius transform. Across 8 random matrices per setting:

- `m=6`: mean maximum output degree rose from 3.13 at `T=1` to 5.25 at `T=2`, reaching 6 by `T=8`.
- `m=9`: degree was 8.75 at `T=2` and 9 by `T=4`.
- `m=12`: degree was 11.38 at `T=2` and 12 by `T=4`.

The ANFs also became dense. This weakens the simplest low-degree polynomial-precomputation idea in these toy instances, but does not rule out other representations or give a lower bound.

## 5. Verdict and limits

- **Formula relationship:** established for `q=2^ell` and the stated dimensions through an exact coordinate change.
- **Published fixed-A relaxed-witness attack:** does not directly satisfy exact binariness.
- **Our direct basis-recombination output guess:** no useful success rate observed at toy dimensions beyond low-weight/collision cases; not a break.
- **Low-degree ANF shortcut:** no promising low-degree structure observed at these toy dimensions; exploratory only.
- **Preprocessing-resistant output-only sequentiality:** unresolved.
- **Quantum preprocessing/online security:** not tested here and remains conjectural.

## 6. Next attack

Move beyond singleton basis paths: test pairwise and higher-order precomputation / finite-difference decompositions, and look for a compact representation of `H_A^T` that predicts the final output without reconstructing a binary trace. Separately, formalize the quantum advice version of the same game.

## References

- Lai–Malavolta, *Lattice-Based Timed Cryptography*, ePrint 2024/540: https://eprint.iacr.org/2024/540
- Agrawal–Malavolta–Zhang, *Time-Lock Puzzles from Lattices*, ePrint 2025/047: https://eprint.iacr.org/2025/047
- Kuriyama–Lai–Osadnik–Tucci, *SALSAA*, ePrint 2025/2124 (2026 version): https://eprint.iacr.org/2025/2124
