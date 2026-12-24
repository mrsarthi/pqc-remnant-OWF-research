# Attack methodology

The primary attack enumerates every allowed `(s,e)` pair, evaluates the public
forward function, and returns the first candidate matching the observation.
Success means ANY valid pair, not the original pair. Original-pair recovery is
recorded separately.

The algebraic audit uses the explicit identity `y=R(A*s+e)` for each remnant
variant. Since `R` is public and deterministic, it is not a new hidden problem;
the remaining inversion is at least the underlying LWE relation and may be
weaker because output aggregation discards information. A toy lattice attack
is not claimed: dimensions are too small for meaningful lattice-security
evidence. Structural checks record output collisions and valid-preimage counts.
