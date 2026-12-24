# Point 3 — Final Architecture Decision

Status: **Path B accepted; exponential Remnant-hardness rejected**

## Decision summary

The experiments do not support the claim that Remnants add exponential
brute-force hardness beyond the underlying secret or lattice TLP when the
total secret size is held constant.

The Remnant layer is retained as an identity/destination ambiguity mechanism:
a convincing fake needle can cause an informed attacker to accept a false
destination, but it does not by itself create a new computational hardness
assumption.

## Experimental evidence

### `ablation_7_n0_vs_n4.py`

Three variants were tested:

1. **Shared-key variant:** all runners used the same key. The `n=4` case had
   the same identification probability and attacker work as `n=0`.
2. **Independent-key variant:** each runner had an independent key and the
   destination required all keys. Total work increased, but five equal-sized
   Wraths solved the keys in parallel. The parallel-depth improvement was not
   multiplicative.
3. **Equal-total-bits joint digest:** both cases used 20 total secret bits:
   one 20-bit key for `n=0`, versus five 4-bit keys for `n=4`. Both had the
   same theoretical search space, `2^20`, and the same observed identification
   and destination accuracy. This failed the fair ablation.

**Rejected conclusion:** Remnants provide exponential brute-force hardness
over the underlying secret/TLP at the same total key size.

### `ablation_8_fake_needle.py`

The fake-needle experiment used `TOTAL_BITS = 20`, 100 trials, and a fixed
seed. In the `n=0` case only the genuine destination `D` was publicly valid.
In the `n=4` case, a decoy destination `F` was also publicly valid and
indistinguishable under the stated public verification rules.

Under an enumerate-all-valid attacker:

- `n=0`: true destination accuracy = **1.00**;
- `n=4`: true destination accuracy = **0.49**;
- `n=4`: false-capture rate = **0.51**.

Within this toy scope, this supports the fake-needle/honey-opening mechanism:
destination accuracy falls from 1.00 to approximately 0.50 when one
indistinguishable false destination is added. With `k` indistinguishable fake
destinations, the expected accuracy generalizes to approximately
`1 / (k + 1)`, provided the attacker has no secret oracle that distinguishes
the genuine `D` opening from the false openings.

This is ambiguity, not a new computational hardness result.

## Parallel-pursuit tradeoff

The equal-sized attacker receives `n + 1` Time Wraths and can share all public
observations. In the toy fake-needle test, five Wraths reduced parallel depth
by approximately 5× compared with the corresponding total work. Therefore,
adding candidates can improve attacker parallelism even while increasing the
number of plausible destinations.

The Remnant layer must not claim security from attacker count or decoy count
alone.

## Final design principle

The architecture is now explicitly separated into two roles:

- **Lattice TLP:** owns computational and future-information hardness.
- **Remnant layer:** owns identity and destination ambiguity through
  honey-opening/fake-needle semantics.

This is **Path B**. Remnants are not treated as an independent hardness
primitive, and the system must not claim that they make brute-force inversion
exponentially harder at fixed total secret size.

## Required next step

Test whether the Remnant ambiguity layer composes cleanly with the lattice TLP
without leaking information that reveals the genuine branch or destination.

This is the next Requirement 7 & 8 experiment. It must compare:

- lattice TLP alone;
- lattice TLP plus the Remnant ambiguity layer;
- equal attacker work, memory, parallel resources, and observation budget;
- genuine-particle identification;
- destination identification;
- interception probability;
- information leakage from openings, timing, metadata, and future disclosure.

The composition passes only if it preserves the lattice TLP guarantees and
retains the measured destination ambiguity without introducing a shortcut.

