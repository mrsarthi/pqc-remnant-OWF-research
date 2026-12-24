# Lattice-based particle movement — go/no-go report

## Executive verdict

**CONDITIONAL: keep the lattice/LWE foundation; do not treat the particle/branching wrapper as a new hardness mechanism.**

The experiment successfully placed particle movement inside an actual q-ary lattice/LWE model. However, the specific additive movement law collapses algebraically. A branch is a different ordering of the same lattice-generator additions, and multiple branches sharing the same secret stack into one ordinary LWE instance. Intermediate additive noise collapses to its sum. Deterministic pruning flags add public constraints/information, but do not create a new hardness assumption.

This does **not** attack real LWE parameters. All parameters here are deliberately tiny and use a bounded small-secret distribution.

## 1. What was constructed

We used

\[
b = A s + e \pmod q,
\]

with public matrix `A`, small secret coordinates, and bounded error. The associated q-ary lattice was

\[
\Lambda_q(A)=\{Az+qk : z\in\mathbb Z^n,\ k\in\mathbb Z^m\}.
\]

An integer lift of `b` is within error `e` of a point in this lattice. Particle movement was represented by adding the public generator columns `A[:,j]` multiplied by secret coefficients `s_j`.

The main sweep used `q=127`, `s_j in {-2,-1,0,1,2}`, `e_i in {-1,0,1}`, `n=2..8`, and `m=2n`.

## 2. Noiseless lattice movement is easy

For zero error, the relation is simply

\[
b=As\pmod q.
\]

For the tested full-rank instances, modular Gaussian elimination recovered the secret for every dimension `n=2..8`.

This is expected: lattice coordinates alone do not create hardness. The noise is the crucial LWE ingredient.

## 3. The noisy case is a toy LWE/BDD problem

We built a q-ary lattice basis from `[A | q I]`, computed column Hermite normal form, reduced the row basis using exact SymPy LLL, and applied Babai nearest-plane decoding.

- Babai/LLL found a lattice point within the error bound in all 7 main-sweep instances (`n=2..8`).
- In 12 independently seeded trials at each `n=3,4,5,6`, it succeeded in 48/48 cases.
- The meet-in-the-middle attack found an any-valid secret in 48/48 of those same trials.

These are demonstrations that the toy parameters are weak, not evidence against properly parameterized LWE. The dimensions and noise are far below cryptographic settings.

At `n=8`, the bounded secret space had `5^8 = 390,625` candidates. For one instance:

- Brute force needed 51,679 checks to find its first valid preimage.
- The meet-in-the-middle implementation found a valid preimage with 5,048 recorded work units in about 0.012 seconds.

The MITM work units count left/right assignments, hash lookups, and full verifications; they are not a formal bit-complexity measure. The result is a toy attack illustration, not a security estimate.

## 4. Branching collapses to one stacked lattice equation

For branch `r`, define

\[
b_r=A_r s+e_r\pmod q.
\]

All branches share the same secret `s`. If all branch outputs are public, simply stack them:

\[
\begin{bmatrix}b_1\\\vdots\\b_R\end{bmatrix}
=
\begin{bmatrix}A_1\\\vdots\\A_R\end{bmatrix}s
+
\begin{bmatrix}e_1\\\vdots\\e_R\end{bmatrix}\pmod q.
\]

This is one ordinary LWE instance with more samples.

For fixed total sample count `m=18`, partitioning the same rows into 1, 2, 3, or 6 branches produced exactly the same stacked instance, preimage set, and MITM work (716 work units). Branch labels did not change the underlying problem.

When extra branches added extra independent rows (3, 6, 12, 24 total samples), the secret search space remained `5^6=15,625`; the measured MITM work stayed roughly 764–770 work units in the one fixed-seed comparison. The longer vectors add more arithmetic per verification, but do not introduce an exponential cost tied to branch count. Extra samples are simply more LWE information.

## 5. Histories are not endpoints

Each branch can add its `n` generator contributions in `n!` different orders. With `n=8` and `R=4`, the model has

\[
(8!)^4 \approx 2.6429\times10^{18}
\]

branch-order histories.

But each branch's endpoint is just `A_r s`, independent of the order of additions. The four-branch output is represented by four endpoints, or equivalently by one stacked matrix-vector product. The huge history count therefore does not translate into a huge state representation or a hard inverse problem.

## 6. Intermediate additive noise collapses

For the additive lattice movement tested here,

\[
x_T=\sum_j A_{:,j}s_j+\sum_t e_t.
\]

The output depends on the accumulated error `e_total = sum_t e_t`, not on which stage received each contribution. We verified exact equality when the same final error vector was split among intermediate stages.

