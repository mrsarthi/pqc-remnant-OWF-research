## GO / NO-GO

### 1. Verdict

**KILL** for this time-remnant mechanism as a proposed addition to LWE/MLWE.

### 2. One-paragraph explanation

The remnant layer is public deterministic computation applied to an actual LWE
sample. In the exhaustive toy audit, every construction was defeated by an
any-valid-input search, while the remnant variants either preserved the LWE
information or discarded information and created more collisions. Intermediate
noise changed the distribution but did not produce a demonstrated new inverse
problem. Additional complexity was observed, but no cryptographic advantage.

### 3. What was established

The relation was genuinely `b=As+e mod q`; randomness and hidden noise vectors
were explicit in the input domain; pruning and coupling were public. The
remnant output is a deterministic function of the LWE sample and public rules.

### 4. Strongest attack

Exhaustive any-valid-input enumeration, with exact forward verification,
succeeded on every tested observation and variant.

### 5. Scaling

Only λ=2,3,4 were exhaustively feasible. Work scales with the explicitly
enumerated hidden domain, approximately `2^λ·3^λ·3^λ` here. This is a toy
correctness sweep, not a security estimate.

### 6. Did intermediate noise matter?

It changed output collisions and preimage multiplicities, but no computational
hardness was demonstrated. It is still public-rule processing of explicit
noise variables.

### 7. Did time-remnants contribute beyond LWE/MLWE?

No evidence. They changed representation and information loss, not the core
hardness assumption.

### 8. Can the layer be reduced/eliminated?

Yes: compute the LWE sample `b`, then apply the public remnant map. The layer is
an efficiently evaluable post-processing function. A formal security reduction
is not claimed, but no new hardness assumption is identified.

### 9. Best argument for continuing

Only a narrowly specified larger experiment could test whether a deliberately
non-invertible observation creates a useful reduction; this campaign provides
no positive evidence for that direction.

### 10. Best argument against continuing

The mechanism is deterministic public wrapping, creates severe output collapse
in several variants, and has a complete any-preimage attack at tested sizes.

### 11. Exact unresolved question

No unresolved question justifies continuation of this construction. Large-scale
LWE security remains the ordinary LWE question, not a demonstrated remnant one.

### 12. Recommendation

Stop this branch. Preserve the raw data and redirect effort to established
LWE/MLWE constructions or a genuinely new hardness assumption with a precise
security game.
