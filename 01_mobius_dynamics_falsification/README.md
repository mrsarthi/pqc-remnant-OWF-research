# Möbius dynamics cryptanalytic laboratory

This is an adversarial research framework, not an encryption scheme. It is designed to kill weak hypotheses with exact experiments and explicit classifications.

## Run

```powershell
python -m mobius_crypto_experiment.cli --N 12 --s1 1 --s2 2 --steps 200 --out data/run.json
```

The command writes JSON and CSV containing parameters, states, collisions, relative trajectory, cycle data, and symbolic metrics. Create `data` first if needed.

## Current conclusions

The integer model is a finite permutation. One-step reversal is exhaustive but easy, and the longitudinal relative motion is the affine recurrence `r(t) = r(0) + t(s1-s2) mod N`. Thus the base dynamics are DEAD as a source of cryptographic hardness. Cycle lengths and side flips add finite-state structure, not one-wayness.

Golden-ratio experiments must use an explicit rational approximation or an explicitly high-precision Decimal value; finite representations necessarily create recurrence. Decimal decay is invertible when parameters are known, while rounding/quantization should be treated as information loss, not automatic hardness. Noise is only classified as LWE-like after its equations are actually reduced to that form.

No keys, encryption scheme, quantum simulator, or security claim is provided.

## General constant-velocity family

Run `python -m mobius_crypto_experiment.generalized_cli`.
For `g=gcd(s1-s2,N)`, longitudinal meetings exist iff `g` divides `u1-u2`;
when they exist there are exactly `g` residues modulo `N`, spaced by `N/g`.
The generalized attack enumerates public `u2`, solves `u1` from the first
observed collision, fixes one orientation bit, and verifies the complete pair
period. This is polynomial candidate reconstruction, not a security claim.

## Analytical collision-only attack

Run `python -m mobius_crypto_experiment.version1_attack_cli --min-N 2 --max-N 100`.
For a collision at time `t`, longitudinal equality gives
`t = (u1-u2) mod N`. Side equality contributes one parity bit, selecting the
phase `t` or `t+N` in the `2N`-step window. The proposed preimage
`((t mod N,+1), (0,+1))` for `t<N`, or `((t mod N,+1),(0,-1))` otherwise,
is tested against the complete signature and brute-force candidate set.

## Version 1: hidden-state observations

Run `python -m mobius_crypto_experiment.version1_cli --steps 24 --out data/version1.json`.
The hidden input is the initial state; all transition parameters remain public.
Full observations and longitudinal observations expose positions at time zero,
so direct reconstruction leaves respectively 1 and 4 candidates (the two side
bits are invisible in the latter). Collision-only modes use exact finite-state
enumeration to distinguish ambiguity from computational cost. Decay survivor
selection uses public `A1`, `A2`, and `k`; because both decay with the same `k`,
the survivor is constant unless these parameters are changed.
