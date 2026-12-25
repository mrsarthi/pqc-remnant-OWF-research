# Step 5 — Final Status
Date: 2026-12-25

## Decision

**STEP 5 — DONE AS A CONDITIONAL SECURITY FOUNDATION.**

This does NOT mean endpoint sequentiality is mathematically proven. It means the roadmap requirement of Step 5 has been met: we now have a precise endpoint-security game and a defensible reduction/assumption hierarchy.

## Final hierarchy

### Model B: fresh (A,x)

If a uniform all-T endpoint breaker exists with sublinear online depth, its endpoints for all prefix lengths can be computed in parallel and the exact binary staircase witness can be reconstructed. Therefore:

    Exact SIS-Seq  =>  Model-B endpoint sequentiality

for the uniform asymptotic attack class, subject to the stated non-negligible-success condition.

### Model A: fixed A + preprocessing + fresh x

The same construction works when A-dependent preprocessing is allowed, but the preprocessing must be excluded from the online sequentiality budget. Therefore the natural foundation is the stronger:

    OE-SIS-Seq-Exact

(offline-preprocessing exact-binary SIS-Sequentiality).

Then:

    OE-SIS-Seq-Exact  =>  Model-A endpoint sequentiality.

## What is actually proven

1. Exact binary staircase relation is correct.
2. The valid trajectory witness is unique for a valid endpoint.
3. A uniform all-T endpoint breaker can be transformed into a witness breaker by parallel prefix computation and candidate-graph pointer jumping.
4. The transformation adds only polynomial resources and polylogarithmic online depth beyond the maximum endpoint depth.

## What is NOT proven

1. OE-SIS-Seq-Exact reduces to LWE or ordinary SIS.
2. Exact SIS-Seq is proven hard against quantum computers.
3. A breaker that works only for one isolated T automatically yields a witness breaker at that same T.
4. Therefore the bare function F_A is unconditionally sequential.

## Recommended security wording

The research should state:

> We base endpoint sequentiality on an explicit exact-binary SIS-Sequentiality assumption. For the stronger fixed-public-A preprocessing model, we use its offline-preprocessing variant. A uniform sublinear-depth endpoint algorithm would yield a sublinear-depth solver for the corresponding exact-binary staircase relation.

The claim should NOT state:

> Sequentiality follows from LWE/SIS.

or

> Quantum sequentiality is proven.

## Why this is a meaningful Step-5 completion

The gap is no longer "we have no formal foundation." We have a precise fine-grained assumption with an explicit reduction from endpoint computation to the corresponding staircase problem. The remaining uncertainty is the hardness of that fine-grained assumption itself.

This is analogous to other timed-cryptography foundations: the sequentiality assumption is a distinct assumption, not merely ordinary polynomial-time cryptographic hardness.
