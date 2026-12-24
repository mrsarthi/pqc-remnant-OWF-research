# Compact Population + Particle Interaction v2 — Report

All results below are experimentally produced by `source_code.py`, implementing
the spec exactly as given (no transition-rule modifications). Raw data is in
the accompanying CSVs and `interacting_compact_v2_results.json`.

## 1. Did explicit and aggregate simulations match exactly?

**Yes.** Verified on X = 8, 16, 32, 64, 128, 256, 512 (P0=(0,+1,13,0), 8 generations,
N=8, Q=63, D_MAX=24). Full state→multiplicity maps were compared, not just totals.
All 7 cases matched exactly. See `exactness.csv`.

## 2. Can the system process populations up to 2^256 symbolically?

**Yes, trivially.** For k = 16, 32, 64, 128, 192, 256 (identical-seed population,
12 generations), runtime was ≈0 seconds in every case and the number of distinct
states stayed capped at exactly **40** regardless of population magnitude. See
`scaling.csv`. This is expected, not surprising: the state space itself
(u,s,z,d) is bounded (at most 8×2×64×25 = 25,600 possible states), so the
aggregate representation's cost depends only on *how many distinct states are
reachable*, never on the population count. Big-integer arithmetic on the
multiplicities is cheap; this is the entire source of "compactness."

## 3. Does compactness survive diverse populations?

**Yes.** Spreading the population across all 1024 possible (u,s,z,0) states and
scaling to k up to 256 (12 generations): distinct states peak at 1024 (the
starting diversity) and *fall* to 297 by the final generation, for every k
tested. See `spread.csv`. Diversity does not break compactness here, because
the reachable state space is still bounded by the same 25,600-state ceiling.

## 4. Does the interaction genuinely couple particles?

**Yes, demonstrably.** Comparing the interacting system against an
independent-particle baseline (identical branching rule, no pairing) starting
from the same seed (P0, k=16/64/256, 12 generations):

- **Independent baseline:** population drops to **0 after a single generation**
  for every k tested. This seed's single-particle rule yields b=0 children
  (z=13 is below the single-particle branching threshold), so with no pairing
  the lineage is immediately extinct.
- **Interacting version:** survives all 12 generations with a large surviving
  population (e.g., at k=256, final population is still a ~1272-bit number).

This is a clean, unambiguous demonstration that pairing materially changes the
dynamics — not a subtle statistical difference, but the difference between
instant extinction and long-term survival. See `experiment_f` output.

## 5. Can aggregate evolution be represented by a small recurrence?

**Partially — and this matters a lot.** The aggregate step is *not* a fixed
linear map `c_{t+1} = M·c_t`: the number of same-state pairs is `floor(count/2)`
(a non-linear function of each count), and cross-state carry pairing depends on
the *parity* of each count, not the count itself.

However: conditioned on fixing the parities of all per-position counts, the
*pairing structure* (which state-pairs interact, and how many same-state pairs
form) becomes affine in the multiplicities. In other words:

- The genuinely nonlinear part of the system is a **small, bounded combinatorial/parity
  bookkeeping layer** over the state space (at most a few thousand elements).
- The **bignum arithmetic** on population counts is, conditional on that
  bookkeeping, just affine scaling.

This directly explains why Experiment B/C scaled to 2^256 with zero
difficulty — the part of the computation that looks intimidating (populations
of astronomical size) is actually the easy part. The part that could in
principle be hard (tracking exactly which states interact with which) is
small and already fully computable in the aggregate simulator.

## 6. Can an attacker find any valid preimage efficiently in the toy system?

**Yes — trivially, and for a stark reason.** Running all 128 possible
single-particle initial states (N=4, Q=15) for 6 generations:

- **All 128 of them collapse to the exact same final output** (total
  population extinction). `max_preimages = 128` out of 128 inputs tested —
  the map is a **constant function** at this generation count. See
  `tiny_inversion.csv`.
- A supplementary scan across generation counts shows a monotonic collapse:

  | generations | distinct outputs (of 128 inputs) |
  |---|---|
  | 1 | 41 |
  | 2 | 25 |
  | 3 | 17 |
  | 4 | 9 |
  | 5 | 5 |
  | 6 | 1 |

- A concrete brute-force any-preimage attack (O(|domain|) = 128 evaluations,
  implemented in `experiment_e`) trivially finds a valid preimage for both the
  degenerate (gen=6) target and a non-degenerate (gen=4) target with only 1
  true preimage among the 128 candidates. Full break at this scale.

