# Step 6 — Sections 43–45: Multi-target structure, one-step inversion, and residual MQ degree

**Date:** 2026-12-25  
**Status:** New algebraic results + finite experiments + corrected attack screens  
**Scope:** Fixed-public-`A` multiple-target behavior, exact one-step inversion cost, the degree profile of the residual inverse system for general `ell`, and finite tests related to the quantum square-MQ strong-semi-regularity condition. This work does **not** establish an `o(T)` endpoint attack and does **not** freeze parameters.

## Executive result

Three findings materially change Step 6:

1. **A linear change of section cannot make the fixed-`A` MQ equations target-independent in general.** For connected binary column matroid of `A0`, every linear right inverse leaves at least `n-1` independent low-bit target directions in the reduced MQ linear coefficients.
2. **A one-step inverse can first solve the low-bit linear system and then Grover-search only `k-n` bits.** Its generic algorithmic upper bound is `O(2^((k-n)/2) poly(k,ell))`; at `ell=2`, `n=128`, this is a 64-bit exponent, not 128 bits.
3. **The residual inverse equations change algebraic class with `ell`.** For output bit `r`, their Boolean ANF degree is at most `min(d,2^r)`, where `d=k-n=n(ell-1)`. `ell=2` is a square quadratic MQ system; `ell>=3` produces a square mixed-degree system containing quartic, octic, and higher equations. The familiar `2^(0.462n)` square-MQ estimate therefore cannot be copied to `ell>2`.

The small-instance diagnostics found that the structured `ell=2` MQ family looks close to random planted-MQ controls on the tested semi-regularity diagnostics, but the evidence is far too small to establish the asymptotic condition.

---

## 0. Joint puncturing instances are correlated, not independent DOOM targets

For `A0` full row rank, let `H_j` be the matrix obtained by deleting column `j`, and let `a_j` be the deleted column. The exact identities are

`d0 = 1 + min_j mu(H_j,a_j)` and `d1 = min_j mu(H_j,A0*1)`,

where `mu(H,s)` is the minimum Hamming weight of a solution to `H z=s`.

The `k` punctured instances are not independent:

- A minimum codeword `c*` of weight `d0` is a witness for every puncture `j` in its support, so it solves at least `d0` of the punctured equations.
- A minimum representative `e*` of the all-one coset with weight `d1` is a witness for every puncture where `e*_j=0`, so it solves at least `k-d1` punctured equations.

For a uniformly random coordinate, the corresponding witness hit probabilities are `d0/k` and `(k-d1)/k`. Using the random-code GV approximation at rate `1-1/ell`, these are approximately `delta_ell` and `1-delta_ell`. The `k` systems must therefore be treated as repeated views of one minimum-codeword or coset-leader problem, not as `k` independent syndrome-decoding targets. A direct DOOM `sqrt(k)` factor is not justified because the puncturings have different parity-check matrices. A more general joint solver remains open.

The identities and witness overlap were exhaustively audited over 234,577 full-row-rank small matrices (`n=1,k=3`; `n=2,k=4`; `n=3,k=6`), with no mismatches. This supports the implementation; the identities themselves are algebraic. The detailed proof, raw finite data, and fixed-coordinate coverage screen are in `section41/`.

## 1. Section 43 — Section-independent target-variation rank

Let `A0` be full-row-rank `n x k` over `F2`, let `V` be a basis matrix of `ker(A0)`, and let `R` be a linear right inverse (`A0 R = I`). In the mod-4 preimage reduction, the target-dependent linear correction has the form

`L_R(y0) = (V^T P_i R y0)_i`,

where `P_i` are alternating polar matrices of the quadratic forms.

Define

`W = {u : V^T P_i u = 0 for all i}`.

The exact characterization is:

> `W` consists precisely of indicator vectors of unions of connected components of the binary column matroid represented by `A0`; therefore `dim(W)` equals the number of connected components.

