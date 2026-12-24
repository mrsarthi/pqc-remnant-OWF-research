# Stage 9F.2 — Correct branch-and-prune implementation

Status: implemented; noiseless audit complete.

Particles encode as `(u, side, velocity, decay, internal)`. Populations use a
canonical sorted tuple; aggregate execution uses a counter from canonical
particle state to multiplicity. Round-trip encoding tests cover all 64 N=4
initial states.

Each generation applies, in order: two unchanged position/velocity children,
movement, passive collision stage, integer decay decrement, and threshold
pruning. All stage counts are recorded and duplicates retain multiplicity.

The implementation compares explicit and aggregated execution exactly and runs
all 64 initial states through thresholds including disabled, never-remove,
always-remove, and intermediate cases. Results are in
`data/branch_prune_corrected.json`. No noise is introduced.

The canonical round-trip test passed for all 64 states, and explicit versus
aggregated execution matched exactly. In the `N=4,T=4` threshold sweep,
thresholds `None,0,1,4` retained all 32 final particles per input; thresholds
`7,8,9` removed all particles by the terminal generation. The chosen scalar
decay is uniform across branches, so this baseline has all-or-nothing pruning
for these thresholds rather than state-selective pruning. Every tested output
still had one distinct output with 64 preimages. This is a corrected result,
not evidence that active pruning creates a hard inverse.
