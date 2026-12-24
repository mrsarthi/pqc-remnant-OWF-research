# Compact Population Experiment

## Question

Can we represent an enormous population of particles by storing only
`state -> multiplicity`, then evolve that representation directly?

## Main result

The aggregation is **exact** for the tested deterministic branching/pruning rule:
the aggregated simulation produced the same final state multiset as explicit particles.

The number of particles can therefore grow to astronomically large values
without explicitly creating each particle.

However, this does **not** automatically create cryptographic hardness.

The real bottleneck is the number of **distinct states** that must be tracked.
If many particles share states, counts compress extremely well.
If the number of distinct states grows toward the size of the population,
the representation stops being compact.

The tiny inversion audit also shows that this toy system has many-to-one outputs.
That is ambiguity, not proof of one-wayness.

## Important finding

For this specific deterministic model, the aggregate transition is still a
state-count recurrence. An attacker can potentially reason about those counts
directly. So the compact representation solves the *forward computation* problem,
but does not yet solve the *inverse difficulty* problem.

## Why the 2^256 experiment matters

We used populations up to `2^256` symbolically. Those populations were never
expanded particle-by-particle. Python stored their multiplicities as big integers.

This demonstrates that "huge number of particles" is mathematically representable
in compact form. It does not demonstrate that the resulting cryptographic problem
is hard.

## Next research question

The most useful next step is to add **particle-to-particle interactions**.

Interactions can break the simple independent `state -> count` recurrence.
The key experiment is whether we can preserve efficient forward compression while
making the state of one particle depend on the presence/location/state of others.

That is where the compact-population idea could become substantially more interesting.
