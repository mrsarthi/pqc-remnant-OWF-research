# Experiment 4 report

## Scope

The authoritative compact-population v2 source was copied unchanged. The
instrumentation adds IDs, parent references, branch labels and recursive
histories externally; these values never enter the transition, sort key,
pairing, pruning, or decay rules.

## Key binding

Two controls are tested: Ed25519 seed from the final surviving state, and
Ed25519 seed from its complete ancestry. Canonical serialization is JSON with
sorted keys and compact separators. SHA-256 is an imported digest used only to
map serialized data to the 32-byte Ed25519 seed. This is not attributed to the
time-remnant system.

## Attack

For singleton executions, the attacker enumerates every canonical initial pair,
replays the unchanged population dynamics, derives the candidate Ed25519 key,
and compares it with the registered key. This is tested for both state and
ancestry binding. A separate random Ed25519 seed control checks ordinary key
uniqueness.

## Executed results

| N,Q,T | zero | singleton | multiple | singleton probability | state-key duplicate excess | ancestry-key duplicate excess |
|---|---:|---:|---:|---:|---:|---:|
| 2,7,1 | 132 | 264 | 132 | 0.5000 | 247 | 261 |
| 2,7,2 | 304 | 148 | 76 | 0.2803 | 140 | 145 |
| 2,7,3 | 426 | 34 | 68 | 0.0644 | 33 | 33 |
| 3,7,2 | 580 | 540 | 56 | 0.4592 | 526 | 536 |

The canonical input counts are 528 for N=2 and 1,176 for N=3. The exhaustive
candidate-key attack performed 528 or 1,176 candidate derivations per target.
After requiring both the exact final singleton output and the registered key,
the selected challenge had 34 state-key matches in every configuration and 34
ancestry-key matches in every configuration. This reflects repeated valid
initial populations for the same observed output/key, not a failure of
Ed25519. The random Ed25519 control generated 1,000 keys with zero duplicates.

## Interpretation

The report distinguishes zero, singleton, and multiple-survivor executions;
does not discard empty executions; and records duplicate state/key mappings.
The candidate-history attack is an exhaustive finite-domain attack, not a
large-parameter security claim. Ed25519 makes a candidate-key comparison exact
but does not make the candidate generation hard.

The hidden-history test currently implements exhaustive reconstruction and
exact output/key verification. Large-parameter full reverse search,
non-exhaustive population MITM, dynamic-programming inversion beyond the
existing aggregate simulator, and a formal reduction remain unimplemented.
No claim of security is justified.
