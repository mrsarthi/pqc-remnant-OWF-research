# Instrumented model

The source in `model/original_compact_population_v2.py` is copied unchanged.
The diagnostic wrapper reproduces its exact position grouping, lexicographic
pairing, carry behavior, `pair_children`, `single_particle_children`, and
decay pruning. It adds only counters and ancestry labels.

For each generation the wrapper records population before branching, children
generated, particles consumed by pair interactions, pair children discarded by
decay, lone-particle children discarded by decay, particles carried forward,
and the resulting population. Each surviving child stores its parent IDs,
interaction type, branch index, and complete recursive ancestry.

No code path selects the first survivor or randomly removes survivors.