For every linear right inverse,

`rank(L_R) >= n - rank(A0(W))`.

If the column matroid is connected, then `W = span{1}`, so `rank(A0(W)) <= 1` and

`rank(L_R) >= n-1`.

This is a **PROVEN** obstruction to removing target-dependent linear terms by choosing a different *linear* section. It says a connected `A0` cannot make all target MQ systems share an identical polynomial modulo constants through one common linear coordinate section.

A random-matrix union bound in the `k=2n` family gives an upper bound on the probability of a disconnected matroid, conditioned on full row rank. Selected bounds: `n=12: 2.37e-2`, `n=20: 1.526e-4`, `n=32: 5.96e-8`, `n=64: 2.78e-17`. These are rigorous union bounds under the stated uniform-matrix model, not estimates of the true probabilities. Finite Monte Carlo samples were consistent with high connectivity as `n` grows.

**Limit:** this does not exclude nonlinear target-dependent sections, a solver that jointly processes many related MQ systems, or amortization of target-independent Macaulay setup.

## 2. Section 44 — Correct generic one-step inversion bound

Write `b=G^{-1}(x)` and let `A0 = A mod 2`. To invert an output `y` known to lie in the image, first solve

`A0 b = -y mod 2`.

If `rank(A0)=n`, all solutions are

`b = b0 + V z`, `z in F2^(k-n)`.

Checking the full modular equation gives a predicate with at least one solution because `y` is in the image. Grover search therefore gives

`O(2^((k-n)/2) poly(k,ell)) = O(2^(n(ell-1)/2) poly(k,ell))`.

This is an algorithmic **upper bound** for one-step inversion, not a lower bound and not a fast-forwarding algorithm.

For `ell=2`, the residual system is `n` Boolean quadratic equations in `n` variables. Thus, at `n=128,k=256`, generic Grover inversion has exponent `n/2=64`, not `k/2=128`. The prior 128-bit one-step-inversion interpretation of this baseline is superseded.

The Faugere et al. quantum BooleanSolve result gives expected `O(2^((0.462+epsilon)n))` gates only if the square Boolean MQ system is `0.17`-strong semi-regular; its deterministic `0.47n` exponent has a separate `0.13`-strong condition. The condition must be checked on our structured family. It is not enough to observe a full-rank Macaulay block or to call the equations random-looking.

For `ell>2`, do not reuse the square-quadratic MQ exponent: the complete residual system is not quadratic.

## 3. Section 45 — Exact degree bound for the residual inverse equations

Let `d=k-n=n(ell-1)` be the number of free variables after solving the low-bit linear system. Each row of the modular map is an integer linear form in binary variables:

`S(b) = sum_j a_j b_j`.

The `r`-th bit of `S(b) mod 2^(r+1)` is

`binom(S(b),2^r) mod 2`

by the binomial expansion and Lucas parity identity. Moreover,

`(1+X)^(S(b)) = product_j [1 + b_j((1+X)^(a_j)-1)]`.

The coefficient of `X^(2^r)` can only select at most `2^r` distinct `b_j` factors, because every selected factor contributes at least one power of `X`. Hence the Boolean polynomial degree is at most `2^r`. For the negative map, the two's-complement bit is the positive bit XOR the OR of lower bits; the total lower-bit degree is at most `1+2+...+2^(r-1)=2^r-1`, so the same bound holds.

Affine substitution `b=b0+Vz` cannot increase degree. Therefore the exact general bound is

`deg(output bit r after low-bit elimination) <= min(d,2^r)`.

This is **PROVEN**.

### Exact finite ANF audit

We enumerated all `2^d` residual assignments for five independent small random instances at each setting. Maximum observed degree by bit:

