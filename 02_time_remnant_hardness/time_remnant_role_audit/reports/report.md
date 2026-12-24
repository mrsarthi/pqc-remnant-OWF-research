# Report: Original-versus-Remnant Role Diagnostic

## Executive result

The existing compact-population v2 rules do not explicitly represent a protected original particle and sacrificial remnant. They represent an unlabelled population. Adding observational ancestry labels does not alter any state transition, but it reveals that pair interactions combine the ancestry of both participating particles.

The most decisive result is for **exact-copy initial conditions**: when the original and remnant start in exactly the same state, they are at the same position and are paired immediately by the model. Every surviving child therefore has mixed ancestry (original + remnant). There are no original-only survivors in any exact-copy case tested. The system does not allow the original and exact remnant copy to continue as independent trajectories.

## What was tested

The model rules were reconstructed from the transition/pairing specification in the conversation. The original source file was not attached to this run. The reconstructed unlabelled simulator exactly reproduced the previously reported population-size counts and distinct-output counts for all four configurations:

| N,Q,T | Initial unordered pairs | Empty outputs | One survivor | Multiple survivors | Distinct outputs |
|---|---:|---:|---:|---:|---:|
| 2,7,1 | 528 | 132 | 264 | 132 | 68 |
| 2,7,2 | 528 | 304 | 148 | 76 | 19 |
| 2,7,3 | 528 | 426 | 34 | 68 | 4 |
| 3,7,2 | 1,176 | 580 | 540 | 56 | 47 |

All label assignments were simulated with a label-blind transition function. A single-particle child inherits its parent's ancestry. A pair-interaction child inherits the union of both parents' ancestry. State sorting and pairing depend only on `(u,s,z,d)`, never on the role label.

## Definitions used

- **Original-only:** particle descended from the protected original, with no remnant ancestry.
- **Remnant-only:** particle descended from the remnant, with no original ancestry.
- **Mixed:** particle descended from both roots because a pair interaction combined them.
- **Strict escape:** at least one original-only final particle and no remnant-only or mixed final particle.
- **Weak escape:** at least one original-descended final particle (original-only or mixed) and no remnant-only final particle.

Strict escape tests whether the original remains a distinct lineage. Weak escape allows the remnant to be consumed in an interaction whose child still carries the original's ancestry. The model itself does not define which interpretation is the intended notion of “the remnant dies”; both are reported rather than silently choosing one.

## Results: two distinct initial states assigned roles

Here every ordered pair `(a,b)` is considered, with `a` labelled original and `b` labelled remnant. These are ordered role assignments, so there are 32²=1,024 cases for N=2,Q=7 and 48²=2,304 cases for N=3,Q=7.

| N,Q,T | Original appears in final ancestry | Strict escape | Weak escape | Any remnant-only survivor | Any mixed survivor |
|---|---:|---:|---:|---:|---:|
| 2,7,1 | 62.50% | 12.50% | 50.00% | 25.00% | 37.50% |
| 2,7,2 | 34.38% | 7.81% | 32.81% | 9.38% | 25.00% |
| 2,7,3 | 18.75% | 0.00% | 18.75% | 0.00% | 18.75% |
| 3,7,2 | 36.11% | 14.58% | 31.25% | 19.44% | 16.67% |

These are exhaustive rates over the stated toy state spaces, not security probabilities. The original state and remnant state are independently enumerated here; they are not exact copies.

## Crucial distinction: same initial position versus different positions

The model pairs particles by position `u`, not by complete-state equality. Therefore, two particles at the same position are sent into the pair-interaction rule even if their other state fields differ. This is stronger than merely pairing exact duplicate states.

| N,Q,T | Initial positions | Strict escape | Mixed survivor present | Empty output |
|---|---|---:|---:|---:|
| 2,7,1 | Same `u` (512 cases) | 0% | 75% | 25% |
| 2,7,1 | Different `u` (512 cases) | 25% | 0% | 25% |
| 2,7,2 | Same `u` (512 cases) | 0% | 50% | 50% |
| 2,7,2 | Different `u` (512 cases) | 15.63% | 0% | 65.63% |
| 2,7,3 | Same `u` (512 cases) | 0% | 37.5% | 62.5% |
| 2,7,3 | Different `u` (512 cases) | 0% | 0% | 100% |
| 3,7,2 | Same `u` (768 cases) | 0% | 50% | 50% |
| 3,7,2 | Different `u` (1,536 cases) | 21.88% | 0% | 48.96% |

This shows the specific structural issue: **same-position original and remnant roots immediately interact and become mixed, while different-position roots can initially evolve separately.** In these small runs, no mixed survivors were observed in the different-position subset. That does not prove they can never meet later under other parameters.

## Results: exact-copy initial conditions

For each possible initial state, the original and remnant begin with the exact same `(u,s,z,d)` state but retain distinct observational IDs.

| N,Q,T | Number of exact-copy starts | Empty | Original ancestry present | Strict escape | Weak escape |
|---|---:|---:|---:|---:|---:|
| 2,7,1 | 32 | 8 (25%) | 24 (75%) | 0 | 24 (75%) |
| 2,7,2 | 32 | 16 (50%) | 16 (50%) | 0 | 16 (50%) |
| 2,7,3 | 32 | 20 (62.5%) | 12 (37.5%) | 0 | 12 (37.5%) |
| 3,7,2 | 48 | 24 (50%) | 24 (50%) | 0 | 24 (50%) |

In every non-empty exact-copy case, the two root particles are paired immediately because they share the same position. The pair-child inherits both ancestry labels. Thus the survivor, when one exists, is mixed—not an independently continuing original-only particle.

## Key interpretation

1. **The current dynamics do not encode the “original escapes while the remnant sacrifices itself” distinction.** Role labels can be tracked, but the rules do not treat the original and remnant differently.
2. **Exact copies are immediately coupled.** Same-position pairing consumes the original/remnant pair and produces mixed descendants, or no descendants if pruning removes all pair children. More generally, the model pairs any two particles sharing position `u`, even if other state fields differ.
3. **With different initial states, clean separation sometimes occurs, but not reliably.** Under the tested exhaustive assignments, strict escape ranges from 0% to 14.58%.
4. **The system has no explicit attacker/chase model or destination B.** The experiment can only measure survival through generation T. It does not test whether decoys attract an attacker or whether the original reaches a designated destination.
5. **This is not a cryptographic security test.** It tests whether the current population mechanics represent the intended roles.

## Important limitation

The exact-copy test is a direct test of identical `(u,s,z,d)` states. If “a copy from a nanosecond in the past/future” is supposed to differ in an internal temporal coordinate, the current state tuple has no such coordinate. The model cannot represent that distinction unless the difference is already encoded in one of its existing fields. Adding a temporal state field would change the model and must be treated as a new construction, not an instrumentation-only change.

## Recommended conclusion

Do not tune `D_MAX` to force a desired number of survivors yet. The first issue is structural: the current model has no separate protected-original track, and same-position pair interactions merge original and remnant ancestry immediately in exact-copy cases. The existing model therefore does not yet implement the Flash-inspired decoy mechanism as described.

The next useful step is to run this instrumentation against the authoritative source file in the user's project and inspect the intended semantics of pair-interaction descendants. Only after that should a new model version be designed, with explicit rules for (a) the protected original's route, (b) remnant decoy behavior, and (c) what it means for a remnant to be “eliminated.”
