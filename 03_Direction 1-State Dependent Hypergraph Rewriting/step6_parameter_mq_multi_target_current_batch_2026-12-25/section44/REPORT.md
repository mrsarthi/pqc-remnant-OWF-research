# Step 6 — Section 44: Affine-Subspace Grover Inversion and Multi-Target Grouping

**Date:** 2026-12-25  
**Status:** Exact attack construction + parameter correction + conditional MQ-literature screen  
**Scope:** One-step inversion of `F_A` for a known output in the image, and many-target behavior under a fixed `A`. This is not a fast-forwarding attack on `F_A^T`.

## 1. Exact affine-subspace inversion algorithm

We have

`F_A(x) = -A G^{-1}(x) mod 2^ell`,

with `k=n*ell` binary input bits. Write `b=G^{-1}(x)` and let `A0=A mod 2`. To invert a known output `y` that lies in the image, solve the necessary low-bit system

`A0 b = (-y mod 2)` over `F_2`.

Assume `rank(A0)=n`. Find one solution `b0` and a basis matrix `V` for `ker(A0)`. Every low-bit-compatible candidate is uniquely

`b=b0+Vz`, `z in F_2^(k-n)`.

Define the predicate

`P_y(z) = [ -A(b0+Vz) = y mod 2^ell ]`.

Because `y` is an output of `F_A`, this predicate has at least one solution. Grover/amplitude amplification over `2^(k-n)` candidates therefore gives a valid one-step inverter with worst-case-one-solution query/gate scaling

`O(2^((k-n)/2) * poly(k,ell))`.

This is a concrete upper bound on the cost of **one-step inversion**, not a lower bound and not a way to compute `F_A^T(x)` in sublinear depth. Repeating it backward for T steps still costs at least T sequential inversion stages under the straightforward algorithm.

For general `ell`, the residual search dimension is

`k-n = n(ell-1)`.

Hence the generic Grover exponent is

`n(ell-1)/2 = (k-n)/2`.

This algorithm needs no semi-regularity assumption. It only requires reversible evaluation of the public modular map and a target known to be in its image.

## 2. Special case `ell=2`: a square Boolean MQ system

For `ell=2`, `k=2n` and `z` has n bits. After solving the low-bit linear equations, the high-bit constraints are exactly n Boolean quadratic equations in n variables.

Thus the unconditional Grover attack is

`O(2^(n/2) * poly(n))`,

not `O(2^(k/2))`.

This corrects the earlier Step 6 generic-Grover screen. In particular, the previously used small baseline `n=128, ell=2, k=256` has a one-step inversion search exponent of 64 bits, not 128 bits.

## 3. Stronger quantum MQ algorithm: conditional only

Faugere, Horan, Kahrobaei, Kaplan, Kashefi and Perret (ePrint 2017/1236) give a quantum BooleanSolve algorithm for square systems. Their Las Vegas variant has expected gate complexity `O(2^((0.462+epsilon)n))` when the system is `0.17`-strong semi-regular; their deterministic variant has exponent `0.47` under a weaker `0.13`-strong condition.

The relevant condition is not simply “the system is random” or “one Macaulay block has full rank”. It bounds, for the chosen specialization size, both the solution set and the number of assignments whose specialized systems have witness degree above the prescribed threshold.

Our systems are structured: their quadratic forms arise by restricting diagonal bilinear forms from the rows of `A0` to `ker(A0)`. We have not proved that this family satisfies the 0.17-strong semi-regular condition. Earlier finite Macaulay tests are not sufficient to establish it.

Therefore:

- `2^(n/2)` Grover: **valid generic algorithmic upper bound**.
- `2^(0.462n)` MQ algorithm: **conditional attack estimate only**, pending proof or strong finite/asymptotic evidence for the required condition.

## 4. Corrected parameter screens

| `ell` | `n` | `k=n*ell` | residual bits `k-n` | Grover exponent |
|---:|---:|---:|---:|---:|
| 2 | 128 | 256 | 128 | 64 |
| 2 | 1133 | 2266 | 1133 | 566.5 |
| 3 | 890 | 2670 | 1780 | 890 |
| 4 | 797 | 3188 | 2391 | 1195.5 |
| 6 | 712 | 4272 | 3560 | 1780 |
| 8 | 670 | 5360 | 4690 | 2345 |

The later rows are the previous 128-bit *direction-discovery* screening sizes. Their one-step inversion Grover costs are much larger than 128 bits. This does not validate those parameter sets: the direction-discovery ISD estimate is only an auxiliary subproblem cost, and the connection to a full inversion algorithm remains unresolved.

A 128-bit Grover-only one-step inversion screen requires

`n(ell-1) >= 256`.