**Root cause, identified structurally (not just empirically):** the
single-particle branching formula `b = min(2, floor(2z/(Q+1)))` can
**never reach 2 for any value of Q**, because z ≤ Q implies
2z/(Q+1) < 2 always. So an isolated particle can produce at most 1 child —
never 2. Net population growth is possible *only* through pairing, which
requires two particles landing on the same position. In the small N=4 cycle,
collisions are rare enough, and single-particle offspring limited enough, that
nearly every lineage dies out well before generation 6. This is a scale/geometry
artifact of this parameterization, not evidence about the system's behavior at
larger N or Q (where Experiment A/B/C show much more active populations) — but
it is still an important discovered limitation of the formulas as specified.

## 7. What is the strongest structural attack discovered?

Two, of different character:

1. **Brute-force domain enumeration** on the small inversion audit — completely
   breaks "any preimage" at this toy scale (trivial, expected at 128-element
   domains; says nothing about a hypothetical 2^256-domain construction).
2. **The b≤1 single-particle ceiling** — a genuine, provable structural
   property of the model (not an attack on cryptographic hardness per se, but
   a dynamical-systems fact that explains why extinction dominates at small
   N/Q and why only interaction drives growth).

No attack was found against the *aggregate representation's compactness* — it
holds up to 2^256 and under heavy state diversity. No evidence either way was
found on whether a hypothetical large-domain (256-bit seed) version of this
system would resist structural inversion — that question was **not tested**,
because (per the prompt) the seed-to-population encoding `G` is undefined.

## 8. What remains unresolved?

- **No seed encoding (`G`) is defined.** There is no 256-bit input/output
  construction to attack or defend. Everything tested here operates on
  hand-chosen initial populations, not on a committed bit-string input.
- Whether the *generic* (large N, Q, D_MAX) aggregate map has any exploitable
  algebraic structure beyond the parity/pairing bookkeeping described in §5 is
  unresolved — we identified the bookkeeping is small and the arithmetic is
  affine conditional on it, but did not attempt a full algebraic/Gröbner-style
  attack on a committed instance (no instance to attack exists yet).
- Whether a different, larger-domain parameterization would avoid the
  extinction collapse seen in the small audit is unresolved.
- Discarded-children counts were tracked (see `scaling.csv` / `spread.csv`)
  but not separately analyzed for structural leakage (e.g., does the discard
  pattern alone reveal information about inputs?) — flagged as a
  limitation, not evaluated.

## Experimentally demonstrated facts vs. conjectures

**Demonstrated (by direct computation, reproducible from `source_code.py`):**
- Explicit/aggregate exactness across all tested cases.
- Compactness at population 2^256 (bounded distinct-state count, near-zero runtime).
- Compactness survives 1024-way initial diversity.
- Interaction is load-bearing (independent baseline goes extinct; interacting
  version does not).
- Total output collapse (128→1) in the small inversion audit at 6 generations.
- The b≤1 single-particle ceiling (a provable arithmetic fact about the
  formula, confirmed computationally for representative Q values and provable
  algebraically for all Q).
- A working brute-force any-preimage attack at toy scale.

**Conjectures / unverified (explicitly not claimed as fact):**
- Whether the full-scale (N=8, Q=63) aggregate map resists *any* structural
  inversion technique beyond brute force — **not tested**, no attack attempted
  at that scale beyond the parity/affine-structure observation in §5.
- Whether any future seed-encoding `G` could produce a meaningfully hard
  inversion problem — **entirely open**, no construction exists yet.
- Whether this system has any value as a cryptographic primitive — **no
  evidence either direction**; see final verdict.

## Final verdict

**B — Interesting dynamical system, no cryptographic evidence.**

Rationale:
- Not "A: structurally broken" outright, because the large-scale aggregate
  representation (N=8, Q=63) was never actually attacked — the only concrete
  break (brute force) was against a deliberately tiny toy instance explicitly
  built for that purpose, where total collapse was found.
- Not "C" or "D", because no evidence of a hard-search structure, let alone a
  plausible cryptographic primitive, was produced. The only structural finding
  (affine-conditional-on-parity) points toward tractability, not hardness.
- The genuinely interesting result is methodological: the system is a clean
  example of compact exact aggregate simulation of a particle system (useful
  as a modeling technique), and the small-scale inversion audit is a clear,
  concrete illustration of "many-to-one is not hardness" — the map didn't just
  have collisions, it fully collapsed to a constant function, which is about
  as decisive a counter-example to "this looks hard" as you can get.

Do not treat anything here as evidence this construction is one-way, secure,
or post-quantum-resistant. No claim of that kind is supported by this data.
