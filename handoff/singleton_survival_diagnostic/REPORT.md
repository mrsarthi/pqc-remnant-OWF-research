# Singleton-survivor diagnostic report

This audit uses the original compact-population v2 model unchanged. The
wrapper adds only generation counters and ancestry records.

The baseline configurations are `(N,Q,D_MAX,T)=(2,7,12,1)`, `(2,7,12,2)`,
`(2,7,12,3)`, and `(3,7,12,2)`. Every canonical unordered initial pair is
simulated. Zero, singleton, and multiple survivors are all retained and
reported; no survivor is artificially selected.

The sensitivity sweep varies only `D_MAX ∈ {4,6,8,10,12,14,16,20,24}` and
`T ∈ {1,2,3,4,5}` for `N=2,Q=7`.

## Requested baseline results

| N | Q | D_MAX | T | zero | singleton | multiple | singleton rate |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 7 | 12 | 1 | 132 | 264 | 132 | 50.00% |
| 2 | 7 | 12 | 2 | 304 | 148 | 76 | 28.03% |
| 2 | 7 | 12 | 3 | 426 | 34 | 68 | 6.44% |
| 3 | 7 | 12 | 2 | 580 | 540 | 56 | 45.92% |

The canonical input counts are 528 for N=2 and 1,176 for N=3. At D_MAX=12,
the total decay-pruned-child count was zero in every requested baseline. Thus
the zero/singleton/multiple split in these cases is caused by the existing
branching and pair-interaction output counts, not by a newly active decay
threshold. At later generations, lineages frequently produce no children
because the frozen branching formulas return zero; this is distinct from a
child being generated and then removed by decay.

## Sensitivity findings

For T=1, every tested D_MAX has the same 50% singleton rate because no tested
child reaches the decay cutoff. For N=2,Q=7, T=2 the rate is 28.03% for every
D_MAX≥6; D_MAX=4 lowers it to 21.59%. At T=3, the maximum tested rate is
12.88% at D_MAX=6; D_MAX=4 produces no survivors, while D_MAX≥8 gives 6.44%.
At T=4, D_MAX=6 and D_MAX=10 produce 6.44%, but D_MAX=4,8,12 and larger
tested values produce zero singletons. At T=5, only D_MAX=10 produces a
nonzero singleton rate in this sweep, 6.44%; the other tested values produce
zero singletons.

The highest observed rate is therefore the natural T=1 baseline (50%), not a
newly discovered cryptographic regime. The sweep is descriptive and does not
justify tuning parameters for security.

## Why the outcomes differ

The single-particle branching count is at most one under the frozen formula,
while pair interactions can produce more children. Pairing is determined by
position, sorted state order, and carry parity. A zero outcome occurs when all
lineages either produce no children or are removed by an active decay bound. A
singleton occurs when exactly one child lineage remains after the complete
global pairing and pruning step. Multiple outcomes occur when pair-produced
children survive together. The full per-input generation logs and survivor
ancestries are stored in the baseline JSON files.

The generation logs distinguish particles consumed in pair interactions from
children eliminated by decay and particles carried into the next generation.
The raw baseline files preserve every survivor's complete recursive ancestry.

Interpretation must remain dynamical, not cryptographic: a high singleton rate
would be a natural consequence of the frozen transition and pruning rules, not
evidence of inversion hardness. Artificial first-survivor or random-survivor
selection is not used.
