# Stage 9F — Controlled output noise

Status: initial implementation complete.

The branching dynamics remain unchanged. For each exact compact observation
`z=G(S_T(x))`, the public noisy output is `y=z+e mod q`. Bounded noise uses
independent integers `e_i in [-B,B]`; centered modular verification accepts a
candidate exactly when every coordinate distance is at most B. A rounded
Gaussian example records public sigma and is not treated as unbounded without
verification semantics.

The tested outputs are survivor count, position sum, velocity sum, orientation
counts, modular population vector, and polynomial moments. Small exact attacks
enumerate initial position/orientation states and return any candidate in the
public approximate-preimage region. A generic noisy linear comparison is
reported as a known noisy linear structure, not as LWE.

Run `python -m mobius_crypto_experiment.branching_noise_cli`. Results are in
`data/branching_noise.json`. Noise-induced multiplicity is an information
property; success of an approximate-preimage attack is measured separately from
original-state recovery.

## Initial result

At `N=4,T=4`, 50 trials were run for every listed compact output and bounded
noise bounds `B=0,1,4`. The exhaustive any-approximate-preimage attack
succeeded with probability `1.0` in every case. Original-state recovery was
`0.0` in all cases. The mean number of valid candidate inputs was 64, the
complete small input space, for the tested output encodings. The outputs are
therefore highly lossy; noise did not create difficulty in this test.

This is a small-instance result only and provides no evidence that a larger
distribution-sensitive output would be hard to approximate-invert.
