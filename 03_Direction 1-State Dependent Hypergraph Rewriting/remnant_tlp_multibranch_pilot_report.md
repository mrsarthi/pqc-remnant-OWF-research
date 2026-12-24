# Multi-Remnant TLP Pilot — Results

**Date:** 2026-12-22  
**Status:** Architecture/scheduling pilot only; not a cryptographic implementation.

## Executive result

The pilot confirms three important design facts:

1. **Independent future puzzles do not multiply attacker delay** when the attacker has one worker per Remnant. They can be solved concurrently.
2. **Reusing the same sequential-function input is worse:** one evaluation can be reused for every puzzle that depends on that same result.
3. A **nested dependency** can make challenge recovery serial even with many workers, but only if the next challenge is genuinely unavailable until the previous puzzle is solved. Standard VDF/TLP components do not automatically provide this application-level dependency.

This supports investigating a *nested / chained future disclosure* architecture rather than merely assigning an independent VDF/TLP to every particle.

## What was checked in the papers

### Lattice Time-Lock Puzzle (Agrawal–Malavolta–Zhang, ePrint 2025/047)

The construction has a public setup that garbles a circuit repeated T times. Puzzle generation encodes a random input and masking value; solving evaluates the encoded repeated circuit and recovers a secret bit. Its theorem says the construction is reusably secure if the reusable garbling is secure and the underlying function is sequential.

The formal security experiment shown in the paper is a **single challenge after setup**. Do not automatically interpret the word “reusable” as a proved security theorem for an arbitrary polynomial batch of correlated Remnant puzzles. A multi-instance / correlated-challenge treatment is still required for our application.

The paper's puzzle secret is one bit. A whole future seed needs a multi-bit extension, parallel bit-puzzles, or a separate key-encapsulation layer with an appropriate proof. We must not assume that one TLP bit safely encrypts an entire route seed.

### Candidate lattice sequential function (Lai–Malavolta, ePrint 2024/540)

The exact binary map is:

`f_A(x) = -A * G^{-1}(x) mod q`.

The authors conjecture output-only sequentiality for uniformly random `(A,x)`: computing `f_A^T(x)` should require sequential depth at least proportional to T. This is a conjecture, not a proved lower bound. Their discussion says known Attema–Ducas and Peikert–Tang attacks break the relaxed bounded-norm variant, not the exact binary version considered there.

### Relation to PaperCraft

PaperCraft's state transition can be sign-normalized into the same exact-map shape. However, the published PaperCraft implementation is a VDF with a proof system and has its own parameter choices and failure-handling rules. This pilot did not implement PaperCraft or prove that its full implementation can be inserted directly into the TLP compiler.

## Experiment A — Tiny exact-map sanity check

A deliberately tiny integer-ring analogue was instantiated:

- `n = 3`
- `q = 16 = 2^4`
- `ell = 4`
- `m = n*ell = 12`
- State-space size: `q^n = 4,096`
- Repeated iterations: `T = 1,000`
- Deterministic random seed: `20261222`

The map used exact 4-bit decompositions and a random public matrix A, following the shape `f_A(x) = -A G^{-1}(x) mod q`.

| Measurement | Result |
|---|---:|
| Full one-step map construction | 0.0277 s |
| Functional-graph precomputation | 0.0020 s |
| Cycles in the full state graph | 4 |
| Largest cycle | 49 states |
| Distinct outputs among 20 distinct starting states after 1,000 steps | 17 |
| Output collisions among those 20 | 3 |
| Outputs for 20 repeated copies of the same starting state | 1 distinct output |

Direct iteration and precomputed functional-graph evaluation agreed exactly.

**Interpretation:** With a 4,096-state domain, complete precomputation is trivial. Repeated identical inputs trivially reuse the same result. This is only a correctness and state-reuse demonstration; it says nothing about the security of real lattice parameters.

## Experiment B — Multi-Remnant scheduling model

This experiment models each puzzle as requiring `T = 10,000` units of sequential work. Remnant puzzles are issued every 100 work units. The attacker has one worker per Remnant, matching the design assumption that it can deploy as many pursuers as there are Remnants.

Work units are abstract iterations, **not seconds**.

| Remnants | Independent puzzles, one worker each: time to solve all | Same challenge reused: time | Nested serial dependency: time |
|---:|---:|---:|---:|
| 1 | 10,000 | 10,000 | 10,000 |
| 2 | 10,100 | 10,000 | 20,000 |
| 5 | 10,400 | 10,000 | 50,000 |
| 10 | 10,900 | 10,000 | 100,000 |
| 20 | 11,900 | 10,000 | 200,000 |

For comparison, one attacker worker total would require 20,000 work units for 2 independent puzzles, 50,000 for 5, 100,000 for 10, and 200,000 for 20.

**Interpretation:**

- Independent challenges: total work grows as `R*T`, but wall-clock time with R workers is approximately `T + (R-1)*issue_gap`.
- Shared challenge: one sequential evaluation unlocks all dependent futures; branch count adds no work.
- Nested dependency: if puzzle `i+1` is not even available until puzzle `i` has been solved, time grows as `R*T` even with R workers.

The nested row is a *hypothetical protocol dependency*, not a result guaranteed by the TLP paper. It needs a formal construction in which each stage's child-puzzle description or decryption key is cryptographically hidden until the previous stage unlocks.

## Critical limitation for the Speedster architecture

A TLP delays disclosure of a future description. It does **not** stop an attacker from following a particle's currently visible position. If the attacker can continuously observe the particle, future encryption alone does not prevent physical tracking. Route signals, current positions, and the plane-switch event need a separate concealment model.

## Current verdict

**Independent branch-specific TLPs are insufficient to create a delay that grows with the number of Remnants against an attacker with matching parallel resources.**

The most promising next hypothesis is a **nested future-disclosure chain**:

- The Speedster knows all future route data privately.
- The public object for a later Remnant future is wrapped/encrypted so it cannot be recovered until an earlier TLP unlocks.
- Each unlock enables the next stage, creating serial dependency for the attacker.
- Each parent and child still follows its own future; this cryptographic disclosure chain must not accidentally make their physical paths identical.

Before implementing, we must solve the multi-bit payload/key problem, establish multi-instance security under shared public setup, analyse precomputation, and formalize what observers can see while particles move.

## Reproducibility

Run:

```bash
python remnant_tlp_multibranch_pilot.py
```

Files:

- `remnant_tlp_multibranch_pilot.py` — pilot code.
- `remnant_tlp_multibranch_pilot_results.json` — raw result data.

## Explicit non-claims

This pilot did **not**:

- Implement PaperCraft.
- Implement the Agrawal–Malavolta–Zhang lattice TLP or its succinct randomized encoding.
- Test SIS, SIS-Seq, circular small-secret LWE, or quantum attacks.
- Demonstrate that nested TLP composition is secure.
- Demonstrate that the attacker cannot track visible particle positions.
- Establish that brute force is the only possible attack.
