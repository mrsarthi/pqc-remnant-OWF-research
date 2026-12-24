# Research selection policy

This policy was adopted after the user asked us to avoid spending time on ideas that merely sound plausible, while testing any idea that has even a small but credible chance of working.

## A candidate is eligible for testing only when all are present

1. **Concrete object:** an explicit function, state space, transition rule, graph rewrite, or mathematical construction.
2. **Causal mechanism:** a clear explanation of which mathematical property could help inversion resistance. Metaphors such as “hidden history,” “chaotic,” or “complex topology” are not mechanisms by themselves.
3. **Distinctive hypothesis:** a prediction that could separate the idea from a known construction or trivial encoding of a Boolean circuit / SAT / CSP / cellular automaton problem.
4. **Falsification test:** a small test, theorem check, reduction, or attack that can reject the idea early.
5. **Relevant measurement:** measure the property the claim concerns. For a hardness claim, collision counts alone are not a hardness measurement.
6. **Literature/novelty check:** search for the same mathematical construction and known attacks before investing in larger experiments.

## How to interpret “slightest chance”

A small probability of success is enough to justify a test **when a concrete mechanism exists**. A vague analogy or generic possibility is not enough. We should prefer cheap, decisive tests first, then scale only if the result survives.

## Stop rules

Stop or sharply downgrade a candidate when:

- it is exactly a known model with no meaningful new mechanism;
- the proposed hardness reduces immediately to a familiar worst-case problem without an average-case bridge;
- the state transition is obviously or experimentally easy to invert;
- the output loses information but any-preimage search remains easy;
- increasing parameters only increases output collapse or representation size;
- the claimed advantage is merely hidden internal state that an attacker can recompute from a candidate input.

## Evidence labels

- **Proven:** established by a proof under stated assumptions.
- **Experimentally supported:** reproduced measurements support a limited finite claim.
- **Plausible:** has a mathematically coherent mechanism but no discriminating evidence yet.
- **Speculative:** analogy or intuition without a sufficiently precise mechanism.
- **Disproven:** contradicted by a proof or a valid experiment for the exact tested claim/model.

A failed toy construction does not automatically disprove an entire mathematical field. Record the exact scope of every negative result.


## Additional stop rule from the planted locked-CSP results

A rewrite process that merely samples a known hard CSP does not by itself create a new rewriting-based hardness mechanism. Before expanding such a sampler, require evidence that (a) its output distribution matches a mathematically analysed ensemble, or (b) the rewrite process imposes a genuinely new global inverse condition not reducible to the same CSP. An unproved switch-chain mixing assumption is not sufficient.
