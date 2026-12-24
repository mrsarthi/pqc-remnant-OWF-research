# Authoritative model

The authoritative source is `model/original_compact_population_v2.py`, copied
unchanged from the project's compact-population v2 experiment. It has two
initial particles `(u,s,z,d=0)`, three route offsets, exact integer logistic
updates, integer decay, pruning at `D_MAX`, multiplicity preservation, and
position-local sorted pairing with carry behavior. Pairing and interaction are
exactly those implemented by `explicit_step` and `pair_children` in the copied
source. No key, ancestry, or identifier is used by the transition.

The conceptual single-origin remnant idea is not identical: the authoritative
implementation is a two-particle interacting population model. This experiment
does not silently replace it with a single-origin model.
