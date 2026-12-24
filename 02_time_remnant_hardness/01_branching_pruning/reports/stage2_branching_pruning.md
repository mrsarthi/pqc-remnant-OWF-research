# Branching + deterministic pruning: A/B/C initial campaign

## Fixed construction

The security parameter is `lambda`, `M=2^lambda`, and the hidden input is
`x in {0,...,M-1}` sampled uniformly. Each candidate has `(state, score)`.
The public evolution is `f(x)=x²+3x+1 mod M`; each candidate creates two child
states `(f(state)+i) mod M` for `i=0,1`, with child score `f(child_state)`.
The horizon is `T=lambda`. The compact public output is
`(population_count, sum(states), sum(scores)) mod M`.

Systems A/B/C are isolated as requested: A has no duplication; B duplicates
without pruning; C duplicates with state-dependent public score pruning.
Controls are fixed-index pruning, a public LCG threshold rule, and seeded random
pruning for diagnostics only.

## Executed campaign

The implementation is in `src/experiment.py`. The run exhaustively tests
`lambda=6,8,10` for A, B, C and all controls. Raw records are in
`data/summaries/results.json`; tables are in `scaling.csv` and `attacks.csv`.
Per-generation pruning measurements are in `data/raw/pruning_diagnostics.json`.

Summary: A has 64, 256, and 1024 distinct outputs at λ=6,8,10. B has one
output at each size, with every input as a preimage. C chaotic has respectively
5, 20, and 73 outputs, with maximum preimage counts 40, 180, and 712. The
fixed control has 32, 128, and 512 outputs; public-LCG has 14, 49, and 117;
seeded-random has 24, 82, and 254.

The exhaustive any-preimage attack succeeded for every tested observation in
all 18 rows. It examines at most 2^lambda candidates. This is finite-domain
evidence only, not an asymptotic hardness result.

Pruning is active in C. At λ=10, chaotic pruning has mean survivors about
1.00, 1.32, 1.60, 1.84, and 2.03 in generations 0–4, and it produces many
distinct per-generation pruning patterns. Fixed pruning has one pattern;
chaotic and seeded-random controls have substantially greater pattern
diversity. That diversity did not prevent exhaustive any-preimage recovery.

## Current conclusion

Chaotic pruning changes the output collision profile relative to ordinary
duplication, but the tested construction remains exhaustively invertible.
Interaction D is not implemented because the present results do not provide
evidence that another mechanism is warranted.

The attack suite enumerates the small public input domain, verifies candidates
by forward simulation, and records the domain size and table-build cost. This
is intentionally not presented as a large-parameter hardness result.

## Interpretation policy

The report must compare pruning-pattern diversity, duplicate-state collapse,
output collision multiplicity, and attack cost. Chaotic-looking scores or a
large explicit history count do not count as hardness. Interaction D remains
unimplemented pending analysis of whether C differs structurally from B.
