# Time Remnant Deception — Experiment 2 report

## Baseline

There are 16 candidates and one uniformly hidden genuine index. Random
guessing succeeds with probability `1/16 = 6.25%`.

## Tests

The campaign runs 10,000 fresh executions for each combination of fixed versus
regenerated genuine destination and signal leakage `delta ∈ {0,1,2,4,8}`.
It records signal-only classification, leakage-aware classification,
destination recurrence, and the complete public-verification attack.

The `delta=0` cases are the indistinguishable toy control: genuine and fake
signals use the same conditional rule. Any accuracy near 1/16 is consistent
with no useful signal in this model. Positive delta deliberately introduces
observable leakage and is expected to make classification easier.

## Public verification

The public-key interface is openly computable. The registered public key is
derived from the genuine candidate representation. The attacker derives the
public key for every candidate and compares it to the registered key. This
attack is mandatory because public verifiability can immediately eliminate
fake candidates. It is not disabled or disguised as a cryptographic attack.

## Interpretation

The experiment distinguishes statistical indistinguishability in this toy
distribution from computational indistinguishability. Even if the delta-zero
classifier is at baseline, that does not prove security. If the public key is
candidate-specific and derivable, public verification identifies the genuine
candidate directly. Fresh executions can reduce uncertainty only when the
genuine selection mechanism leaves a cross-execution correlation.

Raw results are in `data/results.json`; the exact model and seeds are in
`EXPERIMENT_DESIGN.md`.
