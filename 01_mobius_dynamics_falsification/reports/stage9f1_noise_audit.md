# Stage 9F.1 — Noise and pruning correctness audit

Status: completed.

## Pruning

Pruning was not active in Stage 9F. The Stage 9F path calls the aggregation
function without a pruning predicate. Therefore every parent generates exactly
two children, eliminated particles are zero at every generation, and the
population doubles from 2 to `2*2^t`. The noise campaign did not test the
original branch-and-prune concept; it tested output noise over an unpruned
branching process.

## Exact noiseless enumeration

All 64 inputs at `N=4` were enumerated. For every tested output function—count,
position sum, velocity sum, orientation counts, modular vector, and polynomial
moments—there was exactly one distinct output with preimage multiplicity 64.
Thus every input really does produce the same observation under the current
aggregation/output path.

This is not an approximate-verifier artifact. The output functions are
computed from the aggregate and are invariant across the current two-particle
input distribution. Consequently B=0 already accepts all 64 inputs.

## Noise mathematics

Bounded noise samples an integer independently in `[-B,B]` and reduces each
coordinate modulo 257. Verification uses per-coordinate centered modular
distance `min((a-b) mod q, q-((a-b) mod q)) <= B`. The original input is always
a valid approximate preimage because its exact observation differs from the
noisy observation by the sampled error. Exact preimages require equality to the
noiseless observation; approximate preimages use the tolerance predicate.

The audit independently checks the bound, candidates examined, original
validity, random-guessing rate, and exhaustive success for B=0,1,4.

## Bug found

The Stage 9F original-state metric compared the sampled `DState` pair against
tuple encodings returned by the exhaustive attack, so it reported zero even
when the original state was among the valid candidates. That metric is invalid;
the any-preimage result remains correct. The audit does not modify prior files.

## Conclusion

The 64-candidate result is caused by a fully invariant/too-lossy observation
path combined with inactive pruning. Noise adds no meaningful cryptanalytic
difficulty; it preserves or enlarges an already complete preimage set. The next
experiment must first correct the state representation and explicitly activate
the previously specified pruning rule before drawing scaling conclusions.
