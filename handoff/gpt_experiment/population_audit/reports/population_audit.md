# Complete population audit

This audit uses the copied compact-population v2 source exactly. The initial
domain is all ordered pairs of states `(u,s,z,0)` with `u∈[0,N)`, `s∈{-1,1}`
and `z∈[0,Q]`. Each input is evaluated by both explicit particle simulation
and the source's aggregate state→multiplicity simulation.

The population rule is global: particles at each position are sorted by
`(u,s,z,d)`, paired in order, and a carry pairs across successive distinct
states. Same-state copies pair with themselves; an odd trailing carry uses the
single-particle rule. Pair interactions use `pair_children`; lone particles
use `single_particle_children`. This is not equivalent to independently
simulating two particles and merging their outputs.

The harness performs exhaustive any-preimage search, exact explicit-vs-
aggregate validation, output grouping, a midpoint-state aggregation audit, and
an independent-path comparison. Raw files are in `data/`.

## Executed configurations and results

| N | Q | T | ordered inputs | distinct outputs | min/max preimages | explicit/aggregate |
|---:|---:|---:|---:|---:|---:|---|
| 2 | 7 | 2 | 1024 | 19 | 2 / 592 | 1024 / 1024 exact |
| 2 | 7 | 3 | 1024 | 4 | 64 / 832 | 1024 / 1024 exact |
| 3 | 7 | 2 | 2304 | 47 | 2 / 1136 | 2304 / 2304 exact |

The complete population any-preimage scan found a valid input in every case.
The midpoint aggregation produced 68 distinct midpoint states for the N=2
cases and 129 for N=3. Independent single-particle simulations disagreed with
the required global population result in 343/1024, 192/1024, and 559/2304
cases respectively. This directly confirms that individual path recovery
cannot generally be substituted for global population recovery.

The first run exposed and corrected a harness multiplicity bug: duplicate
initial particles had initially been inserted with count one. After correction,
all explicit-versus-aggregate checks are exact.

The exhaustive population scan is the authoritative any-preimage attack in
this audit. The midpoint table is a state-aggregation/MITM diagnostic; it does
not claim a sub-exhaustive inversion speedup. A full reverse transition over
arbitrary population multisets remains unimplemented because the pairing rule
is order-sensitive and population size can change.

The attack distinction is explicit: an individual path may be valid under the
single-particle rule, but it is a valid global history only if the complete
population pairing at every generation produces the required final multiset.
The independent-path comparison records cases where merging two separately
simulated paths fails this global condition.
