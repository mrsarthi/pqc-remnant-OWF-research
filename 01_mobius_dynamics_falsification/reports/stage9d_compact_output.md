# Stage 9D — Scaling and compact output

Status: initial implementation complete.

The security parameter is `lambda`, with `N=2^lambda`, `T=lambda`, and
`k=2`. Initial states are sampled uniformly from two particles with public
velocities 1 and 2, independent positions in `Z_N`, and independent Möbius
orientations. The support size is `4N^2`, giving min-entropy
`log2(4N^2)=2lambda+2`; the encoded hidden input uses the corresponding
coordinate bits.

The exact aggregation is a sparse map `state -> history multiplicity`. Compact
outputs include survivor count, sums of positions and velocities, orientation
counts, aggregate decay, position/orientation statistics, a fixed modular
vector, and polynomial moments. These are arithmetic summaries, not hashes.

Run `python -m mobius_crypto_experiment.branching_compact_cli`. The output in
`data/branching_compact.json` contains Möbius and cycle-control scaling for
`lambda=2..6` plus complete small-instance output distributions. The measured
aggregation cost is `O(k U_t)` per generation where `U_t` is the observed unique
state count. It is not assumed polynomial in lambda. Explicit histories remain
`2*k^T`.

Initial results must be interpreted as follows: compact output can be computed
without retaining all histories when the unique-state map is manageable, but
many compact summaries are intentionally lossy. Their preimage multiplicity is
therefore an information property, not evidence of a hard any-preimage problem.

## Initial measured scaling

For sampled `lambda=2..6` runs, raw histories were `8,16,32,64,128` and the
sampled Möbius final unique-state counts were also `8,16,32,64,128`. These
short lambda-scaled runs therefore showed essentially no compression for the
state-diverse rule, despite the fixed-N Stage 9C run showing compression at
larger T. Aggregation runtime increased from about `0.00007 s` to `0.00062 s`
in this small Python measurement. This is not an asymptotic result; it shows
that N and T must be scaled together before extrapolating.

The small distribution experiment used 64 initial states at `N=4`; its output
collision counts are stored in the JSON. Compact sums and moments are easy to
compute from the aggregate, but their many-to-one behavior remains an
information property separate from aggregation cost.