| `ell` | `n` | `d=n(ell-1)` | Highest output bit | Maximum observed degree | Proven upper bound |
|---:|---:|---:|---:|---:|---:|
| 2 | 4 | 4 | 1 | 2 | 2 |
| 3 | 3 | 6 | 2 | 4 | 4 |
| 4 | 3 | 9 | 3 | 8 | 8 |
| 5 | 3 | 12 | 4 | 11 | 12 |
| 6 | 3 | 15 | 5 | 15 | 15 |

The observed high-bit degrees rise rapidly with `ell`. The `ell=3` systems include quartics; `ell=4` includes octics; `ell=5,6` reach degrees 9–15 in these tiny samples.

Thus:
- `ell=2`: square quadratic MQ (`n` equations, `n` variables).
- `ell=3`: square mixed-degree system in `2n` variables, with quartic high-bit constraints.
- `ell=4`: square mixed-degree system in `3n` variables, with degree up to 8.
- General `ell`: square system in `n(ell-1)` variables with bit-layer degree bound `2^r`.

This is a structural distinction, not a claim that high degree automatically means harder inversion. Efficient high-degree or staged solvers may exist.

## 4. Finite strong-semi-regularity diagnostics for `ell=2`

We audited the relevant Faugere et al. condition more directly than the earlier Macaulay rank checks. The diagnostic specializes variables, counts exact Boolean roots in the remaining small variable set, and checks whether an inconsistent specialization has a certificate at the Hilbert-predicted degree.

### Exhaustive `n=20` specialization test

For each of two independent structured systems and two independent planted-random MQ controls, all `2^16=65,536` specializations were enumerated; four variables remained free.

Aggregate:

| Family | Systems | Prefixes | Prefixes needing degree 3 instead of degree 2 | Degree 4+ |
|---|---:|---:|---:|---:|
| Structured reduced systems | 2 | 131,072 | 117 | 0 |
| Planted random MQ controls | 2 | 131,072 | 121 | 0 |

The structured and control rates are close: `0.0008926` vs `0.0009232`. The systems had 6 versus 4 global-solution prefix counts across the two instances.

### Near-optimal `n=30` sampled test

At `gamma=1/6`, close to the paper's `0.17` optimization, 40,000 specializations were sampled for each family across three structured systems and three controls. Both families had four no-degree-2-certificate prefixes, each with three planted-root prefixes and one inconsistent prefix requiring a degree-3 certificate. No degree-4+ failure was observed.

However, the theorem's allowed number of bad prefixes at epsilon zero is approximately `2.72 million` out of `33.55 million` possible prefixes (about 8.1%). The sample is far too small to establish the required global bound, much less its asymptotic validity.

**Conclusion:** finite evidence is compatible with the strong-semi-regularity hypothesis at the tested sizes, but does not prove it. The `2^(0.462n)` estimate remains **CONDITIONAL / UNRESOLVED** for our structured family. Generic Grover `2^(n/2)` remains the dependable one-step algorithmic upper bound.

## 5. Fixed-A low-bit target distribution under repeated iteration

For `ell=2`, `T=1` low-bit output is exactly uniform whenever `A0` has rank `n`: the low bits of the input are uniform in `F2^k`, and the map `b -> A0 b` is a surjective linear map.

For `T>=2`, uniformity is not proved. We performed full state-space enumeration for fixed sampled matrices:

- `n=4..10`: several independent matrices for each size, all `4^n` inputs, `T=1..4`.
- `n=11`: one matrix, all `4^11` inputs, `T=1..4`.
- `n=12`: six matrices, all `4^12` inputs, with most through `T=8`; one extended through `T=64`.
- `n=13`: one matrix, all `4^13` inputs, `T=1..4`.

The mean collision ratio relative to uniform for the six `n=12` matrices was approximately:

| T | Collision ratio |
|---:|---:|
| 1 | 1.00000 |
| 2 | 1.00019 |
| 4 | 1.00069 |
| 8 | 1.00167 |

For the one `n=12` matrix run through `T=64`, the collision ratio was `1.00709` at `T=32` and `1.01455` at `T=64`. The maximum individual low-bit probability was 1.50 times uniform at `T=64`.

