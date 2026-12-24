# Configuration and key binding

Test configurations are `(N,Q,D_MAX,T) = (2,7,12,1), (2,7,12,2),
(2,7,12,3), (3,7,12,2)`. Initial inputs are canonical unordered pairs with
replacement over all states `(u,s,z,0)`, where `u∈[0,N)`, `s∈{-1,+1}`, and
`z∈[0,Q]`.

The ancestry wrapper assigns internal IDs `init0`, `init1`; each child record
stores parent IDs, generation, interaction type, and branch index. These IDs
are observational only and do not change ordering or state transitions.

Seed derivation uses UTF-8 canonical serialization followed by imported
SHA-256, then the first 32 digest bytes as an Ed25519 seed. State binding
serializes the complete final state `(u,s,z,d)`. Ancestry binding serializes
the complete recursive lineage record. The public key is Ed25519's standard
public derivation. SHA-256 and Ed25519 are controls, not proposed security
mechanisms.

Seeds: deterministic enumeration; no simulation RNG. The random-key control
uses `random.Random(20261219)` only to generate independent 32-byte seeds.
