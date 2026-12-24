# Stage 9C — Exact state aggregation

Status: implemented; initial scaling run complete.

The aggregate representation is a map from canonical physical state to the
number of histories reaching that state. Each generation expands only unique
states, canonicalizes children using the unchanged Stage 9B position/velocity
rule, and adds multiplicities. No ancestry identifier is stored.

The explicit reference has `2*k^T` leaves and
`2*sum(k^j, j=1..T)` generated children. The aggregate records unique states,
history counts, compression ratio, and maximum multiplicity. A bounded reverse
parent search is included for small N; it seeks any valid ancestry, not the
original history.

Run `python -m mobius_crypto_experiment.branching_aggregate_cli`. Results are
in `data/branching_aggregate.json`. Complexity is output-sensitive:
`O(k * U_t)` per generation where `U_t` is the number of unique states, versus
`Theta(k^T)` explicit histories. This report will be updated after larger
parameter runs and any-preimage validation.

## Initial scaling result

At `N=12,k=2,T=12`, the explicit tree has 8,192 leaves and 16,380 generated
child nodes. Exact Möbius aggregation retained 2,010 unique physical states,
giving a unique-state/raw-history ratio of 0.2454; the largest multiplicity was
19. The measured aggregate runtime was about 0.068 seconds with a peak memory
measurement of about 647 KB in this Python run. The simple-cycle control had
1,908 unique states, ratio 0.2329, and maximum multiplicity 24. Thus the
Möbius twist did not create a qualitatively different compression regime in
this test.

The aggregate state count is still growing substantially with T, although more
slowly than raw histories. This is not yet evidence for polynomial scaling in
the security parameter. The final observation contains state multiplicities;
reverse parent enumeration is currently bounded to small N and seeks any valid
ancestry rather than the original history.
