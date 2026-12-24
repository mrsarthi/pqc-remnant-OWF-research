# Branching + pruning status

Status: A/B/C and pruning controls implemented; exhaustive λ=6,8,10 campaign and
attack audit complete. C has richer pruning patterns than B, but no demonstrated
hardness. Interaction D is not implemented.

The required order is:

1. Define and test A/B controls.
2. Add deterministic state-dependent pruning as C.
3. Run pruning diagnostics against fixed, public-pseudorandom, and random controls.
4. Add interaction only after C is fully attacked.
5. Run the lambda sweep and all-preimage attacks.

Any failure criterion is recorded immediately and does not trigger favorable
parameter tuning.
