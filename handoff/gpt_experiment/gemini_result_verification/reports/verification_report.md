# Independent verification report

## Scope

Gemini's supplied report, runner, and raw JSON were read without modification.
This verifier separately reimplements pair sorting, carry pairing, pair
interaction, lone-particle transition, pruning, and exact multiplicity output.

## Correctness checks

The canonical input count is correct. With `n=2N(Q+1)` single-particle states,
unordered pairs with replacement are `n(n+1)/2`: 528, 1176, 2080, and 4656
for the supplied configurations. Gemini's ordered count `n^2` is also correct.

Non-empty filtering is correct. The verifier independently reproduces
non-empty counts 224, 102, 596, 990, 970, and 2440, with distinct non-empty
output counts 18, 3, 46, 70, 52, and 131. Per-output preimage counts are in
`data/verification_results.json`.

## Random guessing analysis

Let `M` be the canonical input count and `k_y` the valid preimage count for
challenge output `y`.

With replacement, fixed `y` has geometric expected work `M/k_y`. If the
challenge is sampled by choosing a uniformly random non-empty input, the
aggregate expected work is `M*|Y_NE|/|X_NE|`. Gemini's formula is correct for
that distribution, and the seeded measurements reproduce it within sampling
variation.

A uniformly random permutation without replacement has fixed-target expected
first-hit rank `(M+1)/(k_y+1)`, not `M/k_y`. Averaged over Gemini's challenge
distribution, the verifier obtains 31.80, 15.11, 66.26, 102.81, 91.36, and
186.80 for the six configurations. Gemini's fixed-order exhaustive means are
205.07, 264.33, 269.51, 473.58, 726.02, and 1306.68.

Thus Gemini's random-with-replacement mean being below its fixed-order mean is
numerically true, but it does not show random guessing beats optimal exhaustive
search. It shows that the selected fixed candidate ordering is not optimized
for the challenge distribution. Precomputation is a separate model: building
a full table costs one forward evaluation per canonical input plus storage;
afterward lookup is effectively constant-time.

## Ancestry experiment

The independent ancestry implementation reproduces zero intra-run final-state
collisions in all three 500-sample configurations. This establishes only that
no collision was observed. It does not prove collisions cannot occur. Under a
simple iid event-rate interpretation, zero events in 500 trials gives an
approximate 95% upper bound of 0.6% on the per-trial event rate; this depends
on the sampling model and does not apply universally.

## Scaling assessment

For the finite sweep, increasing `N` and `Q` increases the domain and generally
increases mean non-empty preimage multiplicity. Increasing `T` from 2 to 3 at
`(N,Q)=(2,7)` reduces distinct non-empty outputs from 18 to 3. This supports
Gemini's qualitative direction, but does not establish an asymptotic law.

## Overall assessment

Gemini's filtering, canonical counts, output grouping, and seeded random
measurements are reproducible. The ancestry result is a finite-sample
observation, not a proof of ancestry uniqueness. The verified data show
substantial many-to-one collapse in the tested range, but this audit does not
establish a formal large-parameter inversion bound.
