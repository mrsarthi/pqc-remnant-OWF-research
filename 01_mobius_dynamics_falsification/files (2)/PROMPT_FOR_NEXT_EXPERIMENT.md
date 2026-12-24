# Suggested direction for the next experiment

Findings that should shape what comes next (full detail in
`interacting_compact_v2_report.md`):

1. **The small-parameter inversion audit (N=4, Q=15) was degenerate** —
   it collapsed to a constant function (all 128 inputs → 1 output) by
   generation 6. If a future inversion audit is wanted, either:
   - use fewer generations (gen=3 or 4 still gave 9–17 distinct outputs
     across 128 inputs — enough structure to study without total collapse), or
   - use larger N/Q for the "small" audit so extinction doesn't dominate before
     any interesting structure can be observed.

2. **Single-particle branching is capped at b≤1 for any Q** (proven, not just
   observed). This means all population growth comes from pairing. Any
   future variant that wants sustained growth without heavy initial diversity
   needs either (a) a revised single-particle rule, or (b) initial populations
   large/dense enough that pairing dominates from generation 1 — note changing
   (a) would be a genuine rule modification and should be flagged explicitly
   as such, not silently folded into "the same model."

3. **The aggregate map's only nonlinearity is a small parity/bookkeeping layer**
   over a bounded state space; the bignum part is affine. If the next
   experiment wants to probe actual hardness, the target should be this
   bookkeeping layer itself — e.g., does the *sequence of pairing decisions*
   (not the multiplicities) encode something non-trivial to invert? This
   wasn't tested here.

4. **No seed-to-population encoding (`G`) exists.** Before any claim about a
   256-bit construction can be meaningfully tested, `G` needs to be defined
   explicitly (and flagged as a new, reviewable addition to the model, not
   inferred).

5. Consider running an actual algebraic attack (e.g., a Gröbner-basis solve on
   a small instance's defining equations) rather than only brute force —
   brute force at 128 elements proves nothing about a 256-bit domain; a
   real test would attempt the same kind of attack tooling used against MQ
   schemes (per the parallel discussion in this conversation about Rainbow /
   MinRank).