| `ell` | Minimum `n` | `k` | Explicit `A` storage (`k^2` bits) |
|---:|---:|---:|---:|
| 2 | 256 | 512 | 32 KiB |
| 3 | 128 | 384 | 18 KiB |
| 4 | 86 | 344 | 14.44 KiB |
| 6 | 52 | 312 | 11.88 KiB |
| 8 | 37 | 296 | 10.70 KiB |

For `ell=2`, the conditional `0.462n` MQ estimate reaches 128 bits at `n=278` (strict ceiling of `128/0.462`), `k=556`, explicit `A` storage about 37.7 KiB. This number must not be used as a parameter recommendation unless strong semi-regularity is established for our structured family.

## 5. Many targets under one fixed A

Let the known targets be `y^(1),...,y^(M)`, and let `y0^(j)` be their low-bit syndromes.

### Different low-bit syndromes

If the `y0^(j)` are all different, their affine candidate spaces

`B_j={b:A0 b=y0^(j)}`

are disjoint, each with size `2^(k-n)`. The union has size `M*2^(k-n)`. If each target has one known preimage, there are M marked points; the marked fraction remains `2^(-(k-n))`. A Grover search for **any one** target preimage over the indexed union therefore still costs `O(2^((k-n)/2))`; there is no automatic `sqrt(M)` improvement.

### Same low-bit syndrome

If M distinct targets share exactly the same `y0`, they share one affine candidate space of size `2^(k-n)`. Their distinct high-bit targets define disjoint marked preimage sets. If each has at least one preimage, the union has at least M marked candidates, and Grover can find a preimage for **any one of those M targets** in

`O(2^((k-n)/2)/sqrt(M))`

queries (until the search becomes constant-time). This is a genuine multi-target gain, but it only applies inside a shared low-bit class, and it finds one target preimage, not all M preimages.

### Random target collisions

For independently uniform `y0` values in `F_2^n`, the expected number of equal pairs is

`M(M-1)/2^(n+1)`.

For polynomial M and cryptographic n this is negligible. Thus a polynomial number of random targets will almost certainly occupy different low-bit classes; the special same-`y0` gain is not normally available unless the protocol/adversary can arrange it.

This is an inversion-only analysis. It does not produce an endpoint fast-forwarding strategy, and it does not show a batch algorithm for recovering all targets.

## 6. Literature scope

The 2017 `0.462n` square Boolean-MQ algorithm is the relevant conditional attack. The 2019 Schwabe–Westerbaan paper gives practical Grover circuits for Boolean MQ, supporting the generic Grover baseline. More recent quantum-advantage MQ papers focus on specially designed **underdetermined** distributions (`m<n`); our residual system for `ell=2` is square (`m=n`), so those results do not directly apply. Recent F4 improvements are classical algebraic-solving advances and do not establish a stronger quantum exponent for our family.

## 7. Security implications and corrections

1. Earlier statements that treated generic inversion as a `2^(k/2)` Grover search were too optimistic about security. The correct generic upper bound is `2^((k-n)/2)` after solving the public low-bit linear system.
2. This correction materially lowers the one-step inversion work factor, especially at `ell=2`.
3. It does not by itself defeat endpoint sequentiality: a known endpoint can be inverted one step at a time, but this is still T sequential inversions and is not an `o(T)` forward endpoint algorithm.
4. For sequentiality, one-step inversion cost and forward endpoint computation are separate metrics. Parameter selection must report both.
5. No parameters are frozen. `ell=2,n=128` is rejected as a 128-bit one-step-inversion baseline; it offers only a 64-bit generic Grover screen.

## 8. Status

- Affine-subspace reduction after the mod-2 linear system: **PROVEN**.
- One-step Grover inverter `O(2^((k-n)/2))`: **PROVEN algorithmic upper bound** for outputs in the image.
- Square MQ form when `ell=2`: **PROVEN**.
- `0.462n` MQ attack on our family: **UNRESOLVED / CONDITIONAL** on 0.17-strong semi-regularity.
- Multi-target same-`y0` Grover gain: **PROVEN generic search bound** under distinct target/preimage assumptions.
- Random polynomial-many targets share `y0`: **NEGLIGIBLE** by birthday bound.
- Any `o(T)` endpoint fast-forwarding consequence: **NOT ESTABLISHED**.

## 9. Next Step 6 work

The next high-value task is to test the strong semi-regularity conditions for this structured MQ family (not merely the rank of one Macaulay block), and independently to characterize the low-bit-group distribution for the actual puzzle/challenge model. We must then combine the inversion cost with the direction-discovery and MQ-elimination stages without adding exponents unless the stages are actually sequentially required.