Independent stage noise changes the final error distribution through convolution, but the resulting system still exposes only one aggregate error vector. More stages may increase effective noise width; that is a parameter/distribution change, not automatically a new inversion-hardness mechanism.

This conclusion is specific to additive/linear updates. A genuinely nonlinear state-dependent update could transform intermediate errors differently, but it would need a separate analysis and could introduce other attacks or leakages.

## 7. Pruning flags add constraints, not an established hardness foundation

We tested public deterministic branch-survival flags based on intermediate branch prefixes. In one underdetermined toy instance (`n=6`, `m=2`, `q=31`):

- LWE constraints alone admitted 145 bounded-secret preimages.
- Eight public branch flags reduced this to 3.
- The true generated secret remained among the 3.

Across 8 seeds, the average number of valid preimages changed as follows:

| Public branch flags | Mean preimages before | Mean preimages after |
|---:|---:|---:|
| 2 | 147.0 | 51.0 |
| 4 | 147.0 | 20.375 |
| 8 | 147.0 | 2.25 |
| 12 | 147.0 | 1.25 |

This shows the flags provide additional public constraints and reduce ambiguity. It does **not** demonstrate that finding a valid secret becomes hard. The candidate space remains `5^6=15,625`, and each flag is a cheap deterministic predicate a candidate can be checked against.

We then tested a stronger attack tailored to the construction: **meet-in-the-middle enumerates all LWE-consistent candidates, then checks the branch flags; an early-stop variant stops as soon as it finds any candidate satisfying both.** Across 8 additional seeds per setting, the early-stop MITM found a valid combined preimage in all 32/32 trials:

| Branch flags | Mean remaining preimages | Mean MITM work units | Mean runtime |
|---:|---:|---:|---:|
| 2 | 40.125 | 186.6 | 0.00039 s |
| 4 | 18.25 | 312.1 | 0.00122 s |
| 8 | 2.875 | 922.6 | 0.00540 s |
| 12 | 1.0 | 1,670.4 | 0.01135 s |

The work units count left/right assignments, hash lookups, candidate verifications, and flag evaluations. They are an implementation counter, not a formal complexity measure. Still, the result matters: even when the flags reduce the valid set to roughly one secret, a tailored MITM attack finds an acceptable secret directly in these toy cases. The flags make checking more involved, but do not turn this system into an intractable problem.

## 8. What this says about the proposed architecture

### Demonstrated

- The q-ary lattice representation is mathematically appropriate for the LWE relation.
- Particle movement by adding lattice generators is a valid geometric representation.
- Branches can share one secret while following different generator paths.
- Branch outputs can be checked for global shared-secret consistency.
- Intermediate additive noise can be accumulated exactly.
- Deterministic pruning can impose extra public constraints; a tailored MITM attack still found valid toy preimages in all tested cases.

### Not demonstrated

- Any new hardness assumption beyond LWE.
- A security advantage from adding more branches.
- A security advantage from moving additive noise to intermediate stages.
- A security advantage from deterministic pruning flags; the targeted MITM test defeated the small toy instances.
- A signature construction, compact key format, or practical performance benefit.
- Resistance to state compression, MITM, or quantum attacks at cryptographic parameters.

## 9. Important limitations

1. These are deliberately tiny toy instances, not NIST or production LWE/MLWE parameters.
2. The secret is sampled from `{-2,-1,0,1,2}`; this is a small-secret toy variant.
3. The LLL/Babai successes only show that these small instances are easy.
4. The MITM work units are implementation counters, not a formal asymptotic complexity proof.
5. The pruning predicate is an illustrative deterministic public rule, not a cryptographic hash or secure selector.
6. The experiment is classical; it does not implement a quantum computer or certify post-quantum security.
7. No reduction has been proven for a signature scheme.

## 10. Recommendation

**Do not continue adding branches to this additive lattice-motion model as a route to new hardness.** Its central operations reduce to ordinary LWE samples and accumulated noise.

Preserve the result as a useful negative experiment and as a template for a disciplined LWE-backed construction.

A future construction would need a mathematically essential operation that cannot be eliminated into a stacked linear/LWE instance or a cheap deterministic predicate. Nonlinear or noncommutative state-dependent lattice updates are a possible research question, but merely making them complicated is not enough. Any proposal must define its exact preimage problem and survive algebraic elimination, lattice attacks, MITM, state compression, and quantum analysis.

## Final verdict

**The lattice is a better mathematical foundation than the Möbius geometry, but the tested particle movement is only a repackaging of LWE. The branches, intermediate additive noise, and pruning layer do not add demonstrated hardness.**
