# Results

The corrected exhaustive sweep covered λ=2,3,4 and all 11 declared variants.
The hidden domain includes binary secret `s`, LWE error `e∈{-1,0,1}^λ`, and
the explicitly modeled extra-noise vector `z∈{-1,0,1}^λ`.

Every row had any-valid-input attack success 1.0 because exhaustive enumeration
was complete. Plain LWE had 36, 216, and 1296 distinct observations at λ=2,3,4
respectively, with one valid triple per observation in these toy instances.
The remnants-only variant collapsed to one observation at all three sizes.
Coupling-only collapsed to two, two, and one observations. The all-mechanisms
variant had 15, 143, and 841 observations, with maximum preimage counts 5, 21,
and 106.

Intermediate-noise produced 8, 31, and 64 observations; pruning-only produced
10, 53, and 63. These are information-profile changes, not evidence of harder
inversion. The exhaustive work is the complete hidden-domain size, so the
experiment does not support an asymptotic claim.

The remnant transformation is public deterministic post-processing of `b`.
Thus the candidate does not establish a new hardness assumption. It either
preserves information and leaves an LWE instance, or aggregates information
and increases ambiguity. No meaningful advantage over plain LWE was measured.