A single random-mapping control on the same `4^12` state space had collision ratio `1.00794` at `T=32` versus `1.00709` for the candidate map, and max-point ratios `1.37695` versus `1.34058`. This is a close finite comparison, not a proof of random-map behavior. The random-map run through `T=64` did not complete and is not included as evidence.

**Correction:** an earlier Python diagnostic used `+A G^{-1}` instead of the required `-A G^{-1}`. That run is invalidated and excluded from this package. All included low-bit simulations use the correct negative sign.

## 6. Literature scope: underdetermined MQ algorithms

Recent work on underdetermined MQ systems is relevant as a warning but is not directly transferable to the complete residual system:

- May, Ostuzzi and Ressler's *Just Guess* analyzes underdetermined MQ and turns it into successive one-variable equations; its theorem assumes an underdetermined quadratic system. Our full residual system has the same number of equations and variables, and for `ell>=3` includes degree 4 and above.
- Pseudo-Oil-subspace work targets structures arising in particular multivariate-signature schemes; no mapping of our residual family to that structure has been established.
- Quantum advantage results for special random underdetermined polynomial families require distributional properties such as 2-wise independence and shift invariance; we have not proved those properties for our restricted residual equations.

For `ell>2`, the first nontrivial bit layer is an underdetermined quadratic subsystem when `ell>2`, but higher bit layers still have to be satisfied. A staged attack may be worth studying; the underdetermined-MQ complexity cannot be applied to the full inversion problem just by solving the first layer.

## 7. Security interpretation

- The exact section-rank result limits one form of multi-target amortization; it is not a proof against general batch MQ solving.
- The direct one-step Grover inverter lowers the correct generic inversion exponent after low-bit elimination; this is not an endpoint fast-forward.
- The bit-degree theorem shows that changing `ell` changes the algebraic nature of the inverse problem.
- Finite semi-regularity and low-bit-distribution experiments support hypotheses only at very small dimensions.
- None of these results proves or disproves the fixed-A endpoint sequentiality assumption from Step 5.

## 8. Step 6 status and next work

**Step 6 remains IN PROGRESS. No parameter set is frozen.**

Next work should prioritize:

1. Analyze staged inversion for `ell>=3`: solve bit-1 quadratic constraints, then incorporate higher-degree bit layers; quantify whether any underdetermined-MQ method can reduce the total cost.
2. Expand the `ell=2` semi-regularity audit across more independent matrices and larger `n`, while distinguishing finite tests from the asymptotic condition.
3. Investigate batch solvers for many target-dependent linear variants sharing the same quadratic tensor and target-independent Macaulay blocks.
4. Recompute one-step inversion, low-weight-direction discovery, and matrix-storage screens jointly; do not add exponents unless the attack stages are genuinely sequential.
5. Keep one-step inversion and forward endpoint computation as separate metrics. No observed inversion method so far gives a sublinear-depth algorithm for `F_A^T`.

## 9. Evidence labels

| Claim | Status |
|---|---|
| Matroid-component characterization of the common orthogonal section space | **PROVEN** |
| Section-independent rank bound for every linear right inverse | **PROVEN** |
| One-step Grover inverter after low-bit elimination | **PROVEN algorithmic upper bound** |
| Residual bit-r degree bound `min(d,2^r)` | **PROVEN** |
| Finite degree profile for `ell=2..6` | **EXPERIMENTALLY VERIFIED** |
| `ell=2` structured systems meet 0.17-strong semi-regularity asymptotically | **UNRESOLVED** |
| Repeated low-bit targets are asymptotically uniform for fixed `A` | **UNRESOLVED**; small finite evidence only |
| Joint target MQ solve gives no amortization | **UNRESOLVED** |
| Any of these attacks yields `o(T)` endpoint computation | **NOT ESTABLISHED** |
