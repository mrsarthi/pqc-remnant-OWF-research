# Step 5 — Reduction Audit

| Candidate foundation | What it gives | Endpoint sequentiality? | Status |
|---|---|---:|---|
| LWE/SIS ordinary hardness | Polynomial-time hardness / collision resistance / one-wayness | No depth guarantee | REJECTED as direct reduction |
| Random-oracle iteration | Black-box sequentiality evidence | Not applicable to explicit public F_A | SUPPORTING ANALOGY only |
| Pointer-chasing black-box bounds | Depth lower bounds for oracle chains | A is public and structured | SUPPORTING ANALOGY only |
| Lai–Malavolta exact SIS-Seq | Very close exact-binary staircase relation | Does not directly give y-only endpoint hardness | REDUCTION GAP |
| SALSAA depth-preserving RoK | Converts an insufficient-depth VDF prover into SIS-Seq solver | Yes for wrapped proof/VDF setting | VALID CONDITIONAL ROUTE |
| Fixed-A cache/reverse tables | Time-memory coverage | No useful polynomial coverage | REJECTED by Step 4 |
| Direct endpoint -> witness extraction | Would close the main gap | No known extractor | UNRESOLVED |

## Main logical conclusion

The central unproved implication is:

    EndpointFast(A,x,T)  =>  WitnessFast(A,x,T)

with only polynomial overhead in depth.

The exact binary witness is unique for a valid path, but uniqueness does not imply efficient extraction from a y-only output. Reconstructing the intermediate states may itself require the sequential computation.

Therefore we must not write:

    "SIS-Seq proves endpoint sequentiality."

The correct statement is:

    "SIS-Seq provides the closest prior-art sequential relation; our endpoint-only model is stronger and currently requires its own explicit assumption, unless a depth-preserving witness-extraction theorem is found."

## Preprocessing issue

The basic Lai–Malavolta exact SIS-Seq experiment samples (A,x) and challenges a polynomial-size adversary. Our Model A explicitly grants A-dependent preprocessing before x is sampled.

This is a meaningful model distinction, not a cosmetic one. A preprocessing algorithm can build A-dependent advice or a quantum state. Step 4 was specifically designed to search this stronger attack surface.

A formal nonuniform-advice equivalence can be investigated, but it should not be assumed for free.
