# 0. GOVERNING ROADMAP FROM CURRENT CONSTRUCTION TO QUANTUM-SECURE ED25519 ALTERNATIVE

**Superseded by Section 51 audit table (2026-12-26).** Use Section 51.3 for reconciled Step statuses and Section 51.4 for corrected reproducibility paths.

This section is the current governing roadmap for all remaining mathematical, cryptographic, implementation, and publication work. It takes priority over older assumptions and prototyping goals. Any claim or priority that conflicts with this section must be marked unresolved or corrected.

# **Roadmap: from the current construction to a quantum-secure Ed25519 alternative**

Our original goal was not merely to invent a map that appears sequential. It was to build a **complete digital-signature scheme** that aims for the practical simplicity, compactness, and speed of Ed25519, while remaining secure against quantum-capable attackers.

That means we have two distinct jobs:

1. **Establish that the mathematical core has a defensible quantum-hardness basis.**
2. **Build and prove a signature scheme around that core, then demonstrate that its keys, signatures, and performance are practical.**

We have made progress on the first job, but we have not completed it. And even a successful result on the first job would not automatically give us a secure signature scheme.

The central unresolved mathematical question is still:

$$
\boxed{\text{Can a quantum attacker compute }F_A^T(x)\text{ in }o(T)
\text{ online depth, with polynomial resources?}}
$$

We have not found such an attack, but we also have not proved that one cannot exist. That distinction must remain explicit.

## **1. Where the research actually stands**

The current L1 candidate is:

$$
F_A(x)=-A\,G^{-1}(x)\pmod{2^\ell},
\qquad q=2^\ell,\quad k=n\ell.
$$

The work has established some useful facts, but not quantum security:

Area | Current status

Exact relationship between the two function orientations | **PROVEN** algebraically

Pair-collision probability for distinct inputs | **PROVEN**

Several random-function-like graph statistics | **EXPERIMENTALLY SUPPORTED**, not equivalence to a random function

Exact-binary sequentiality | **CONJECTURAL / UNPROVEN**

Classical attack work | Substantially investigated; no successful general break established in the tested classes

Quantum Grover, walk, MITM and basic composition attacks | No concrete sublinear-depth attack found

Quantum preprocessing and online depth compression | **STEP 4 SUBSTANTIALLY EXHAUSTED — no concrete polynomial-resource shortcut found; sequentiality remains unresolved**

Complete quantum-secure TLP | **NOT ESTABLISHED**

Complete digital-signature scheme | **NOT YET DESIGNED or established**

The next quantum attack is not simply “try another adder.” We need to analyze the *complete reversible computation*, including the history and workspace required because $F_A$ is not assumed to be injective. The earlier arithmetic work did not establish a sublinear-depth attack or a lower bound.

CONTEXT(1).md

One important separation: the Time Remnant/L2 mechanism has been rejected as an independent source of computational hardness. It should not be used to support the quantum-security claim for L1. Concealment may remain a separate protocol feature, but it does not repair L1's open security assumption.

CONTEXT(1).md

## **2. Finish the mathematical foundation**

These are the remaining steps for the current L1 candidate, in order.

### **Step 1 — Freeze the exact mathematical construction**

We need one unambiguous specification containing:

- The domains and dimensions of $A$ and $x$.
- How $A$ is sampled and how it is represented.
- The exact binary decomposition $G^{-1}$.
- The modulus $q=2^\ell$.
- The iteration count $T$.
- The exact input and output of the sequential function.
- The permitted parameter ranges, excluding degenerate cases such as $\ell=1$.
- The security parameter and input distribution.

We have already resolved the orientation relationship algebraically. We must preserve that result, but it does not establish sequentiality.

**Completion condition:** An independent implementation can reproduce the exact mathematical function and its test vectors.

### **Step 2 — Freeze the quantum attacker model — DONE**

The attacker must be assumed to know the construction and all public parameters.

The model must explicitly allow:

- Classical and quantum preprocessing.
- Arbitrary feasible preprocessing of the public matrix.
- Persistent memory and quantum advice, where permitted by the model.
- Massive classical and quantum parallelism.
- A fresh challenge arriving after preprocessing.
- Multiple challenges and possible reuse of preprocessing.
- Time-space trade-offs and success probabilities.

Our preferred direction is the instance-carried matrix construction:

$$
g(A,x)=(A,F_A(x)),
$$

with a fresh random $A$ per puzzle and $A$ preserved through the iteration.

We still need to audit this against the actual reusable TLP construction. It is a way to address fixed-matrix preprocessing, not an established security result.

**Completion condition:** A formal security game specifies exactly what the attacker receives, when it receives it, and what counts as a successful shortcut.

**Status:** DONE — frozen as Section 35.1–35.3. Model A and Model B are explicitly defined, along with attacker capabilities, resource accounting, and the criterion for a quantum shortcut.

### **Step 3 — Finish the complete reversible quantum-circuit representation**

This is our next major mathematical task.

The target is:

$$
O_{F_A^T}:
|x\rangle|z\rangle
\longmapsto
|x\rangle|z\oplus F_A^T(x)\rangle.
$$

We must construct and account for the complete circuit, including:

- Every iteration.
- All intermediate states.
- Partial sums and carry registers.
- Temporary values and garbage.
- Fan-out and uncomputation.
- Ancillas, routing and memory.
- Total circuit size and online depth.

The non-injectivity issue matters: we cannot simply assume that

$$
|x\rangle\longmapsto |F_A(x)\rangle
$$

is a valid reversible quantum operation. The computation must preserve the input or retain enough history.

**Completion condition:** We have a correct, fully accounted reversible computation of the actual endpoint, not merely a fast implementation of one arithmetic operation.

### **Step 4 — Complete the quantum-preprocessing attack — DONE**

Once Step 3 is finished, we attack the complete circuit.

The investigation should cover:

1. Quantum cascade compression and preprocessing.
2. Reversible pebbling and history-management strategies.
3. Quantum dynamic programming.
4. Alternative state encodings and representations.
5. Block composition and intermediate transformations.
6. Quantum time-space trade-offs.
7. Multi-instance and shared-parameter attacks.
8. Any technique that could produce a sublinear-in-$T$ online computation.

The decisive attack target remains:

$$
D_{\mathrm{online}}(T)=o(T)
$$

with polynomial circuit size, preprocessing, storage and a meaningful success probability.

We have already investigated many simpler approaches. We should not repeat them without a new mathematical reason.

**Completion condition:** Either we discover and understand a real shortcut, or we finish a rigorous applicability audit of the relevant known attack families. The absence of an attack is not itself a lower-bound proof.

**Status:** DONE — substantially exhausted as Section 33. The fixed-A preprocessing and reverse-graph attack families were investigated, but no concrete polynomial-resource o(T) endpoint shortcut was found. This is an attack-search result, not a proof of sequentiality.

### **Step 5 — Establish the actual sequentiality assumption — DONE**

This is the most important theoretical gate.

We need to establish exactly what assumption we are relying on:

- Exact-binary endpoint sequentiality.
- SIS-Seq trace-finding hardness.
- Any relationship between the two.

These are distinct security games. Recovering a complete binary execution trace being difficult does not automatically prove that computing the endpoint is difficult.

We need either:

**Option A:** A reduction from our endpoint-sequentiality problem to an established problem with credible quantum-hardness evidence.

**Option B:** An explicit, carefully defined quantum sequentiality assumption for our exact-binary function, supported by the literature review and independent cryptanalysis.

Option B could support a conditional security claim, but it would remain an assumption—not a proven mathematical lower bound.

**Completion condition:** We can write down the assumption precisely, identify its evidence and limitations, and prove that our construction actually satisfies the conditions required by it.

**Status:** DONE — the strongest defensible result is the explicit exact-binary endpoint-sequentiality assumption, subject to a separate formal reduction or assumption-based security argument. The limitation remains explicit: Step 4's attack-search exhaustion and the existing evidence do not prove a lower bound or that no unknown quantum, algebraic, or structural attack exists.

### **Step 6 — Select and justify security parameters — IN PROGRESS**

Only after the previous steps should we finalize:

- $n,\ell,q,T$.
- Matrix distributions.
- Per-puzzle randomness.
- Classical preprocessing costs.
- Quantum preprocessing costs.
- Quantum online costs.
- Multi-instance security.
- Security margins and parameter scaling.

We need to account for the strongest known attacks, not just the cost of directly evaluating the function.

**Completion condition:** A concrete parameter set has a defensible security estimate, with assumptions and attack costs documented.

## **3. Finish the post-quantum chained TLP**

This is the construction we have actually been developing around L1. It is a time-lock/future-disclosure mechanism, not yet a signature algorithm.

The remaining protocol work is:

### **Step 7 — Prove compatibility with the TLP construction**

We need to show that the exact-binary sequential function satisfies the output-only sequentiality requirement of the selected lattice TLP compiler.

We must separately analyze:

- Puzzle generation.
- Puzzle solving.
- Reusable garbling or SRE.
- Completeness and soundness.
- Hiding of the locked information.
- Quantum security of the complete puzzle.

The sequentiality of a mathematical function does not automatically prove the security of the compiler that uses it.

### **Step 8 — Complete multi-bit key release**

The current proposal uses independently randomized one-bit lattice puzzles to protect a stage key.

The proposal must be formally checked for:

- Correct multi-bit composition.
- Independence of puzzle instances.
- Randomness reuse.
- Correlated-input attacks.
- Partial puzzle-solving attacks.
- Candidate-key testing.
- Quantum multi-instance attacks.

The existing individual-link TLP-plus-AEAD proof sketch is conditional. It does not establish the security of the entire chain.

CONTEXT(1).md

### **Step 9 — Prove the complete chain remains sequential**

This is a separate and essential proof.

Our intended architecture is:

$$
\text{Stage}_1
\rightarrow
\text{Stage}_2
\rightarrow
\text{Stage}_3
\rightarrow \cdots
$$

Each stage reveals the information needed to access the next stage.

We must show that an attacker cannot obtain a later stage through:

- Preprocessing.
- Parallel solving of future puzzles.
- Predicting future random values.
- Recovering future puzzle bundles.
- Exploiting shared parameters.
- Reusing work across stages.
- Exploiting metadata or ciphertext structure.

We must prove the next puzzle bundle remains hidden until its preceding stage unlocks.

### **Step 10 — Prove the complete cryptographic composition**

The complete chain needs a security argument covering:

- AEAD confidentiality and integrity.
- Key commitment.
- Fresh nonces and stage-specific associated data.
- Domain separation.
- Independent stage keys.
- Future-stage metadata concealment.
- Partial-function failures.
- Classical and quantum attackers.

The key question is whether the complete composed protocol preserves the intended sequential delay—not merely whether one individual link is secure.

### **Step 11 — Implement and independently validate the TLP**

We then need a complete prototype with:

- Reproducible parameter generation.
- Independent implementations of critical operations.
- Known-answer test vectors.
- Correctness and malformed-input testing.
- Memory and performance measurements.
- Failure and recovery handling.
- Security review of the implementation.

**At the end of Steps 1–11**, we could potentially describe the result as a *quantum-resistant chained TLP under a stated quantum sequentiality assumption*, provided the reductions and composition proofs succeed.

We could not yet call it an Ed25519 alternative.

## **4. The missing major step: create an actual signature scheme**

This is where I need to be especially clear.

**Our current TLP work does not automatically produce a digital-signature algorithm.**

A time-lock puzzle delays access to information. A digital signature proves that the signer possesses a secret corresponding to a public key and has authorized a particular message.

Those are different cryptographic functions.

Even proving that $F_A^T(x)$ is quantum-sequential would not automatically give us:

- A private signing key.
- A public verification key.
- A signing algorithm.
- A signature format.
- A security proof against signature forgery.

This is a substantial design stage that remains ahead of us.

### **Step 12 — Define the signature architecture**

We need to design three algorithms:

$$
\operatorname{KeyGen}(1^\lambda)\rightarrow(pk,sk)
$$
$$
\operatorname{Sign}(sk,m)\rightarrow\sigma
$$
$$
\operatorname{Verify}(pk,m,\sigma)\rightarrow\{0,1\}.
$$

We must determine precisely:

- What the private key represents.
- How the public key is generated.
- What mathematical relationship the verifier checks.
- How a signature is generated efficiently.
- How message hashing is incorporated.
- Whether signing requires randomness.
- Whether the scheme is deterministic or randomized.
- What public parameters must be distributed.

Most importantly, **the signing operation must not require solving the TLP's expensive sequential puzzle every time**, unless we can demonstrate that the resulting signing speed is still practical.

### **Step 13 — Define the signature security game**

The scheme must resist existential forgery under chosen-message attacks.

In practical terms, an attacker should be able to:

1. Obtain the public key.
2. Request signatures for messages of its choice.
3. Analyze all returned signatures.
4. Attempt to create a valid signature for a new message.

We must establish security against both classical and quantum attackers.

The proof must account for adaptive queries to the signing algorithm, multiple users, and any quantum random-oracle assumptions if we use hash functions in that way.

### **Step 14 — Connect forgery resistance to the mathematical hardness**

This is the central signature-theory requirement.

We need a reduction of the form:

$$
\text{Successful quantum forger}
\Longrightarrow
\text{Successful solver of the underlying hard problem}.
$$

The underlying problem could involve our lattice construction, an appropriate SIS-style relation, or another well-defined problem. We must not assume that the sequentiality assumption alone provides this result.

The reduction must identify:

- The exact hardness assumption.
- The attacker's capabilities.
- The reduction's success probability.
- The loss in security.
- Any random-oracle or other auxiliary assumptions.

A signature scheme can be based on a quantum-hard mathematical problem without that problem being our sequential function. What matters is that the scheme's forgery security has a correct proof.

### **Step 15 — Complete cryptographic correctness and safety analysis**

Before considering the signature scheme finished, we need to check:

- Public-key binding.
- Signature malleability.
- Message substitution.
- Replay and cross-protocol issues.
- Randomness failures.
- Secret-key recovery.
- Chosen-message attacks.
- Multi-user attacks.
- Side channels.
- Fault attacks.
- Key-generation bias.
- Serialization ambiguity.
- Verification edge cases.

We also need to prove that the secret key cannot be recovered from public information or signatures using the relevant classical and quantum attacks.

### **Step 16 — Decide whether L1 is actually useful to the signature scheme**

There are three possible outcomes:

**A. Direct signature construction:** We discover a valid way to use L1 as the basis of an efficient signature scheme.

**B. Supporting primitive:** L1 provides a useful component, but a separate signature construction is needed.

**C. Separate projects:** L1 remains a potentially useful TLP, while the Ed25519 alternative needs a different mathematical foundation.

We must be willing to choose C. The original goal is a practical signature algorithm, not forcing every research discovery into one construction.

## **5. Achieve the Ed25519-like size and speed**

This is a separate engineering and optimization target, not something a security proof automatically gives us.

### **The baseline we are trying to match**

**Ed25519**

Target

# **32 B**

Private seed

# **32 B**

Public key

# **64 B**

Signature

Sizes specified in RFC 8032.

IETF Datatracker+1

[RFC 8032 — EdDSA specification](https://datatracker.ietf.org/doc/rfc8032/?utm_source=chatgpt.com)

For comparison, the NIST-standardized ML-DSA-44 has a 1,312-byte public key and a 2,420-byte signature. Its expanded private-key representation is 2,560 bytes, although a 32-byte seed can be stored to regenerate it.

NIST Publications+1

[NIST FIPS 204 — ML-DSA standard](https://nvlpubs.nist.gov/nistpubs/fips/NIST.FIPS.204.pdf#page=26)

That comparison shows how demanding our size goal is. Matching Ed25519's compactness while achieving post-quantum security is not something we should assume will be possible.

### **Step 17 — Establish explicit size targets — DONE**

Our aspirational target should be:

Component | Ed25519 target

Private seed | 32 bytes

Public key | 32 bytes

Signature | 64 bytes

Every byte must be counted, including:

- Public parameter encodings.
- Matrix seeds or descriptions.
- Nonces and salts.
- Hash outputs.
- Proofs or auxiliary commitments.
- Signature metadata.
- Any information required to verify the signature.

We cannot claim a 32-byte public key if the verifier also needs a large uncounted public parameter file.

If exact Ed25519 sizes prove infeasible, we should publish the smallest defensible alternative rather than quietly changing the target.

**Status:** DONE — the aspirational targets are frozen as 32-byte private seed, 32-byte public key, and 64-byte signature. Any public parameters or verifier inputs must be counted separately.

### **Step 18 — Optimize and benchmark**

We need separate measurements for:

- Key generation.
- Signing.
- Verification.
- Public-key generation and loading.
- Memory consumption.
- Code size.
- Latency and throughput.
- Performance across different message sizes.

The comparisons must use the same hardware, compiler settings, message lengths and measurement methodology.

At minimum, benchmark against:

- Ed25519.
- ML-DSA-44.
- A suitable hash-based post-quantum signature baseline.
- Any credible compact post-quantum signature candidate that survives our correctness and security checks.

The primary question is not whether one microbenchmark looks fast. It is whether the complete signing scheme is practically competitive.

### **Step 19 — Optimize without weakening security**

Only after the construction and its assumptions are fixed should we optimize:

- Matrix representation and generation.
- Arithmetic.
- Hashing.
- Memory usage.
- Verification paths.
- Serialization.
- Parallel execution.
- Constant-time implementation.

Any optimization that changes the mathematical relation must be revalidated. We cannot trade away security to reach a size or speed target.

## **6. Independent verification and final security claim**

### **Step 20 — Independent cryptanalysis**

Before making a serious post-quantum claim, the construction needs scrutiny beyond our own experiments.

We should have independent reviewers try to:

- Break the underlying hardness assumption.
- Find a classical shortcut.
- Find a quantum shortcut.
- Break the TLP composition, if retained.
- Forge signatures.
- Recover secret keys.
- Exploit implementation leakage.
- Find parameter or distribution weaknesses.

The reviewers should receive a complete specification and reproducible artifacts—not just our conclusions.

### **Step 21 — Formal proof and reproducibility package**

The final research package should contain:

- The complete mathematical specification.
- The attacker models.
- The security assumptions.
- Formal reductions and proof documents.
- All known attacks and failed approaches.
- Parameter justification.
- Reproducible test vectors.
- Independent implementation results.
- Benchmark results.
- Security limitations.

Negative results must stay in the record. We should not erase attacks that were ruled out or experiments that invalidated earlier claims.

### **Step 22 — Peer review and standardization consideration**

A serious cryptographic construction needs independent expert scrutiny and publication.

Standardization is not a mathematical prerequisite for a conditional security theorem, but it is an important step toward broad trust and adoption.

## **7. What would let us claim success?**

There are three separate milestones. We should not merge them.

## **Milestone A — Quantum-resistant mathematical core**

Not achieved

We have an exact candidate and meaningful attack work, but exact-binary quantum sequentiality remains conjectural. We need the formal attacker model, preprocessing audit, and a defensible assumption or reduction.

## **Milestone B — Quantum-resistant chained TLP**

Not achieved

We need the compiler compatibility proof, multi-bit and AEAD composition, complete chain-sequentiality proof, and quantum security analysis.

## **Milestone C — Ed25519-class post-quantum signature**

Not achieved

We need a genuine signature construction, a quantum EUF-CMA security proof under explicit assumptions, safe parameters, compact keys and signatures, and practical benchmarks.

The strongest honest final security statement would look something like:

> The signature scheme is existentially unforgeable against polynomial-time quantum adversaries, under the explicitly stated quantum hardness assumption, with the stated security reduction and parameters.

That is a meaningful cryptographic claim. It does not mean we have mathematically proved that no quantum algorithm could ever break the assumption. Cryptographic security claims normally depend on carefully stated hardness assumptions.

## **My recommended order from here**

I would keep the work in this order:

1. **Finish the full history-preserving reversible circuit.**
2. **Complete the quantum-preprocessing attack against that circuit.**
3. **Establish the endpoint-sequentiality assumption and its exact relationship to the TLP.**
4. **Finish and prove the chained TLP composition.**
5. **Design the actual signature scheme around a defensible quantum-hard problem.**
6. **Prove quantum EUF-CMA security.**
7. **Optimize key size, signature size, signing speed and verification speed.**
8. **Obtain independent cryptanalysis and publish the complete result.**

The most important distinction is this: **we are not yet one final benchmark away from an Ed25519 replacement.** We still have one major open mathematical security question for the TLP, and then a separate signature-design and security-proof problem.

I would not abandon the current L1 research. But I would also not let the TLP research quietly become a substitute for the signature scheme we originally set out to build. The final objective remains a compact, fast, independently audited post-quantum signature—not merely a sequential mathematical construction.

---

# MASTER RESEARCH CONTEXT
## Speedster / Time Wrath Architecture and Mathematical Research

**Document version:** 0.10  
**Last updated:** 25 December 2026  
**Purpose:** Persistent research context and decision record; the governing roadmap is in Section 0.

---

# 1. PURPOSE OF THIS DOCUMENT

This document is the authoritative context for the ongoing mathematical and cryptographic research.

Its purpose is to preserve everything important that might otherwise be lost across long conversations:

- The original research objective.
- The Speedster / Time Wrath concept.
- Its intended rules and architecture.
- Mathematical equations once finalized.
- The six mathematical research directions.
- Research methodology and execution strategy.
- Important experimental results.
- Accepted and rejected approaches.
- Current research priorities.
- Unresolved questions and pending decisions.

This is not intended to be a chronological record of every experiment. Detailed scripts, raw data, solver logs, and experiment reports remain in the research folder.

The latest explicitly confirmed decision in this document takes priority over older conversations and historical prototypes.

When information is uncertain, it must remain marked as uncertain rather than being filled in through assumptions.

## 1.1 Evidence classification

Use the following labels:

- **PROVEN:** Established mathematically.
- **EXPERIMENTALLY SUPPORTED:** Supported by reproducible experiments within the tested scope.
- **PLAUSIBLE:** Has a credible mathematical mechanism but insufficient evidence.
- **SPECULATIVE:** An idea without sufficient mathematical justification yet.
- **DISPROVEN:** A specific construction or claim has been defeated.
- **REJECTED:** A research decision not to pursue a particular approach.
- **UNRESOLVED:** Insufficient evidence to reach a conclusion.

A failed implementation does not automatically disprove the broader mathematical idea.

A solver timeout is not an UNSAT result and is not proof of computational hardness.

---

# 2. RESEARCH OBJECTIVE AND STANDARDS

## 2.1 Overall ambition

The broader ambition is to discover a mathematically sound foundation that could eventually support a practical post-quantum cryptographic primitive.

The desired characteristics are inspired by Ed25519:

- Simple construction.
- Compact representation.
- Fast execution.
- Practical implementation.
- Strong security foundations.
- Ideally, a genuinely new source of computational hardness.

The research is exploratory. We do not assume that the Speedster / Time Wrath architecture will necessarily become a cryptographic primitive.

We must be willing to reject it if the mathematics does not support the intended properties.

## 2.2 Research standards

1. Be critical. Do not preserve an idea merely because it is interesting.
2. Prefer mathematical proofs, existing literature, reproducible experiments, and independent cryptanalysis over LLM opinions.
3. Identify prior art before claiming novelty.
4. Test the smallest meaningful version of a hypothesis before scaling it.
5. Assume the attacker knows the entire public construction and its equations.
6. In inversion experiments, the attacker needs **ANY valid preimage**, not necessarily the original planted input.
7. Do not confuse a large number of possible histories with computational hardness.
8. Do not confuse information loss, chaos, branching, or complicated dynamics with one-wayness.
9. Identify structural weaknesses before investing in larger experiments.
10. Preserve negative results and reasons for rejection.
11. Distinguish a known hard mathematical problem from a genuinely new hardness mechanism.
12. Never make a post-quantum security claim without appropriate analysis.

## 2.3 Important cryptographic distinction

A construction is not secure merely because:

- It has many particles.
- It creates a huge number of branches.
- It has chaotic behaviour.
- It loses information.
- It is difficult to visualize.
- Its forward execution looks complicated.
- A solver takes a long time on a small instance.

The actual problem is whether an attacker can efficiently find **any valid input that produces the required public output**.

The forward process must be efficient, and the corresponding any-valid-preimage problem must resist the relevant attacks.

---

# 3. SPEEDSTER / TIME WRATH ARCHITECTURE

## 3.1 Inspiration

The architecture is inspired by the Time Remnants from the DCTV show *The Flash*.

In the show, a Speedster can create a Time Remnant that acts as a decoy. The remnant attracts attackers, allowing the original Speedster to escape.

We want to translate this concept into a mathematical construction.

There is one genuine particle, the **Speedster**, whose objective is to travel from an initial point A to a destination D.

It creates multiple decoys called **Time Wraths** or remnants.

The Wraths are intended to mislead the attackers, while the genuine particle reaches its destination.

The analogy is inspiration only. The mathematical construction must have exact rules and a demonstrable computational property.

## 3.2 Initial paths

Define:

- A: initial position.
- D: intended destination.
- P: genuine intended path on the 2D plane.
- F: false or misleading path on the 2D plane.

The original Speedster initially travels along F rather than immediately taking P.

This allows it to create the Time Wraths before escaping towards D.

The exact mathematical representation of P and F has not been finalized.

## 3.3 Sequential creation of Time Wraths

The creation process follows a chain:

Original → R1 → R2 → R3 → ... → Rn

The original creates R1.

R1 creates R2.

R2 creates R3.

The process continues until the required number of Wraths has been created.

**Confirmed rule: A parent remains active after creating its child.**

The original does not disappear after creating R1.

R1 does not disappear after creating R2.

Every previously created particle continues moving and developing its own future while the creation chain proceeds.

This is an essential property of the architecture.

The number of required Wraths has not been decided. We need a mathematical reason for determining the required number rather than selecting an arbitrary fixed count.

An earlier illustration used one original and five Wraths. Five is illustrative, not a finalized parameter.

## 3.4 Shared history and divergent futures

This is one of the defining properties of the architecture.

When a particle creates a Time Wrath:

1. The new Wrath inherits the history of its parent up to the moment of creation.
2. Both particles therefore share the same past up to that point.
3. Immediately after creation, the new Wrath develops a different future.
4. The parent continues along its own future.
5. The new Wrath can take a different route and eventually mislead the attacker.

The rule applies recursively.

R2 inherits R1's history, which itself contains the history inherited from the original.

Thus, descendants share ancestral history while their futures diverge at their respective creation points.

Whether the common history should be hidden, partially revealed, or publicly represented remains undecided.

We must not assume that hiding history is necessarily useful. We need to evaluate what an attacker can reconstruct from any information we publish.

## 3.5 Signals and false identities

Every apparent candidate sends a signal claiming:

"I am the real one."

The purpose is to make the attacker treat each candidate as potentially genuine and pursue them.

This includes the original Speedster.

The original must not become identifiable simply because it is the only particle that does not emit a signal.

Requirements:

- The original and the Wraths must appear genuine.
- Signals must not disclose the true identity.
- Timing, route behaviour, repeated observations, or stable fingerprints must not reveal the original.
- A public signal-generation rule must not give the attacker an easy way to distinguish the candidates.

The exact signal mechanism has not been decided.

## 3.6 Needle-in-a-haystack strategy

We have discussed two related concealment approaches.

They are intended to work together.

### Strategy A — Disguise the genuine needle as a strand of hay

The genuine Speedster should be indistinguishable from the apparent ordinary candidates.

The attacker should not be able to identify the original simply by inspecting the visible candidates or their signals.

### Strategy B — Plant a fake needle

We deliberately create a convincing false candidate that the attacker believes is the genuine Speedster.

The fake does not reach destination D.

Instead, it leads the attacker somewhere else.

The attacker pursues, captures, or discovers the fake and believes the search has succeeded.

The fake therefore provides a false conclusion to the attacker's search.

The exact mechanism for constructing and identifying this fake needle has not been decided. It may be one of the Time Wraths, but this needs to be specified.

### Combined strategy — Confirmed intention

Both strategies are intended to work together:

1. Make the genuine Speedster indistinguishable from the apparent candidates.
2. Plant a convincing false target.
3. Let the attacker pursue or validate the fake.
4. Meanwhile, the genuine Speedster completely leaves the 2D haystack through the plane-switching mechanism.
5. The attacker may believe it has captured the original, while the genuine particle is already elsewhere.

The particularly interesting possibility is that the original is no longer present in the 2D candidate space when the attacker completes its search.

## 3.7 Plane switching and escape

After the required number of Time Wraths has been created, the original changes course:

1. It leaves the false path F.
2. It takes the genuine path P.
3. It switches from the 2D plane into a 3D plane.
4. Its 3D movement provides a shortcut towards destination D.

The purpose is for the genuine particle to leave the 2D haystack entirely.

The attackers should be occupied with the apparent candidates and false target while the original reaches D through the other plane.

The intended concealment is stronger than merely hiding the original among the 2D candidates: the original eventually leaves that candidate space altogether.

### Security requirement

The mathematical rules must prevent the attacker from identifying or reproducing the plane transition in time to intercept the original.

A publicly known deterministic transition does not automatically provide security. If the attacker can execute the same transition computationally, the original has no special advantage.

We need to investigate whether there is a genuine mathematical asymmetry, rather than relying on the physical analogy of pursuers being confined to a plane.

The exact plane-switching equations have not been recovered or finalized.

## 3.8 Attacker model

Assume the attacker:

- Knows the complete public construction and mathematical rules.
- Can observe the public outputs and available signals.
- Can simulate the forward process.
- Can create as many pursuers as we create Time Wraths.
- Can search for any valid explanation or preimage.
- Can exploit common histories, repeated observations, state compression, branching, or other structural weaknesses.

We must not rely on the attacker having fewer pursuers than there are decoys.

If the architecture is intended for post-quantum cryptography, appropriate quantum attacks must also be considered later.

## 3.9 Desired final outcome

The intended outcome is:

- The genuine Speedster reaches D.
- The original is not captured or intercepted.
- The Time Wraths do not reach D.
- The Wraths lead attackers towards false destinations.
- The attacker can capture or eliminate decoys and falsely conclude that the original has been found.
- The original has already escaped through the plane-switching mechanism.

The ideal mathematical outcome is exactly one genuine survivor reaching D, with decoys eliminated or otherwise unable to reach D.

The precise mathematical meaning of capture, elimination, and survival must be defined in the final model.

## 3.10 Confirmed architecture rules

The following are confirmed conceptual decisions:

1. There is one genuine original particle.
2. Time Wraths are created sequentially in a parent-child chain.
3. Every parent remains active after creating its child.
4. Each new Wrath inherits its parent's history up to creation.
5. Each Wrath immediately develops a different future.
6. Every apparent candidate claims to be genuine through a signal.
7. The original initially follows a false path F.
8. The original eventually takes the genuine path P.
9. The original then switches from 2D to 3D.
10. The genuine particle must reach D.
11. The concealment strategy combines disguising the genuine particle and planting a false needle.
12. The original eventually leaves the 2D haystack.
13. The attacker can create as many pursuers as we create Wraths.

These rules define the conceptual architecture, not a finalized mathematical implementation.

## 3.11 Unresolved architecture questions

- How many Time Wraths are required?
- How should that number be determined?
- What exact mathematical process generates P and F?
- How are the histories encoded?
- Should history be hidden, partially exposed, or publicly represented?
- How are the signals generated?
- How can genuine and decoy signals be made indistinguishable?
- Which Wrath acts as the fake needle?
- How does the fake convince the attacker that the pursuit is over?
- How does the original switch from 2D to 3D?
- Can an attacker detect or reproduce the switch?
- What mathematical property prevents interception?
- How do we guarantee that only the original reaches D?
- What is the final public output?
- Which information is public and which is secret?
- What is the exact any-valid-preimage problem?

These questions must be answered before the architecture is considered a complete mathematical construction.


### 3.12 Exact-copy creation and globally distinct futures

**CONFIRMED WORKING ARCHITECTURAL RULE**

When a particle creates a Time Remnant:

1. The child begins as an exact copy of its creator's complete mathematical state.
2. The parent remains active and continues its own journey.
3. The parent and child share exactly the same history up to the moment of creation.
4. Immediately after creation, their futures diverge.
5. Every child must take a different future path from its parent and all previously created particles.
6. No two trajectories should collide, merge, or become the same trajectory after their divergence.

This rule applies recursively to every Time Remnant, regardless of whether its creator is the original Speedster or another Remnant.

**Important mathematical requirement:** Identical states under identical deterministic transition rules produce identical futures. Therefore, the construction must contain an explicit mathematical mechanism that allows exact copies to develop different futures without revealing which particle is genuine.

The mechanism must also guarantee globally distinct, non-colliding trajectories. It must not merely assign different path labels while allowing the actual mathematical states or trajectories to converge.

The precise mathematical definition of a path collision (same position, same full state, or another condition) and the mechanism guaranteeing its impossibility remain to be formalized.

### 3.13 Computational security objective

**PRIMARY SECURITY GOAL**

We want the attacker to have no efficient shortcut for identifying or reconstructing the genuine Speedster's valid history from the public construction and output.

The intended objective is that exhaustive search (brute force) is the attacker's only viable approach, and that the search space is sufficiently large to make this computationally infeasible even for:

- Powerful classical computers and supercomputers.
- Distributed computing systems.
- Future quantum computers.

The attacker must be assumed to know all public equations, rules, and parameters, and to be capable of generating as many pursuers as we generate Time Remnants.

This is a **desired security property, not an established result**.

Research must investigate whether structural shortcuts exist, including meet-in-the-middle, algebraic attacks, state compression, alternative valid histories, and quantum algorithms.

For quantum resistance, ordinary brute-force complexity is not sufficient: generic quantum search can provide a quadratic speedup. The construction's parameters and any underlying hardness assumption must account for quantum attacks.

The ultimate objective is to establish a precise any-valid-preimage problem for which no substantially better classical or quantum attack is known, supported by rigorous analysis and appropriate security arguments.

Do not claim that brute force is the only possible attack merely because experiments have failed to find another one.

### 3.14 Remnant hardness failure and architectural redirection

**Date:** 2026-12-24

**Source:** Independent audit by Claude Opus 5.5

#### Executive decision

The current Speedster / Time Remnant construction has failed to establish
an independent computational-hardness contribution.

The central conclusion of the Opus 5.5 audit is:

> The current L2 Remnant layer cannot provide additional sequential
> computational hardness against an attacker capable of reproducing the
> honest computation and deploying sufficient parallel resources.

This rejects the original claim that branching, decoys, and Remnant
dynamics can independently make the underlying computational problem
harder to solve.

This does not establish that every possible use of Remnants is useless.
The original architecture is retained as research material, but its
independent-hardness objective is rejected.

A separate objective is now investigated:

> Can Remnants create a temporary pursuit delay that allows the genuine
> Speedster to escape through a plane-switching shortcut?

This is a pursuit-evasion and deception problem, not a
computational-hardness problem.

#### L2 terminology and architecture

- **Speedster:** the original genuine particle.
- **Time Remnants:** copies created by the Speedster or its descendants.
- **Time Wraths:** the attackers or pursuers, not the copies.
- **L1:** the underlying lattice/TLP computational layer.
- **L2:** the proposed Remnant/dynamics layer.

Existing construction assumptions:

1. There is one genuine Speedster and `N` Time Remnants.
2. There are initially `N` Time Wraths in the baseline attacker model.
3. The attacker therefore faces `N + 1` apparent candidates and has
   `N` pursuers.
4. A parent remains active after creating a Remnant.
5. A new Remnant inherits the creator's entire mathematical state/history
   at creation.
6. Parent and child share their past but develop different futures
   immediately after creation.
7. Candidate trajectories must diverge and avoid simultaneous physical
   collisions after divergence. Geometric crossings at different times
   are allowed.
8. Apparent candidates send indistinguishable genuine-particle signals,
   including the actual Speedster.
9. The genuine Speedster is supposed to exploit a plane switch or
   alternative geometric route to reach destination `D`.

The exact dynamics and security semantics of the plane switch remain
unspecified.

#### Public computation can be reproduced

Suppose the legitimate party obtains destination `D` by executing a public
procedure `H`.

Let:

- `S` = honest computation depth.
- `W` = honest computation work.
- `s` = any secret input.
- `P` = attacker's parallel processors.
- `V` = cost of checking a candidate destination.

If the opener possesses no secret unavailable to the attacker, the
attacker can execute the same `H`. It obtains `D` in depth `S`. The
Remnant layer does not add independent computational hardness.

#### Candidate uncertainty by secret guessing

If identifying the genuine candidate requires guessing a secret with
min-entropy `k`, the attacker can enumerate candidates in parallel.

The audit gives the bound:

```text
D_attack <= ceil(2^k / P) * (S + V)
```

When:

```text
k = log2(N + 1)
P = N + 1
```

enumeration requires only one parallel batch, giving approximately:

```text
D_attack <= S + V
```

The Remnant mechanism then amounts to stretching a low-entropy secret.
If the uncertainty is increased to approximately 128 bits, the security
contribution comes from conventional high-entropy secret security, not
from Remnant dynamics.

**Important scope:** This attack relies on the stated public algorithm,
candidate-generation, and attacker-resource assumptions. It does not
constitute a universal impossibility theorem for every pursuit-evasion
architecture.

#### If no candidate is distinguishable

If the attacker has no reliable differentiating information, its best
single-candidate guess is governed by the posterior probability of the
most likely candidate.

Apparent ambiguity does not automatically imply computational delay.
At best, it can provide anonymity or cover traffic under appropriate
observation and resource constraints.

#### Why branching failed as a hardness mechanism

A central observation from the audit is:

> Branching increases width, not necessarily depth.

Independent branches can be explored simultaneously. A shared
computational history is evaluated once. Duplicating descendants does not
make the shared past computationally more expensive.

The attacker can also reassign resources to candidates according to its
optimal strategy.

##### Pursuer-count result

If there are `N + 1` candidates and `N + 1` Wraths, with every Wrath
assigned to one candidate:

```text
P(capture) = 1
```

under the stated tracking model. This is Opus's R3 failure.

However, the original baseline has `N` Wraths, not `N + 1`. The exact
`N`-Wrath model must be analysed separately in the new pursuit-delay
research.

Do not silently apply the `N + 1`-pursuer result to the `N`-pursuer case.

##### Chained puzzles

Abadi–Kiayias C-TLP provides a serial-disclosure scheduling mechanism:
future puzzles are revealed through previous puzzle solutions.

This is useful protocol architecture, but its delay is supplied by the
number of sequential links, not by the existence of decoy branches.

It is prior art, not evidence that the Remnant construction independently
creates hardness.

#### Empirical findings reported by Opus

Opus classified the following previous experimental observations as
experimentally supported:

- In ablation 8, a reported five-fold reduction in depth was associated
  with the parallel attack.
- A reported depth of 54,246 was close to the expected maximum of five
  uniform draws:

  ```text
  (5 / 6) * 2^16 ~= 54,613
  ```

- In the one-decoy case, genuine-destination accuracy of 0.5 was
  consistent with the ambiguity expected from two candidates.

These results support the failure interpretation of the tested
construction.

The original experiment files and raw results should remain archived.
Do not treat these summaries as independent reproducibility verification
without inspecting those artifacts.

#### Remaining legitimate uses of L2

Opus recommended dropping L2's independent-hardness claim.

It identified three possible residual roles:

##### A. Honey ambiguity

Plausible decoys can create uncertainty about which candidate is genuine.

This requires:

- Decoys drawn from the genuine candidate's distribution.
- No reliable external signal distinguishing the real candidate.
- Limited or absent side information.

This is an ambiguity property, not additional computational hardness.

##### B. Tripwire / detection

Decoys may reveal that an attacker has interacted with a monitored
candidate.

This provides detection, not prevention, and does not stop an offline
attacker.

##### C. Cover traffic

Apparent candidates can obscure the genuine trajectory from an observer
with limited tracking resources.

This requires an explicit observer model and does not guarantee
protection against an attacker capable of tracking all candidates.

None of these three properties currently has a proven contribution in
the present architecture.

#### Rejected and open claims

| Claim | Status |
|---|---|
| Remnants independently create sequential computational hardness | **Rejected for the current construction** |
| Branching inherently increases sequential depth | **Rejected** |
| Decoys prevent interception by an attacker with one pursuer per candidate | **Disproven under that model** |
| Low-entropy candidate uncertainty supplies cryptographic hardness | **Rejected** |
| Remnants can provide candidate anonymity | **Plausible, conditional** |
| Remnants can provide cover traffic | **Plausible, conditional** |
| Remnants can act as detection tripwires | **Plausible, conditional** |
| Remnants can temporarily delay optimal physical pursuit | **Unresolved** |
| Remnants plus plane switching produce a reliable escape window | **Unresolved** |

The existing construction should not be deleted. Its failure results
remain valuable negative research evidence.

#### L1 corrections from the audit

The following findings remain separate from the Remnant conclusion.

##### Orientation equivalence

Define:

```text
phi_A(u) = G^-1(Au mod q)
psi_A(x) = -A G^-1(x) mod q
```

A reported algebraic identity is:

```text
G^-1 o psi_-A^T = phi_A o G^-1
```

This may resolve the apparent orientation mismatch, subject to explicit
domains and parameter assumptions. It is not a claim that the exact
iteration is established as sequential.

##### Endpoint versus trace security

The TLP endpoint-sequentiality question and the SIS-Seq
witness/trace-finding question are distinct security games.

Do not treat hardness of recovering a full binary trace as an automatic
proof of endpoint-only sequentiality.

##### Lattice preprocessing and quantum resistance

Both remain unresolved for the exact-binary candidate.

The Remnant failure does not invalidate L1, and L1's survival does not
repair the failure of the Remnant hardness claim.

##### Literature venue corrections reported by Opus

- Lai–Malavolta: CRYPTO 2023; ePrint 2024/540 is a major revision.
- Agrawal–Malavolta–Zhang: CRYPTO 2024; ePrint 2025/047 is a minor
  revision.
- Papercraft: IEEE S&P 2025.
- Peikert–Tang: CRYPTO 2024.

#### Architectural redirection — new research objective

The original question was:

> Can Remnants independently make the attacker's computation harder?

The answer for the current construction is no.

The new question is:

> Can Remnants make interception take longer, giving the genuine
> Speedster enough time to escape?

The target is:

```text
T_interception > T_escape
```

Measure the independent benefit relative to:

```text
T_interception_without_Remnants
```

A useful construction must demonstrate a positive interception-delay
contribution against an optimal attacker, not merely against a random or
poorly coordinated pursuer.

The plane-switching mechanism must also be precisely defined. An
additional geometric dimension does not automatically provide a shortcut
or prevent an attacker from following.

##### Required new research

1. Formalize the pursuit-evasion game.
2. Model the genuine Speedster, Remnants, and Wraths.
3. Model the attacker's tracking, reassignment, and interception
   strategies.
4. Compare `N` Wraths against `N + 1` candidates.
5. Study what happens when the attacker has `N + 1` or more pursuers.
6. Define the plane-switch transition and its geometric or operational
   cost.
7. Determine whether the combined system creates a robust escape window.
8. Compare against an identical system without Remnants.

**Research status: NEW OBJECTIVE — OPEN. No security benefit has yet been
demonstrated.**

The next independent audit should investigate pursuit delay, candidate
confusion, and plane-switch escape without attempting to revive the
rejected independent-hardness claim.

**Decision:** Freeze the current L2 hardness construction, preserve its
failure archive, and investigate L2 as a possible diversion and
pursuit-delay mechanism.

### 3.15 Time Remnant pursuit-delay audit (2026-12-24)

**Status:** NO-GO as a guaranteed pursuit-delay mechanism.

**Track:** Separate from the lattice/TLP research.

Claude/Opus completed a formal pursuit-evasion audit titled
“Can Time Remnants create a pursuit-delay window for the Speedster?”
using the stated adversarial model, mathematical proofs, literature
review, and 1,800 Scenario-P settings plus 240 Scenario-S settings.

#### Core conclusion

The current Time Remnant architecture does not provide a guaranteed
positive pursuit-delay window against an optimal attacker with the
stipulated pursuer budget.

The important distinction is:

- **Guaranteed delay:** effectively rejected.
- **Guaranteed escape:** rejected.
- **Concealment / residual escape probability:** survives in a narrow
  idealized case.
- **Physical interference by Remnants:** none; Remnants only alter
  information/identity uncertainty.

#### Main results

**T1 — Remnants act only through information [PROVEN].**

With fixed physical dynamics and observation model, Remnants do not
change which pursuer motions or captures are physically feasible. Their
possible contribution is therefore informational rather than mechanical.

**T2 — Finite Remnants cannot guarantee escape [PROVEN].**

Let `V0` be the lone-Speedster escape value and `VN` the value with `N`
Remnants. The report proves:

```text
VN <= 1 - (1 - V0) / (N + 1)
```

In particular, if the lone Speedster is captured with certainty:

```text
VN <= N / (N + 1)
```

Thus no finite number of Remnants can force escape against an optimal
attacker.

For deterministic Speedster strategies under the report's model 3, the
report claims the stronger result:

```text
VN = V0
MN = M0
```

so the guaranteed outcome is unchanged.

**Important scope:** T2 proves no guaranteed escape and gives a strong
adversarial upper bound. It should not be interpreted as a universal
theorem that every randomized Remnant construction can never create any
conditional time delay.

**T3 — The specified chain creation rule leaks the genuine [PROVEN].**

Under the current rule where each newly created Remnant creates the next
fork, the attacker can identify the genuine after the second fork: the
branch that never forks again is the genuine.

Therefore the current chain-style construction provides no useful identity
concealment against the stated shared-observation attacker.

A one-shot `N + 1`-way split or a sufficiently symmetric balanced
construction is required for uniform posterior probability.

**T4 — Coverage bound [PROVEN under its premise].**

If any single Wrath can capture any one candidate before its window
closes, then with `K` Wraths the attacker can cover the `K` most likely
candidates.

For uniform `N + 1` candidates:

```text
VN <= max(0, (N + 1 - K) / (N + 1))
```

Hence with `K = N`, at most one candidate can remain uncovered and the
maximum possible escape probability is:

```text
1 / (N + 1)
```

With `K >= N + 1`, the coverage bound gives zero escape.

**T5 — Decoy-world reduction [PROVEN under exchangeability].**

If all candidates are physically/observationally exchangeable until
capture, then the problem reduces to maximizing how many candidate
trajectories the `K` Wraths can capture before the escape window closes.

For `K = N`:

```text
VN = 1 / (N + 1), if no Wrath can capture two candidates in time
VN = 0, otherwise
```

This is the strongest useful mathematical result for the current
concealment idea.

It says that the ideal Remnant effect is probability allocation among
candidates, not added pursuit time.

**T6 — Flat-plane switching does not create a shortcut [PROVEN for the
stated geometry].**

A 3D detour between two points whose destination remains in the original
plane cannot beat the in-plane segment.

For the report's public fan geometry, when `rho >= 1` and a Wrath can
occupy the appropriate inter-gateway segment, a lone Speedster can be
intercepted even with plane-switch feints.

This does not prove that every possible alternate-layer geometry is
useless; it proves the stated flat-plane mechanism does not create the
desired advantage.

**T7 — The residual Remnant window is narrow [PROVEN at rho = 1;
computationally supported for rho > 1].**

For equally spaced gateways, the report derives a two-capture threshold
whose first-order form is approximately:

```text
sigma* - c ~= b sin^2(pi / (N + 1))
```

Therefore the `1 / (N + 1)` escape residual survives only when the
switch window is sufficiently short that one Wrath cannot capture two
candidate trajectories in time.

The band shrinks approximately as:

```text
O(1 / (N + 1)^2)
```

while the payoff is only:

```text
O(1 / (N + 1))
```

Thus increasing the number of Remnants does not scale into a useful delay
mechanism.

#### Experimental results

Scenario P contained 1,800 parameter settings.

Remnants produced an escape gain in 160/1,800 settings (8.9%), and those
gains were exactly `1 / (N + 1)` in the tested ideal case.

The effect disappeared with `K >= N + 1`.

Across 430 two-capture plans, reassignment cost was absorbed before the
relevant switch window closed.

Scenario S tested secret gateways and two fixed attacker formations.
Adding the plane switch to Remnants produced 0 additional wins in 240
tested settings.

These numerical results are geometry- and parameter-specific rather than
universal proofs.

#### Important limitations

The report explicitly states:

- The mathematical proofs were not independently checked by a human or
  proof assistant.
- All numerical experiments use one 2D fan instance with equal-distance
  straight gateway paths.
- The attacker library is finite.
- Scenario S uses only two fixed attacker formations.
- T7 is exact only at `rho = 1`; `rho > 1` results are computational.
- 69/1,800 Scenario-P lone-Speedster settings were unresolved and were
  not counted as Remnant wins.
- The literature search did not establish that no prior decoy/optimal-
  pursuit work exists; it only found no directly matching result.
- The report's strongest universal conclusions are T1–T3. T4–T5 require
  their stated capture/exchangeability premises; T6–T7 are fan-specific.

#### Research decision

**REJECTED:** Time Remnants as a mechanism whose purpose is to create a
guaranteed positive pursuit delay against an optimal attacker.

**NOT REJECTED:** Time Remnants as a concealment/deception mechanism.

The surviving mathematical phenomenon is:

> With `N` equally plausible, physically exchangeable candidates and only
> `N` effective pursuers, one candidate can remain uncovered, giving an
> ideal `1 / (N + 1)` chance that the genuine is the uncovered one.

This is concealment probability, not pursuit delay.

The specified chain creation rule additionally fails to realize even this
ideal because it leaks which branch is genuine.

#### Recommended research status

Do not spend further work trying to make ordinary Remnant
branching/pruning create an additive interception-time advantage.

A potentially separate question remains:

```text
Can a genuinely indistinguishable Remnant construction create a useful
concealment advantage?
```

That question should be evaluated independently from the abandoned
pursuit-delay hypothesis.


---

# 4. RESEARCH ROADMAP AND EXECUTION STRATEGY

This section records not only what we want to create, but how we intend to investigate it.

The research must proceed through precise specifications, mathematical study, small models, and independent attacks.

## Phase 1 — Finalize the core architecture

**Status: TESTED — Remnant layer failed both hardness and delay tests (retained for reference / optional honey-layer role only).**

The user explains the intended Speedster / Time Wrath construction in their own words.

Confirmed scope extracted: entities and their roles, creation order, parent survival, shared history, divergent futures, signals, false and genuine routes, fake needle, plane switching, decay/elimination, final survivor condition, public/secret information, and attacker capabilities. No equations or missing rules should be invented; ambiguous decisions require user confirmation.

### Recorded Phase 1 test failures (Point 3 / Remnant architecture)

1. **Test 1 — Independent hardness (`ablation_7` v1–v4, `ablation_8`, `ablation_9`, `ablation_10`; Opus audit): FAILED.**
   - Shared key across branches (`ablation_7` v1) gave zero gain (`30,272.78` work for both `n=0` and `n=4`).
   - Independent keys with per-branch signals (`ablation_7` v2) only grew total work linearly (`5×`) while parallel depth grew only `~1.7×` (`31,282` vs. `54,246`).
   - Joint digest at equal `TOTAL_BITS=20` (`ablation_7` v4) produced identical search space (`2^20`), identification (`0.05`), and work (`9,716` vs. `9,805`).
   - Fake needle (`ablation_8`) created ambiguity only (`D` accuracy `1.00 → 0.49`), not computational hardness, and reduced parallel depth `5×` under equal-sized pursuit.
   - Chained Remnants (`ablation_10`) gave depth `500`, identical to a single `5T` TLP with zero Remnants (`A2`).
   - **Mathematical barrier:** Depth cannot exceed the honest path; hash-only chains cannot beat parallel solvers in ROM/QROM; `n+1` Wraths cover all `n+1` candidates.

2. **Test 2 — Pursuit delay (34-page formal pursuit-evasion report, 24 Dec 2026; T1–T8): FAILED (NO-GO).**
   - No delay can be forced (`T2`, PROVEN): guessing one candidate with all Wraths guarantees baseline catch probability `≥ 1/(N+1)`.
   - The chain creation rule leaks the genuine after the second fork (`T3`, PROVEN).
   - `K ≥ N+1` Wraths reduce escape to `0` (`T4`, PROVEN).
   - Reassignment delays were absorbed in all `430/430` tested two-capture plans (`EXP-SUPPORTED`).
   - Plane switching on a flat plane gives no shortcut (`Option A`, PROVEN), and with secret gateways adding the switch to Remnants helped in `0/240` settings (`EXP-SUPPORTED`).
   - The only surviving effect is a fragile `1/(N+1)` pinning probability at `K = N` inside the narrow band `σ − c < b·sin²(π/(N+1))` (`T7`, PROVEN at `ρ=1`; `160/1,800` settings), removed entirely by one extra Wrath.

**Retained residual roles (honest scope only):** honey/deniability, cover traffic under `w ≪ k+1` pursuers, or online tripwire detection. None claim delay or cryptographic hardness beyond L1.

## Phase 2 — Formalize the mathematical specification

Translate the confirmed architecture into exact mathematics.

Define:

- Particle state spaces.
- Initial conditions.
- State transitions.
- History representation.
- Creation and branching rules.
- Route selection.
- Signal generation.
- Plane transition.
- Survival and elimination.
- Output serialization.
- Input distribution.
- Security parameter.
- Public and secret values.

The forward algorithm must be efficient and completely deterministic once its public parameters and input are supplied, unless randomness is explicitly part of the specification.

The inversion problem must be defined precisely.

The attacker must be allowed to return any valid input satisfying the public verification conditions.

## Phase 3 — Study the six mathematical directions

**Status: CONDITIONAL FALLBACK — Do NOT switch to researching the other five directions unless the current first direction (L1 / exact-binary lattice TLP) fails.**

The six mathematical directions remain preserved below as fallback research tracks. Only if L1 is broken or abandoned should work shift to the remaining directions, evaluated systematically one at a time using: (1) mathematics, (2) literature/prior art, (3) known results and limitations, (4) mechanism fit, (5) minimal candidate construction, (6) strongest obvious attack, (7) small experiment, and (8) record decision. Do not prematurely combine all six directions or assume a direction is useful merely because it is mathematically interesting.

## Phase 4 — Build a minimal forward model

Once a mechanism is sufficiently specified:

1. Implement its forward process.
2. Verify the equations independently.
3. Check deterministic behaviour and edge cases.
4. Create reproducible test vectors.
5. Confirm correctness before attempting cryptanalysis.

Do not use a simplified substitute while claiming to test the historical or intended construction.

If an approximation is necessary, label it explicitly.

## Phase 5 — Attack the construction

The construction must be attacked as early as possible.

Relevant attack classes include:

- Backward reconstruction.
- Any-preimage search.
- Meet-in-the-middle.
- Dynamic programming.
- State compression.
- Alternative valid histories.
- Branch and lineage factorization.
- Algebraic elimination.
- SAT/CSP attacks.
- Lattice attacks where applicable.
- Signal and side-channel leakage.
- Repeated-observation attacks.
- Quantum attacks at later evaluation stages.

The strongest structural attack should be attempted before large-scale benchmarking.

## Phase 6 — Evaluate the hypergraph / CSP contribution

Keep the following experiments conceptually separate:

**A. Hypergraph alone**

Measure how difficult it is to find any valid assignment without the remnant output.

**B. Remnant alone**

Measure whether the remnant output can be inverted without hypergraph constraints.

**C. Combined construction**

Require both a valid hypergraph assignment and an exact match with the public remnant output.

**D. Plane-switching comparison**

Compare the combined construction with and without plane switching, where both versions are precisely specified.

**E. Concealment comparison**

Test whether the genuine particle and fake needle are distinguishable through signals, histories, or outputs.

The central question is whether the combined construction creates a genuinely harder any-valid-preimage problem.

A reduction in the number of valid assignments is not enough. We must determine whether an attacker can actually recover any acceptable assignment efficiently.

## Phase 7 — Scale only after evidence justifies it

Increase parameters only when smaller experiments reveal a meaningful obstacle to known attacks.

Record:

- Exact instance and random seed.
- Parameter values.
- Solver and version.
- Hardware and software environment.
- Runtime and memory.
- Timeouts and failures.
- Validation of recovered solutions.
- Whether the attacker found the original or merely another valid preimage.

Do not waste resources scaling a construction that already has a clear structural weakness.

## Phase 8 — Cryptographic evaluation

Only after a construction survives meaningful structural and computational attacks should we investigate:

- Security parameters.
- Classical and quantum attack costs.
- Formal security definitions.
- Reductions to known hard problems, if applicable.
- Key and output sizes.
- Signing and verification costs.
- Implementation risks.
- Constant-time behaviour.
- Practical benchmarks.

No cryptographic security claim should be made before the relevant analysis exists.

---

# 5. THE SIX MATHEMATICAL RESEARCH DIRECTIONS

The user wants to investigate six directions systematically before selecting a mathematical foundation.

The purpose is to understand the mathematics, identify existing results, and discover whether any direction contains a useful mechanism for the research.

## Direction 1 — State-dependent hypergraph / causal rewriting

Study:

- Hypergraph rewriting.
- State-dependent rewrite rules.
- Graph transformation systems.
- Double-pushout rewriting.
- Non-confluence and critical pairs.
- Causal graphs and event structures.
- Reachability and reconstruction.

Main question:

Can local, state-dependent structural changes produce an output whose valid history is difficult to reconstruct?

## Direction 2 — Chemical reaction networks / Petri-net dynamics

Study:

- Petri nets and transition systems.
- Chemical reaction networks.
- Conservation laws.
- Reachability and firing sequences.
- Reaction-network state reconstruction.
- Stoichiometric structure.

Main question:

Can constrained reaction histories produce a useful any-valid-preimage problem?

## Direction 3 — Causal sets / partial-order history reconstruction

Study:

- Partially ordered sets.
- Causal sets.
- Event structures.
- Linear extensions.
- History reconstruction.
- Causal order and local information.

Main question:

Can a final causal structure conceal the sequence of events that generated it?

## Direction 4 — Non-confluent dynamic rewriting

Study:

- Competing rewrite rules.
- Branching derivations.
- Termination and confluence.
- Critical pairs.
- Joinability.
- Derivation histories.

Main question:

Can dynamic competition between rewrite rules produce a useful reconstruction problem?

## Direction 5 — Automatically evolved dynamical systems

Study:

- Dynamical-system evolution.
- State-dependent update rules.
- Discrete nonlinear systems.
- Emergent dynamics.
- Automatically generated transition systems.

Main question:

Can the update mechanism itself evolve in a way that creates a useful mathematical obstruction to inversion?

## Direction 6 — Meta-complexity / computational depth

Study:

- Complexity of computational representations.
- Time-bounded Kolmogorov complexity.
- Computational depth.
- Instance complexity.
- Hardness of discovering a short explanation or reconstruction.

Main question:

Can the difficulty of reconstructing an output be tied to a deeper computational-complexity property?

## Research discipline for all six directions

Do not confuse mathematical richness with cryptographic hardness.

For every direction, identify:

- The precise forward process.
- The exact inversion problem.
- Its input distribution.
- Known algorithms and attacks.
- Existing literature and prior art.
- Whether the problem is worst-case or average-case.
- Whether it is relevant to practical cryptography.

---

# 6. DIRECTION 1 — HYPERGRAPH / LOCKED-CSP BENCHMARK

This is the current concrete hypergraph investigation.

It is a benchmark and experimental research track, not a claim of a newly discovered cryptographic primitive.

## 6.1 Current CSP construction

The chosen benchmark is a planted regular locked CSP.

Parameters:

- n Boolean variables.
- Every variable has degree L = 5.
- Every hyperedge contains 12 distinct variables.
- Every hyperedge requires exactly 6 selected variables.
- Number of hyperedges: M = 5n/12.
- The planted assignment is balanced.
- Each hyperedge contains 6 variables from each planted colour class.

The public object is the hypergraph. The planted assignment is retained only as a hidden evaluation witness.

The inversion problem is to find ANY binary vector z satisfying:

For every hyperedge e:

sum of z_i over i in e = 6.

The attacker does not need to recover the planted assignment.

## 6.2 Sampler

The recorded sampler uses a stub-shuffle configuration procedure:

1. Split variables into two equal planted colour classes.
2. Give every variable exactly 5 distinguishable stubs.
3. Randomly shuffle and allocate stubs into labelled factors with six sockets per colour class.
4. Reject any factor containing a repeated variable.
5. Pair the factor structures from the two classes.
6. Randomly permute public vertex labels.

The procedure is intended to sample uniformly from the labelled simple biregular factor graphs under the specified configuration model, conditioned on simplicity.

Every generated instance must pass integrity checks:

- Each factor has 12 distinct variables.
- Each variable has degree 5.
- The planted assignment is balanced.
- Every factor has exactly six selected variables.
- The serialized instance agrees with its SAT/CNF encoding.

## 6.3 Prior art

This is not a novel CSP family.

Relevant prior work:

Zdeborová and Krzakala, 2011 — *Quiet Planting in the Locked Constraint Satisfaction Problems.*

The paper studies planted locked CSPs and regions where planted solutions may be difficult to recover using statistical-physics analysis.

Its results do not provide a cryptographic lower bound for our exact sampler.

The benchmark is being retained to evaluate attacks, not to claim a new cryptographic assumption.

## 6.4 Algebraic structure

Every exact constraint has integer sum 6.

Reducing modulo 2 gives:

A z = 0 over GF(2),

where A is the hypergraph incidence matrix.

For the tested degree-5 instances, observed rank and nullity were:

rank = 5n/12

nullity = 7n/12.

Examples:

| n | Rank | Nullity |
|---:|---:|---:|
| 60 | 25 | 35 |
| 72 | 30 | 42 |
| 84 | 35 | 49 |
| 96 | 40 | 56 |
| 108 | 45 | 63 |
| 120 | 50 | 70 |
| 132 | 55 | 77 |
| 144 | 60 | 84 |
| 168 | 70 | 98 |
| 192 | 80 | 112 |
| 216 | 90 | 126 |

These values are recorded for specific sampled instances. The observed rank pattern must not be promoted to a universal theorem without proof.

## 6.5 CryptoMiniSat environment

The user installed CryptoMiniSat 5.18.1 through the `pycryptosat` Python package.

The installation was performed offline and smoke-tested successfully.

Local environment:

- Windows 11.
- HP Pavilion Gaming Laptop 15-ec1xxx.
- AMD Ryzen 5 4600H, 6 cores / 12 threads.
- 16 GB RAM.
- NVIDIA GTX 1650 Ti, 4 GB VRAM.
- Python 3.13.9, 64-bit.
- `pycryptosat` 5.18.1.
- Project directory: `C:\Users\wfors\Desktop\Scripts\mobius-research`.

## 6.6 n=96 attack results

The independent-instance campaign tested four n=96 hypergraphs.

Fastest successful results:

| Instance seed | Configuration | Time | Result |
|---|---|---:|---|
| 20261222096 | Explicit XOR | 42.810 s | Valid alternative |
| 20261222097 | Explicit XOR | 156.898 s | Valid alternative |
| 20261222098 | Explicit XOR, solver seed 2 | 37.450 s | Valid alternative |
| 20261222099 | CNF-only | 282.734 s | Valid alternative |

All successful assignments were independently validated against the exact integer constraints and their CNF encodings.

They were alternative valid assignments, not the planted assignment or its complement.

Additional observations:

- n=96 instance 20261222098 varied significantly across solver seeds.
- Instance 20261222099 timed out in every configuration at 60 seconds, but CNF-only solved it at the 300-second limit.
- Explicit XOR timed out at 300 seconds on that same instance.
- Timeouts remain UNKNOWN, not UNSAT.
- Explicit XOR was not consistently better than CNF-only.

### Interpretation

The CSP is not trivially solved by the tested solver at n=96.

However, all four tested instances were eventually solved by CryptoMiniSat.

This is evidence about a particular solver and sampler, not a proof of asymptotic hardness or cryptographic security.

## 6.7 n=108 campaign status

Luna reported that no n=108 tests had been started as of the latest report.

A controlled campaign was recommended:

- Four independent n=108 instances.
- CNF-only and explicit-XOR configurations.
- Three solver seeds per configuration.
- Initial runtime cap of 60 seconds.
- No automatic escalation to 300 seconds.

This is a proposed experiment, not a completed experiment or a confirmed active run.

The purpose is to obtain one more standalone CSP scaling checkpoint, not to scale indefinitely.

The decision to proceed with n=108 remains pending explicit confirmation.

---

# 7. HISTORICAL REMNANT AND PARTICLE EXPERIMENTS

This section is especially important because several mathematical prototypes were explored under similar names.

They must not be confused with the current Speedster / Time Wrath concept.

## 7.1 Möbius construction

**REJECTED AS A SOURCE OF CRYPTOGRAPHIC HARDNESS.**

The Möbius strip, side-flipping ladder, and related finite-state geometries were extensively investigated.

The tested models reduced to explicit modular arithmetic, permutations, reversible motion, or otherwise tractable reconstruction.

The December 16 research status explicitly classified Möbius geometry and side-flipping as dead as a hardness source.

Do not use the Möbius ladder as the current Speedster architecture.

## 7.2 Other rejected mechanisms

The following specific mechanisms did not demonstrate useful computational hardness:

- Different particle velocities.
- Collision timing.
- Collision-only outputs.
- Fibonacci, Lucas, and Pell velocity schedules.
- Golden-ratio and golden-angle rotations.
- Public decay laws.
- Ordinary branching and large particle populations.
- Independent particle evolution.
- Many-to-one aggregation and survivor merging.
- Simple lossy maps.
- Logistic chaos as a standalone hardness mechanism.
- Threshold pruning and route-dependent pruning in tested forms.
- Quantization, folding, low-bit erasure, and modular reduction.
- Public deterministic dimensional gateways.

More than 30 variants were investigated across geometry, velocity, branching, decay, chaos, noise, aggregation, and lossy transformations.

The common failure was that complicated dynamics or information loss did not create a demonstrated hard any-preimage problem.

## 7.3 Logistic chaotic pruning

This was one of the more interesting dynamical mechanisms.

A fixed-point logistic map was used to create state-dependent changes and selective survival.

However:

- The real logistic map has an explicit two-branch inverse.
- Fixed-point versions have finite state spaces and eventually become periodic.
- The tested pruning variants did not establish computational one-wayness.

Classification:

**Interesting dynamics; no established cryptographic hardness.**

Preserve it as a possible dynamical component, not as a proven cryptographic foundation.

## 7.4 Historical Stage 9I frozen logistic branching model

Gemini identified:

- `frozen_logistic_branching_v2.py`
- `exact_model.md`

These are in:

`C:\Users\wfors\Desktop\Scripts\mobius-research\handoff\gpt_experiment\model\`

This is a historical Stage 9I reference implementation, not the current conceptual architecture.

Its state is:

(v, X, d)

Where:

- v is a vertex index on a two-lane Möbius ladder.
- X is the fixed-point logistic state.
- d is accumulated decay.

The ladder has 2N vertices, with:

v = u + N × lane.

Each particle has three outgoing edges:

1. Forward edge.
2. Backward edge.
3. Transverse rung edge.

The seam flips the lane.

Each surviving particle generates all three children. The parent is replaced by its children.

The route offset is:

δ(src,dst,j) = (1 + 17dst + 29src + 13j) mod (Q+1).

The shifted state is:

shifted = (X + δ) mod (Q+1).

The logistic update is:

X' = floor(a × shifted × (Q-shifted) / (bQ)).

Here Q = 2^p, a/b is the configured logistic parameter, and the arithmetic is exact integer arithmetic.

The edge cost is:

c(src,dst,j) = 1 + ((3src + 5dst + 7j) mod 5).

Decay becomes:

d' = d + c(src,dst,j).

A child survives only when both conditions hold:

X' × theta_den >= theta_num × Q

and

d' < decay_limit.

Identical child states are merged using a Counter while preserving multiplicity.

The final output is a sorted multiset of:

[v, X, d, multiplicity].

The historical reference uses two initial particle states with decay zero.

No plane-switching mechanism exists in this version.

No finalized cryptographic security parameter or seed-to-initial-state encoding exists.

**Status:** Historical prototype only. Do not silently merge it into the Speedster / Time Wrath architecture.

## 7.5 Historical compact-population interaction model

A separate sibling prototype used a four-value state:

(u, s, z, d).

It investigated pairwise particle interactions and state-dependent coupling.

Its rules differed from Stage 9I.

A separate role/provenance audit reconstructed a version where:

- Single children inherit their parent's provenance.
- Pair-generated children inherit the union of both parents' provenance.
- The two initial roots represent an original particle and a remnant.
- Pairing and carry rules create cross-particle coupling.

The audit exposed a major conceptual issue: mixed descendants can contain ancestry from both the original and the decoy.

We must distinguish:

- Original-only survivors.
- Remnant-only survivors.
- Mixed survivors.
- Empty final populations.

Whether a mixed survivor counts as a successful original escape must be explicitly defined.

The audit was reconstructed from documented rules and is not proof that this is the exact source implementation.

## 7.6 Independent-lineage factorization

One important structural failure in the independent-particle models was:

F(P1 ⊎ P2) = F(P1) ⊎ F(P2).

This means two populations evolve independently and their outputs simply combine.

The apparent population problem can then reduce to separate one-particle problems.

This enables precomputation, lookup, and meet-in-the-middle attacks.

A genuinely interacting system would need to demonstrate that this factorization no longer applies and that the interaction creates useful inversion difficulty.

Merely adding interactions is not enough.

---

# 8. HISTORICAL PLANE-SWITCHING EXPERIMENTS

## 8.1 Simple public 2D-to-3D gateway

A previous experiment added a public gateway:

z = (x + 2y + 17) mod p.

The attacker:

1. Enumerated possible 2D histories forward.
2. Reversed possible post-gateway histories from the public final point.
3. Matched the intermediate coordinates.
4. Replayed candidate histories for validation.

The tests recovered the original histories at total hidden input lengths of 16, 24, 32, and 36 bits.

MITM successfully defeated the tested gateway.

The simple public gateway is rejected.

## 8.2 Important lesson

A fictional restriction that pursuers cannot leave the 2D plane is not a mathematical security property.

If the public rules permit the Speedster to switch planes, the attacker can execute the same rules computationally unless there is a genuine asymmetry.

The broader plane-switching idea remains unresolved.

The exact intended transition equations need to be specified independently.

---

# 9. SIGNAL-CONCEALMENT AND DIVERSION EXPERIMENTS

These experiments tested the information-leakage layer, not the full particle dynamics.

## 9.1 Six-route illustration

One illustration used:

- One original Speedster.
- Five Time Wraths.
- Six apparent trajectories.
- Five pursuers.

The original took route A, while the Wraths took routes B, C, D, E, and F.

The intended purpose was to see whether the original could remain concealed while the attacker pursued the decoys.

## 9.2 Pursuer-count result

If there are R decoys and one genuine trajectory, there are R+1 possible trajectories.

If an attacker assigns R pursuers uniformly to R distinct trajectories, exactly one trajectory is left unpursued.

The probability that the genuine trajectory is the one left unpursued is:

P(escape) = 1/(R+1).

This is only a random-allocation result.

It does not protect against an attacker who can identify the genuine route computationally.

Therefore, simply increasing the number of Wraths is not sufficient.

## 9.3 Missing-signal leakage

If five Wraths emit signals and the original emits none, the sixth silent route identifies the genuine particle.

This is a direct failure.

The original must not be identifiable through the absence of a signal.

## 9.4 Ideal exchangeable signals

An idealized control gave all six routes statistically identical signals.

Under the assumptions of identical independent signal distributions and no additional leakage, the signal observations alone do not reveal which route is genuine.

This is a mathematical concealment condition, not proof that the particle system can implement it.

Repeated observations, timing, stable identity, route metadata, and other side channels must also be tested.

## 9.5 Diversion and false-target lesson

A false target can mislead a naive pursuer.

However, if the signal or route behaviour makes it obvious that the fake is a decoy, an informed attacker can simply pursue the genuine candidate.

The fake needle must therefore be convincing even to an informed attacker who knows the public construction.

No successful mathematical implementation of this property has yet been demonstrated.

---

# 10. PREVIOUS CSP + REMNANT COUPLING PILOT

A separate sandbox experiment tested whether a locked CSP could be combined with a simplified single-survivor remnant mechanism.

This was a new toy prototype reconstructed from high-level notes.

It was NOT the exact historical remnant model and NOT the final Speedster / Time Wrath architecture.

## 10.1 Toy model

The prototype used one initial particle and exactly one final survivor.

State:

(plane, x, y, u, decay)

Parameters:

- Three planes.
- x and y modulo 65521.
- 24-bit fixed-point logistic state.
- Q = 2^24 - 1.
- Initial state: (0, 7, 19, floor(0.237Q), 0).

Each CSP input bit controlled one generation.

The logistic update was:

u_next = floor(4u(Q-u)/Q).

Three routes were generated.

The route-dependent decay was:

delta(r) = 1 + ((u_next mod 3 + plane + input_bit + r) mod 3).

The public threshold delta <= 1 retained exactly one route and pruned the other two.

The surviving route was:

r* = (-(u_next mod 3 + plane + input_bit)) mod 3.

The plane and coordinates were then updated using one of three determinant-1 affine maps modulo 65521.

The public output was the final state of the sole survivor.

## 10.2 Results

Four small instances were tested:

| n | Exact CSP solutions | CSP solutions matching target | MITM time |
|---:|---:|---:|---:|
| 24 | 176 | 1 | 0.057 s |
| 24 | 148 | 1 | 0.065 s |
| 36 | 352 | 1 | 6.793 s |
| 36 | 348 | 1 | 6.112 s |

The target remnant output reduced hundreds of valid CSP assignments to exactly one in each tested instance.

This is an interesting uniqueness observation.

However, a meet-in-the-middle attack recovered the remnant preimages.

The hypergraph then acted as a filter.

At n=36, the attack enumerated 262,144 prefix candidates and 262,144 suffix candidates.

The recovered candidate satisfying the remnant output and hypergraph was found in seconds.

The remnant representation also had at most:

3 × 65521²

possible input-dependent outputs for fixed n, approximately 33.58 bits.

## 10.3 Verdict

- Target binding reduced CSP solution multiplicity: **EXPERIMENTALLY SUPPORTED** in four small samples.
- The toy remnant resisted inversion: **DISPROVEN** by the MITM attack.
- The combination added meaningful hardness: **NOT DEMONSTRATED**.
- Post-quantum security: **NOT ESTABLISHED**.

Do not integrate this toy into the intended architecture or treat its results as evidence that the historical construction is hard.

---

# 11. OTHER FAILED COUPLING APPROACH

A separate experiment tried global coupling with chaotic pruning and a subset-sum output.

For an n-bit input x:

g(x) = sum_i a_i x_i mod q.

Each particle received a coupled initialization:

z_i = (salt_i + alpha_i g(x)) mod q.

A fixed-point logistic recurrence was applied four times.

Particles survived according to a deterministic pruning rule.

The survivor bitmask was:

s = x AND pruning_mask(g(x)).

The public output was:

y = sum_i w_i s_i.

This introduced global coupling between particle decisions.

However, the output disclosed enough subset-sum structure for meet-in-the-middle.

The attack:

1. Recovered candidate survivor masks from y.
2. Enumerated compatible supersets.
3. Checked the public coupling and pruning rules.
4. Returned any valid input.

The attack found valid preimages in all tested cases, including larger attack-only instances up to n=30.

**Verdict:** The tested subset-sum global-coupling construction is rejected as a hardness mechanism.

The fact that the particle decisions are globally coupled does not help if the output exposes a recoverable survivor mask.

---

# 12. RECURRING CRYPTOGRAPHIC ATTACKS AND FAILURE MODES

Keep these failure modes in mind whenever a new model is proposed.

## Alternative valid histories

The attacker needs any valid history, not necessarily the planted original.

A construction can hide the exact original and still fail if another valid history is easy to find.

## Meet-in-the-middle

If a process can be divided into a searchable prefix and suffix, the attacker can match intermediate states.

## State compression

A huge number of histories may map to a small number of distinct states.

The attacker searches distinct states, not the number of histories.

## Independent-lineage factorization

If particles evolve independently, the population problem can reduce to separate single-particle problems.

## Ancestry loss

If the final output loses ancestry, it may be impossible to distinguish original-only, remnant-only, and mixed survivors.

The desired success condition must be mathematically precise.

## Public deterministic transitions

A rule that lets the original perform a transition also lets the attacker simulate it unless a genuine computational asymmetry exists.

## Signal leakage

Differences in timing, route identity, survivor count, repeated observations, missing signals, or stable fingerprints can reveal the genuine particle.

## Output leakage

An apparently compact output may expose additive, subset-sum, or other structure that makes reconstruction efficient.

## Many-to-one maps

Loss of information does not itself establish one-wayness. A map may have many preimages but still admit an easy method of finding one.

---

# 13. CURRENT RESEARCH POSITION

As of 22 December 2026:

## Core architecture

- The user has restated the original Speedster / Time Wrath concept.
- The sequential parent-child creation chain is confirmed.
- Every parent remains active after creating a child.
- Shared history and divergent futures are core rules.
- Every candidate is intended to claim to be genuine through a signal.
- The original initially takes a false path.
- The original eventually takes the genuine path and switches from 2D to 3D.
- The concealment strategy combines disguising the genuine particle and planting a fake needle.
- The genuine particle is intended to leave the 2D haystack.
- The exact mathematical rules are not yet finalized.

## Historical construction

- Möbius geometry was rejected as a hardness source.
- Stage 9I is a historical prototype, not the current intended architecture.
- Logistic pruning is interesting but not a demonstrated one-way mechanism.
- The simple public 2D-to-3D gateway was defeated by MITM.
- The plane-switching idea remains unresolved.

## Mathematical directions

The user wants to investigate all six directions systematically:

1. State-dependent hypergraph / causal rewriting.
2. Chemical reaction networks / Petri-net dynamics.
3. Causal sets / partial-order history reconstruction.
4. Non-confluent dynamic rewriting.
5. Automatically evolved dynamical systems.
6. Meta-complexity / computational depth.

## Hypergraph / CSP

- Degree-5 regular 6-in-12 locked CSP is the current benchmark.
- It is known prior art, not a new primitive.
- Four independent n=96 instances were eventually solved by CryptoMiniSat.
- All successful assignments were valid alternatives.
- n=108 tests had not started in Luna's latest report.
- A capped n=108 campaign was recommended but remains a pending decision.

## Combined construction

- A simplified CSP + single-survivor toy was tested.
- It showed target binding can reduce solution multiplicity.
- MITM defeated the toy remnant layer.
- No hardness amplification was demonstrated.
- The exact intended Speedster / Time Wrath construction has not yet been combined with the hypergraph in a faithful experiment.

## Overall conclusion

No new post-quantum one-way function or signature construction has been established.

The research remains exploratory.

---

# 14. IMMEDIATE PRIORITIES AND NEXT STEPS

The immediate priorities are:

1. Finish recording the user's complete intended Speedster / Time Wrath rules.
2. Resolve the remaining architecture questions without assumptions.
3. Formalize the exact state, history, creation, signal, path, and plane-switching rules.
4. Continue the systematic study of the six mathematical directions.
5. Decide whether to complete the capped n=108 standalone CSP campaign.
6. Identify a mathematically justified mechanism for the fake needle and concealed plane transition.
7. Build a faithful forward model only after the required rules are known.
8. Test the model against structural attacks before scaling.
9. Evaluate the hypergraph alone, remnant alone, and the combined target-conditioned construction separately.
10. Preserve every failure and update the decision record.

Do not start a large experiment merely because a model can be implemented.

Every experiment should answer a specific question and have a clear failure condition.

---

# 15. DOCUMENT MAINTENANCE RULES

This document is intended to be the persistent source of truth across future conversations.

Whenever a materially new finding, equation, construction change, or research decision occurs:

1. Ask the user whether the master document should be updated.
2. If the user agrees, provide copy-ready Markdown.
3. Prefer replacing the relevant section over appending repetitive history.
4. Preserve the reasons behind rejected approaches.
5. Clearly label new results, hypotheses, corrections, and pending decisions.
6. Never silently merge different prototypes.
7. Never promote an unverified equation into the finalized architecture.
8. Keep the current status and next steps accurate.
9. Record exact equations, parameter choices, test seeds, and relevant artifact names when they matter.
10. Keep detailed experiment data in the research folder and summarize only the durable findings here.

## Source-of-truth hierarchy

When reconstructing the research context, use this priority:

1. Latest explicit user-confirmed decision.
2. This master context document.
3. Exact source code and reproducible experiment reports.
4. Historical chat discussions.
5. LLM summaries or interpretations.

If two sources conflict, flag the conflict rather than silently choosing one.

The assistant must ask the user when a material architectural detail is ambiguous.

**The user's intended construction must never be replaced by a historical prototype simply because the prototype has more complete equations.**



# 16. Terminology and Architecture Corrections

## 16.1 Correct terminology

The following terminology is authoritative:

- **Speedster:** The original particle we want to protect.
- **Time Remnants:** Copies created by the original Speedster or by other Time Remnants.
- **Time Wraths:** The attackers pursuing the Speedster and its Remnants.

Earlier sections that refer to Time Wraths as decoys should be interpreted as referring to Time Remnants.

## 16.2 Exact-copy creation

A new Time Remnant begins as an exact copy of its creator's complete mathematical state.

Confirmed rules:

1. The parent remains active after creating its child.
2. Parent and child share exactly the same history up to creation.
3. They immediately develop different futures.
4. The rule applies recursively to every descendant.
5. Every new child must have a future path different from its parent and all previously created particles.

Identical initial states under identical deterministic rules produce identical futures. Therefore, an explicit branching mechanism is necessary.

The mechanism must not reveal which particle is the genuine Speedster.

## 16.3 Collision definition

The user selected the following interpretation:

**No simultaneous physical collisions.**

For any two distinct particles i and j, after their futures diverge:

Position_i(t) ≠ Position_j(t)

at every subsequent shared time t.

The original parent-child overlap at the exact instant of copying is permitted.

Their geometric paths may cross at different times, provided the particles do not occupy the same position simultaneously.

This is an architectural requirement, not yet a proven property of a mathematical model.

## 16.4 Computational security objective

The desired objective is for exhaustive search to be the attacker's only viable approach.

The search must remain computationally infeasible against powerful classical computers and eventually quantum computers.

This is a target, not an achieved property.

We must investigate:

- Algebraic shortcuts.
- Meet-in-the-middle.
- Precomputation.
- Parallel algorithms.
- State compression.
- Alternative valid histories.
- Quantum search and quantum lattice attacks.

Generic quantum search can provide a quadratic speedup over brute force. Parameters must account for that.

---

# 17. New Direction — Future-Specific Computational Challenges

## 17.1 The original timing idea

The user proposed introducing a mathematical challenge that is known to be breakable but requires a meaningful amount of computation.

The initial illustration was a challenge requiring approximately three seconds to break.

While a Time Wrath investigates a particle's history or future, that particle creates another Time Remnant.

The attacker must now investigate another candidate while the creation process continues.

The purpose is to exploit the time between successive Remnant creations.

Three seconds is illustrative only. No fixed delay has been selected.

Actual cryptographic delays are computational properties, not guaranteed wall-clock durations.

## 17.2 Shared-history problem

All descendants share their ancestral history.

Therefore, if an attacker reconstructs the shared history once, it may reuse that information across many descendants.

Giving every Remnant an identical historical challenge does not necessarily multiply attacker work.

We therefore considered three possible challenge targets:

- History reconstruction.
- Future reconstruction.
- Genuine-versus-decoy identity.

**Decision: investigate future reconstruction.**

Identity-revealing challenges were rejected as the primary approach because learning which candidate is genuine directly defeats the concealment architecture.

## 17.3 Future-specific challenges

Every particle develops a different future.

The proposed mechanism is to associate a fresh computational challenge with each future.

Intended properties:

1. The shared history should not reveal the future seed.
2. Each future should have fresh, independent challenge information.
3. Solving a parent’s future challenge should not automatically reveal a child’s future.
4. The original Speedster already knows its intended future.
5. The attacker receives only the delayed public information.
6. New Remnants may be created while the attacker is solving earlier challenges.

This is a research hypothesis, not a finalized cryptographic design.

## 17.4 Parallelism problem

Independent challenges can be solved simultaneously.

If there are R independent challenges and the attacker has R workers, the wall-clock delay may remain close to the delay of one challenge.

Therefore, simply adding more Remnants and assigning each an independent VDF is insufficient to guarantee an increasing attacker delay.

We began investigating sequential dependencies between future disclosures.

---

# 18. VDFs, Time-Lock Puzzles and PaperCraft

## 18.1 Bitcoin-style Proof of Work

We considered using the mathematics used by cryptocurrency miners.

Bitcoin-style proof of work repeatedly hashes different nonce values until a valid hash is found.

**Decision: REJECTED as a primary mechanism.**

Reasons:

- Independent challenges are highly parallelizable.
- More Remnants do not necessarily increase wall-clock delay.
- Generic quantum search can provide a quadratic speedup.
- It does not provide the sequential dependency required by our proposed architecture.

Retain it only as a comparison, not as a candidate mechanism.

## 18.2 VDFs

A Verifiable Delay Function has three important properties:

1. Its evaluation requires sequential computation.
2. Its output is uniquely determined by the input and delay parameter.
3. Its result can be verified substantially faster than recomputing it.

The sequentiality objective must hold against parallel adversaries.

VDFs are relevant because each future could be associated with a delayed computation.

However, independent VDFs can still be evaluated concurrently.

A VDF does not automatically hide a particle's future or prevent an attacker from tracking its currently visible position.

## 18.3 Time-Lock Puzzles

A Time-Lock Puzzle encrypts information so that it becomes accessible only after a prescribed amount of sequential computation.

This is more directly relevant to our objective than a VDF alone.

The intended use:

- The Speedster privately knows its future.
- The future seed is encrypted inside a Time-Lock Puzzle.
- The attacker sees the public puzzle but cannot immediately recover the seed.
- After the sequential delay, the future information becomes available.

We should encrypt a compact future seed rather than an entire trajectory whenever a seed can efficiently generate the trajectory.

## 18.4 PaperCraft

**PaperCraft: Lattice-based Verifiable Delay Function Implemented**

Osadnik, Kaviani, Cini, Lai and Malavolta, IEEE S&P 2025.

Paper: https://eprint.iacr.org/2025/879

Repository: https://github.com/osdnk/papercraft

Important findings:

- PaperCraft implements a lattice-based VDF.
- Its mathematical foundation uses SIS-related assumptions, vSIS and an exact-binary sequential computation relation.
- Its sequentiality argument depends on a conjectured sequential SIS assumption.
- The construction includes a proof system that verifies the computation trace.
- It offers a plausible post-quantum direction but is not proven secure against every quantum algorithm.

Reported performance includes:

- More than six minutes of sequential computation in a selected configuration.
- Approximately four hours of prover runtime.
- Approximately seven seconds of verification.
- Approximately 15 MB proof size and 80 MB witness size.

The published implementation is an academic proof of concept, not production-ready software.

**Decision:** Keep PaperCraft as a major candidate for investigation, but do not assume its existing implementation is practical for our architecture.

## 18.5 Lattice-based Time-Lock Puzzles

**Time-Lock Puzzles from Lattices**

Agrawal, Malavolta and Zhang.

Paper: https://eprint.iacr.org/2025/047

The paper provides two models:

| Model | Puzzle-generation cost | Solving cost |
|---|---|---|
| Preprocessing | O(log T) | O(T) |
| Plain | O(sqrt(T)) | O(T) |

The bounds ignore security-parameter factors.

The construction uses:

- A sequential function.
- Succinct randomized encodings or reusable garbled circuits.
- Circular small-secret LWE.

It offers a plausible post-quantum foundation.

The base puzzle syntax hides a one-bit secret:

PGen(pp, s), where s ∈ {0,1}.

A complete 256-bit future seed would therefore require an appropriate multi-bit extension, such as a bundle of independently randomized one-bit puzzles.

A formal security argument for that extension and its use in our nested architecture remains necessary.

## 18.6 Important correction: sequential-function compatibility

Two related mathematical functions appeared in our research:

The lattice Time-Lock Puzzle paper identifies the following candidate:

f_A(x) = G^(-1)(Ax) mod q.

Lai and Malavolta's 2024 lattice timed-cryptography paper defines:

f_A(x) = -A G^(-1)(x) mod q.

Paper: https://eprint.iacr.org/2024/540

PaperCraft uses the latter ordering.

**These functions are not identical merely by changing a sign.** The order of matrix multiplication and binary decomposition differs.

They share related lattice/Ajtai-hash ideas, but their sequentiality assumptions and exact domains must be analysed separately.

The lattice TLP compiler requires an output-only sequential function: an attacker must not compute f^T(x) substantially faster than the sequential evaluation.

Lai and Malavolta formulate an exact-binary sequential relation and provide evidence for its hardness, but its precise compatibility with the output-only TLP assumption must be established.

**Decision:** Do not claim direct PaperCraft-to-lattice-TLP compatibility until this issue is resolved.

---

# 19. Chained Time-Lock Puzzles — Important Prior Art

## 19.1 Discovery

Abadi and Kiayias introduced:

**Multi-instance Publicly Verifiable Time-lock Puzzle and its Applications**

Financial Cryptography 2021.

Paper: https://doi.org/10.1007/978-3-662-64331-0_28

They introduced Chained Time-Lock Puzzles (C-TLP).

The objective is to disclose multiple locked messages sequentially without requiring the attacker to solve all puzzles in parallel.

Their construction hides the next stage's random generator inside the current stage's locked message.

After solving one stage, the next generator becomes available.

## 19.2 Important precomputation attack

The paper explicitly describes an insecure naive chaining approach.

If every future puzzle generator is publicly available, the attacker can precompute the corresponding repeated computations in parallel.

After the first puzzle unlocks, the later puzzles can be solved without paying the intended additional sequential delay.

The lesson is:

**The entire next challenge must remain hidden, not merely its final message.**

## 19.3 Security limitation

The concrete C-TLP construction uses RSA unknown-order groups, factoring hardness, and sequential modular squaring.

It is not suitable for our post-quantum objective because of Shor's algorithm.

**Decision:** Use C-TLP as a protocol-design reference, not as the cryptographic instantiation.

Our research question is whether its next-generator-privacy principle can be implemented using lattice-based Time-Lock Puzzles.

---

# 20. Multi-Remnant TLP Pilot

A first architecture/scheduling simulation tested independent future challenges, reused challenges, and nested dependencies.

This was not a cryptographic implementation.

Parameters:

- T = 10,000 abstract sequential work units per challenge.
- New Remnants issued every 100 work units.
- One attacker worker per Remnant.

Results:

| Remnants | Independent puzzles | Same challenge reused | Nested serial dependency |
|---:|---:|---:|---:|
| 2 | 10,100 | 10,000 | 20,000 |
| 5 | 10,400 | 10,000 | 50,000 |
| 10 | 10,900 | 10,000 | 100,000 |
| 20 | 11,900 | 10,000 | 200,000 |

These are abstract work units, not seconds.

Findings:

1. Independent puzzles can be processed concurrently.
2. Reusing the same sequential-function input allows the attacker to reuse a previous result.
3. A true nested dependency can serialize disclosure if the next challenge is unavailable until the preceding stage is solved.

The nested result is an idealized dependency model, not a cryptographic security theorem.

A tiny lattice-map sanity check also used:

- n = 3.
- q = 16.
- State space = 4,096.
- T = 1,000.

The complete state space was easily precomputed. This experiment only validated small-model implementation and state-reuse behaviour.

Classification: **Architecture pilot, not cryptographic evidence.**

---

# 21. Nested Future-Disclosure Experiment

A second prototype used:

- Iterated SHA-256 as a toy delay function.
- AES-256-GCM for authenticated encryption.
- Six stages: one original plus five Remnants.
- Fresh 256-bit future seeds and challenge inputs.
- 4,000 iterations per stage.

Results:

| Scenario | Sequential work/depth |
|---|---:|
| Entire next challenge hidden | 24,000 |
| Future challenge inputs public | 4,000 |
| Same challenge input reused | 4,000 |

The protected toy chain recovered all six future seeds in order.

Ciphertext tampering was rejected by AEAD authentication.

Findings:

1. Hiding only the route message is insufficient.
2. The complete next challenge must remain hidden.
3. Fresh inputs are essential.
4. Domain-separating a key derivation does not repair repeated sequential-function inputs.
5. Independent future challenges can be precomputed in parallel when their inputs are public.

This validates dependency logic only.

SHA-256 iteration is not a lattice VDF or a formally established Time-Lock Puzzle.

---

# 22. Proposed Post-Quantum Chained TLP

## 22.1 Objective

Build a chained future-disclosure mechanism using a lattice-based Time-Lock Puzzle rather than RSA repeated squaring.

The entire next-stage puzzle must remain encrypted until the previous stage unlocks.

## 22.2 Candidate protocol

For each stage i:

1. Sample a fresh 256-bit random stage key K_i.
2. Create a bundle B_i of 256 independently randomized one-bit lattice TLP instances, one for each key bit.
3. Associate the stage with its particle-specific future seed M_i.
4. Encrypt the future seed and the complete next-stage puzzle bundle:

   C_i = AEAD.Enc(K_i, M_i || B_(i+1) || metadata_(i+1))

5. Publish the initial puzzle bundle and the encrypted stage records.
6. Keep later puzzle bundles hidden inside earlier authenticated ciphertexts.

The attacker:

1. Solves B_1 to recover K_1.
2. Decrypts C_1.
3. Obtains M_1 and the complete next puzzle bundle.
4. Solves the next stage.
5. Continues until the final stage.

The Speedster already knows its future information and does not need to solve the public puzzles to move along its intended route.

This is a research proposal, not a proven construction.

## 22.3 Why the entire next puzzle must be hidden

Every later stage's encoded input, masks, metadata, and puzzle description must remain inaccessible until the previous key is recovered.

If only the route message is encrypted while later sequential-function inputs are visible, the attacker can precompute later stages in parallel.

Every stage must use fresh, unpredictable challenge inputs.

Repeated or publicly predictable inputs allow computation reuse or precomputation.

## 22.4 Multi-bit key extension

The base lattice TLP syntax hides one bit.

Proposed extension:

B_i = (PGen(pp, K_i[1]), ..., PGen(pp, K_i[256])).

All 256 puzzles within a stage can be solved in parallel.

The delay per stage remains T in the ideal model, while total work and puzzle size increase with the number of bits.

A formal multi-instance/hybrid security argument is required.

The base paper's reusable construction is relevant, but it does not automatically prove security of our complete correlated, nested protocol.

## 22.5 Shared setup versus fresh setup

Two versions remain under consideration:

**Shared public setup**

- One reusable public parameter set.
- Lower setup cost.
- Requires a multi-instance sequentiality argument under the same fixed public function.

**Fresh setup per stage**

- Separate parameters for each stage.
- Potentially stronger isolation between stages.
- Higher setup cost.
- Later setup data must itself remain hidden until the previous stage unlocks.

No final decision has been made.

## 22.6 Security assumptions and proof obligations

The proposed construction needs:

1. Output-only sequentiality of the selected lattice function.
2. Security of the lattice TLP and its reusable garbling/SRE.
3. Circular small-secret LWE security.
4. A secure multi-bit key-release extension.
5. Multi-instance security under shared setup.
6. A proof that the complete next puzzle remains hidden until the preceding stage unlocks.
7. AEAD security and correct domain separation.
8. Resistance to precomputation and parallel attacks.
9. Quantum security analysis.
10. Correct handling of any partial-function failures.
11. A precise schedule for challenge generation and publication.
12. A mapping from the linear disclosure chain to the branching Remnant architecture.

Do not claim post-quantum security merely because the construction uses lattices.

---

# 23. Post-Quantum Chained TLP Toy Pilot

A further prototype tested the proposed wrapper.

Parameters:

- Five stages.
- 1,000 SHA-256 iterations per one-bit challenge.
- 256 independently randomized one-bit challenges per stage key.
- AES-256-GCM authentication.

Results:

- All five future messages were recovered correctly.
- Total hash work: 1,280,000 evaluations.
- Ideal protected-chain depth: 5,000 sequential iterations.
- If all challenge vectors are public: depth falls to 1,000.
- Reusing the same challenge vector allows one result to unlock all stages.
- Ciphertext tampering was rejected.

**Classification:** Protocol-logic simulation only.

This experiment did not implement:

- PaperCraft.
- The lattice TLP.
- SIS or SIS-Seq.
- Circular small-secret LWE.
- Reusable lattice garbling.
- A formal multi-instance security proof.
- Quantum attacks.

The prototype validates the wrapper's intended dependency structure, not cryptographic security.

---

# 24. What the Candidate Construction Would and Would Not Provide

## Intended benefit

A true nested chain can delay disclosure of later futures.

The attacker cannot begin solving a later puzzle if its complete description is genuinely hidden until the previous stage is unlocked.

This can create a sequential information-release schedule.

## Limitations

1. Independent branches can still be investigated in parallel if their challenges are exposed.
2. A linear puzzle chain does not automatically represent the branching parent-child future tree.
3. Delaying future information does not hide a particle's current observable position.
4. The attacker may identify the genuine particle through signals, route behaviour, or other leakage.
5. The original's head start must be modelled precisely.
6. The chain must not reveal which future belongs to the genuine Speedster.
7. Future disclosures might themselves reveal useful information about the branch structure.

The chain does not yet guarantee that the attacker will pursue the fake needle or fail to identify the original.

---

# 25. Standalone Hypergraph/CSP Campaign — Final n=108 Results

Luna completed the previously assigned capped n=108 attack campaign.

## 25.1 Instance integrity

Four independent instances:

- 20261222108
- 20261222109
- 20261222110
- 20261222111

All four passed integrity checks:

- n = 108.
- 45 hyperedges.
- 12 distinct variables per hyperedge.
- Every variable has degree 5.
- Planted assignment has 54 ones.
- Every hyperedge has planted sum 6.
- JSON/CNF correspondence valid.
- GF(2) rank = 45.
- GF(2) nullity = 63 = 7n/12.

## 25.2 Solver results

| Instance | Configuration | Seed 1 | Seed 2 | Seed 3 |
|---|---|---|---|---|
| 20261222108 | CNF-only | TIMEOUT | TIMEOUT | TIMEOUT |
| 20261222108 | Explicit XOR | TIMEOUT | SAT, 34.381 s | TIMEOUT |
| 20261222109 | CNF-only | TIMEOUT | TIMEOUT | TIMEOUT |
| 20261222109 | Explicit XOR | TIMEOUT | TIMEOUT | TIMEOUT |
| 20261222110 | CNF-only | TIMEOUT | TIMEOUT | TIMEOUT |
| 20261222110 | Explicit XOR | TIMEOUT | TIMEOUT | TIMEOUT |
| 20261222111 | CNF-only | TIMEOUT | TIMEOUT | TIMEOUT |
| 20261222111 | Explicit XOR | TIMEOUT | TIMEOUT | TIMEOUT |

Totals:

- 24 solver runs.
- 1 SAT.
- 23 TIMEOUT/UNKNOWN.
- 0 UNSAT.

The successful solution was independently validated against the exact-6 constraints, CNF and explicit XOR equations.

It was classified as an alternative valid assignment, not the planted assignment or its complement.

The checkpoint was successfully recovered after a clean restart.

No extended 300-second tests or n=120 tests were run.

## 25.3 Comparison and decision

At n=96, all four independent instances were eventually solved by CryptoMiniSat, with successful runtimes ranging from approximately 37 to 283 seconds.

At n=108, only one of 24 runs succeeded within the initial 60-second limit.

This indicates a meaningful increase in difficulty for the tested solver and configurations.

It does not establish asymptotic or cryptographic hardness.

**Decision: Stop standalone CSP scaling at n=108 for now.**

Preserve the benchmark and its results for comparison when the actual Remnant/hypergraph construction is ready.

Do not continue increasing n without a specific research question.

---

# 26. Current Research Decisions

The following decisions are now authoritative:

1. Time Wraths are attackers; Time Remnants are copies.
2. A child begins as an exact copy of its creator's complete state.
3. Every parent remains active after creating a child.
4. Parent and child share their complete history up to creation.
5. Futures diverge immediately after creation.
6. Distinct trajectories must not collide simultaneously after divergence.
7. The original and Remnants must remain indistinguishable through public signals.
8. The attacker can deploy as many pursuers as we create Remnants.
9. The original initially follows a false path before taking the genuine path.
10. The original eventually leaves the 2D haystack through a plane transition.
11. The concealment strategy combines disguising the genuine particle and planting a convincing fake needle.
12. Future-specific computational challenges are preferred over identity-revealing challenges.
13. VDFs and Time-Lock Puzzles are the focus of the computational-delay research.
14. PaperCraft is retained as a lattice-based VDF candidate.
15. The lattice-based TLP construction is retained as the more direct future-concealment candidate.
16. Bitcoin-style proof-of-work is rejected as a primary mechanism.
17. Abadi–Kiayias C-TLP is prior art and a protocol-design reference, not our post-quantum instantiation.
18. Hiding the entire next puzzle is necessary to prevent the demonstrated precomputation failure.
19. Repeated or predictable challenge inputs must be avoided.
20. A post-quantum chained TLP is a research proposal, not a proven construction.
21. Standalone CSP scaling is paused after n=108.
22. The hypergraph and Remnant combination has not yet been faithfully implemented or attacked.

---

# 27. Immediate Next Steps

1. Resolve the exact sequential-function compatibility issue between PaperCraft and the lattice TLP.
2. Determine whether the selected lattice function satisfies the output-only sequentiality requirement.
3. Analyse the multi-bit key extension and reusable setup.
4. Develop a formal security model for the chained lattice TLP.
5. Attack precomputation, correlated challenges, and parallel processing.
6. Determine how to map the linear chain onto a branching parent-child Remnant structure.
7. Define the actual public observations available to the Time Wraths.
8. Only after these questions are resolved, attempt a genuine lattice-based prototype.
9. Later, integrate the hypergraph/CSP and compare the remnant alone, CSP alone, and combined construction.

The next major research checkpoint is a proof-oriented security audit of the proposed post-quantum chained TLP.

No finalized equations for the complete Speedster architecture exist yet.

---

# 28. Supporting Research Papers and Artifacts

## Primary literature

1. Osadnik et al., *Papercraft: Lattice-based Verifiable Delay Function Implemented* (2025).  
   https://eprint.iacr.org/2025/879

2. Agrawal, Malavolta and Zhang, *Time-Lock Puzzles from Lattices* (2025).  
   https://eprint.iacr.org/2025/047

3. Lai and Malavolta, *Lattice-Based Timed Cryptography* (2024).  
   https://eprint.iacr.org/2024/540

4. Abadi and Kiayias, *Multi-instance Publicly Verifiable Time-lock Puzzle and its Applications* (2021).  
   https://doi.org/10.1007/978-3-662-64331-0_28

## Local experiment artifacts

- `remnant_tlp_multibranch_pilot.py`
- `remnant_tlp_multibranch_pilot_report.md`
- `nested_lattice_tlp_chain_pilot.py`
- `nested_lattice_tlp_chain_pilot_report.md`
- `nested_future_chain_aead_pilot.py`
- `nested_future_chain_aead_pilot_report.md`
- `post_quantum_chained_tlp_pilot.py`
- `post_quantum_chained_tlp_pilot/report.md`
- `post_quantum_chained_tlp_pilot/CANDIDATE_PROTOCOL.md`

## Luna's completed CSP campaign

- `n108_final_checkpoint.json`
- `n108_final_results.csv`
- `run_n108_final_campaign.py`
- `N108_FINAL_CAMPAIGN_REPORT.md`

These remain in the existing locked-CSP project folder.

## RESEARCH UPDATE — EXACT-BINARY SEQUENTIALITY ATTACK AUDIT

### Status: KEEP — no break found, but sequentiality remains unproven

We specifically attacked the **exact-binary lattice sequentiality mechanism** that underlies the current chained-TLP direction.

### Attack directions tested

1. **Published parallel/trapdoor attack**
   - The known attack obtains useful low-depth solutions only after relaxing the exact-binary constraint.
   - It therefore does not directly produce the required binary witness.

2. **Linear-relaxation + rounding**
   - Exploratory tests were run across small values of `T`.
   - No exact binary trace was recovered from the tested relaxed solutions.

3. **Midpoint / transcript gluing**
   - Any successful bridge still has to produce a valid exact-binary preimage.
   - No shortcut was identified.

4. **Quantum shortcut**
   - No known quantum method was found that converts the exact-binary relation into sublinear sequential depth.
   - This remains an open assumption, not a proven lower bound.

### Current classification

- **Published relaxed attack:** does not break exact-binary variant.
- **Exact-binary parallel shortcut:** no break found in our tested attack classes.
- **Quantum sequentiality:** unresolved.
- **Overall:** **plausible / experimentally supported, not proven secure**.

### Important unresolved issue

The exact function used by the lattice-TLP paper,

`f_A(x) = G^{-1}(A x)`

must still be formally reconciled with the related function analyzed by Lai–Malavolta / PaperCraft,

`f_A(x) = -A G^{-1}(x) mod q`.

They must **not** be treated as equivalent without a proof.

### Research decision

Do **not** discard the lattice sequentiality mechanism.

The next proof-oriented task is:

1. Establish the exact relationship between the two function orientations.
2. Determine whether the exact `G^{-1}(A x)` construction inherits the claimed sequentiality assumption.
3. Continue searching specifically for an **exact-binary parallel or quantum shortcut**.

This is still a **research candidate**, not yet a cryptographic foundation.

## RESEARCH PLAN — REQUIREMENTS FOR A DEFENSIBLE SECURITY CONCLUSION

### Current position

The exact-binary lattice iteration remains our leading sequentiality candidate.

- **Mathematics:** retained.
- **Known attacks:** no successful exact-binary break established in our investigated attack classes.
- **Sequentiality:** conjectural, not proven.
- **Quantum resistance:** unresolved.
- **Protocol security:** not established.

We may continue designing around this iteration conditionally, but must not describe it as a proven secure foundation.

### What we need to establish

Five requirements must be addressed:

1. **Formal attacker model**
   - Specify exactly what an attacker knows and controls.
   - Allow preprocessing of the public matrix before the challenge arrives.
   - Give the attacker a fresh random starting point afterward.
   - Account for classical parallelism, quantum computation, time, and memory.
   - Define precisely what it means to compute the correct output faster than sequential iteration.

2. **Mathematical security assumption**
   - Establish the exact relationship between the iteration and the SIS-Seq assumption.
   - Determine whether the assumption provides the output-only sequentiality required by the TLP.
   - Identify what is proven, conjectured, or merely supported by evidence.

3. **Independent cryptanalysis**
   - Fixed-matrix preprocessing.
   - Exact-binary trapdoor and recombination attacks.
   - Meet-in-the-middle and time-space trade-offs.
   - Massive parallelism.
   - Quantum shortcuts.
   - Multi-instance attacks using shared public parameters.

4. **Safe parameters and implementation**
   - Justify security parameters against classical and quantum attackers.
   - Verify exact-binary behavior and implementation correctness.
   - Examine proof-system assumptions and implementation failure modes.

5. **Complete protocol security**
   - Prove that future puzzle generators cannot be precomputed.
   - Analyze multi-puzzle and shared-parameter security.
   - Establish that chaining preserves sequential depth.
   - Verify encryption and metadata concealment.
   - Analyze the complete construction against quantum attackers.

### Immediate next task — Requirement 1

Formalize the attacker model before doing more implementation.

The model must explicitly permit:

- Public matrix `A` to be known in advance.
- Arbitrary feasible preprocessing of `A`.
- Persistent storage of preprocessing results.
- A fresh random challenge `x` arriving after preprocessing.
- Massive classical parallel computation.
- Quantum preprocessing and quantum online computation.
- Time-space trade-offs and multiple challenges.

The central question:

**After preprocessing the public matrix, can an attacker compute `F_A^T(x)` for a fresh random `x` with substantially less sequential depth than T?**

Do not treat solver timeouts or failed experiments as security proofs.

### Research discipline

Every conclusion must be labelled:

- Proven
- Experimentally supported
- Literature-supported
- Plausible
- Speculative
- Disproven
- Unresolved

Do not discard the entire Speedster/Time Remnant construction merely because this particular mathematical mechanism fails. First determine whether the failure is specific to the iteration, the TLP compiler, or the broader construction.

**Current status: Requirement 1 is pending user approval.**

## RESEARCH UPDATE — OUTPUT-ONLY SEQUENTIALITY AND MATRIX PREPROCESSING

### Correction: endpoint hardness versus trace hardness

Lai–Malavolta formulate two distinct conjectures:

1. Exact sequential-function conjecture:
   computing F_A^T(x) is inherently sequential.
   This is an endpoint-only claim.

2. SIS-Seq conjecture:
   finding the endpoint together with its complete binary
   computation trace is inherently sequential.

The first directly matches the sequential-function
requirement of the lattice TLP compiler.

The second supports the proof-system approach used by
Papercraft. We have no reduction from SIS-Seq to the
endpoint-only claim, and do not need to claim one if we
rely directly on the exact sequential-function conjecture.

### Fixed-matrix preprocessing

The LM paper describes an offline preprocessing attack
against the relaxed-norm SIS-Seq relation when A is fixed.
That attack does not directly satisfy exact binariness.

Nevertheless, fixed-A endpoint security with a separate
preprocessing window remains insufficiently established.

### Proposed construction: instance-carried matrix

Define:

    g(A,x) = (A,F_A(x))

where:

    F_A(x) = -A G^-1(x) mod q

Then:

    g^T(A,x) = (A,F_A^T(x))

Use a fresh uniformly random A for every puzzle.

Requirements:
- A and x must be encoded together as private input.
- A must not be published separately before puzzle release.
- A must not be reused across puzzles or chain stages.
- The public repeated circuit must be generic and independent
  of the sampled A.
- The SRE must hide both A and x until evaluation.
- The construction must preserve the required input and
  output distributions.

This allows us to rely on the LM random-(A,x) endpoint
sequentiality conjecture without granting an attacker a
matrix-specific preprocessing window.

### Current classifications

- Coordinate conjugacy: mathematically established.
- Coordinate implementation: 4,500 random sanity tests passed.
- Endpoint sequentiality: conjectured, not proven.
- Fixed-A preprocessing resistance: substantially exhausted as an attack-search result; no concrete polynomial-resource o(T) shortcut found.
- Fresh-A hidden-input design: plausible protocol adaptation.
- Quantum sequentiality: unresolved.
- Complete TLP security: conditional and unproven.

### Next research targets

1. Audit the instance-carried matrix construction against
   the complete reusable TLP proof.
2. Attack the random-(A,x) endpoint-only game directly.
3. Investigate classical parallel shortcuts.
4. Investigate quantum shortcuts.
5. Preserve the distinction between output-only hardness
   and trace-finding hardness.

   ## RESEARCH UPDATE — AEAD COMPOSITION AUDIT

### Result: Individual-link composition conditionally supported

We investigated whether encrypting the next-stage puzzle bundle
using a key whose bits are individually protected by lattice TLP
puzzles exposes a shortcut through candidate-key verification.

### Construction

For each stage i:

    K_i <- {0,1}^kappa

    B_i[j] = PGen(pp, K_i[j])

    C_i = AEAD.Enc(K_i, nonce_i, M_i, AD_i)

Where:
- B_i is the bundle of one-bit TLP puzzles.
- M_i includes the next-stage puzzle bundle B_(i+1).
- M_i must be independently generated from K_i.

### Attack considered

The attacker receives:
- All public TLP parameters.
- The TLP puzzle bundle.
- The AEAD ciphertext and authentication tag.
- Public metadata.

The attacker may perform preprocessing and test candidate keys
using the AEAD ciphertext.

### Hybrid proof sketch

Define hybrids that progressively replace the AEAD key bits
with independent random bits.

For each coordinate j, compare:
- The ciphertext using the genuine hidden puzzle bit.
- The ciphertext using an independent random bit.

A reduction against one-bit TLP security can construct both
candidate ciphertexts, run the wrapper adversary against both,
and use the difference in their outputs to distinguish the
hidden TLP bit.

For the transition:

    delta_j =
      ((p_00 - p_10) - (p_01 - p_11)) / 4

A non-negligible transition advantage would contradict
one-bit TLP security.

After all kappa replacements, the AEAD key is independent
of the TLP secret bits. AEAD IND-CPA security then hides
the message.

Proof target:

    Adv_wrapper <=
        O(kappa) * Adv_TLP
        + Adv_AEAD
        + negligible(lambda)

### Classification

- Candidate-key verification: covered by the proposed hybrid
  reduction for message confidentiality.
- Individual-link confidentiality: conditionally supported.
- Classical composition: proof sketch established.
- Quantum composition: conditional on quantum-secure TLP and
  AEAD assumptions.
- Key-dependent messages: not required if M_i is independent
  of K_i.
- Full chained serial composition: unresolved.

### Required implementation constraints

1. Fresh independent 256-bit key per stage.
2. Exactly one independently randomized TLP puzzle per key bit.
3. No duplicate puzzle encodings for the same key bit.
4. One AEAD ciphertext per stage key.
5. Fresh nonce and stage-specific associated data.
6. No current-key material inside its own plaintext.
7. Use a key-committing AEAD.
8. Evaluate classical and quantum generic key-search costs.

### Important limitation

This result covers an individual TLP-plus-AEAD link.

It does NOT prove that a chain of such links preserves additive
sequential depth against an attacker who preprocesses earlier
ciphertexts before later puzzle bundles are revealed.

### Next research target

Prove the complete chained composition:

Can an attacker use preprocessing on earlier ciphertexts,
shared setup parameters, or cross-stage correlations to reduce
the sequential depth required to unlock later stages?

Do not claim total delay L*T until this is established.

# 29. Quantum Attack Phase (2026-12-24)

## 29.1 Current status

The planned quantum cryptanalysis phase is now the final major attack
phase for the lattice/TLP core. Classical attack work is substantially
audited.

This does not mean that the construction is proven secure. The remaining
major attack question is whether a quantum adversary can shortcut the
sequential endpoint computation.

## 29.2 Target security question

For the exact-binary lattice sequential function

```text
F_A(x) = -A G^{-1}(x) mod q
```

with a fresh random instance `(A, x)`, the central question is:

```text
Can a quantum adversary compute F_A^T(x) in depth o(T)?
```

A total-work speedup is not by itself sufficient to break the
sequentiality claim. The relevant resource is sequential circuit depth,
or parallel time.

## 29.3 Quantum attack A — Grover / amplitude amplification

**Status:** No depth shortcut identified.

Grover-style search can reduce generic search work, but it does not by
itself remove the dependency chain:

```text
x -> F_A(x) -> F_A^2(x) -> ... -> F_A^T(x)
```

A search procedure whose verification oracle still requires the
`T`-step computation does not establish an `o(T)`-depth algorithm.

**Classification:** No attack found / analytically insufficient as a
sequential-depth break.

## 29.4 Quantum attack B — quantum walk / meet-in-the-middle

**Status:** No `o(T)`-depth shortcut identified.

A midpoint strategy can conceptually split the chain and search for
matching intermediate states, but the obvious forward/backward
evaluations still require roughly `T/2` sequential layers. No algebraic
structure was found that lets a midpoint be verified or generated
substantially faster for the exact-binary map.

Small exact-map collision/cycle diagnostics also did not reveal an
obvious exploitable short-cycle structure. These are only exploratory
diagnostics and are not security evidence.

**Classification:** No attack found / exploratory only.

## 29.5 Quantum circuit-compression / repeated-squaring check

The exact-binary iteration does not appear to remain closed under a
simple algebraic form that would permit an obvious
repeated-squaring-style shortcut. This is important because repeated
squaring is the standard way that some algebraic iterated functions lose
sequentiality.

Small-instance checks did not identify a compact composition rule for
`F_A^2`, `F_A^4`, and similar compositions. This is not a lower bound.

**Classification:** No simple algebraic shortcut found.

## 29.6 Quantum attack C — quantum preprocessing

**Status:** OPEN and remains the main unresolved quantum attack.

The attacker must be allowed a powerful preprocessing/advice phase on
the public function description and then challenged on a fresh random
`(A, x)`. The question is whether preprocessing can compress the online
depth to `o(T)`.

This is especially important because generic quantum-circuit
preprocessing results show that some iterated/cascade computations can
admit nontrivial depth compression. No known result has been established
to apply to the exact-binary lattice function, but this must be tested
rather than assumed away.

The preferred construction remains to use a fresh random `A` per
puzzle, carry `A` inside the sequential-function input, and prevent
matrix-specific future-stage preprocessing from becoming a public
reusable setup advantage.

**Classification:** Unresolved.

## 29.7 Quantum-phase verdict

**Current status:**

- Grover / amplitude amplification: no sequential-depth break found.
- Quantum walk / MITM: no sequential-depth break found.
- Simple circuit-composition / repeated-squaring shortcut: none
  identified.
- Quantum preprocessing / online compression: **OPEN**.

Therefore, the candidate remains alive but conjectural. The exact-binary
output-only sequentiality assumption is still not proved, and passing
the remaining preprocessing attack would not constitute a proof of
quantum security.

## 29.8 Overall attack-phase status

- Classical attacks -> mostly audited
- Quantum A/B -> no shortcut found
- **Quantum C: preprocessing -> remaining major attack**

After the quantum attack phase, the main remaining work is the formal
security reduction/proof, concrete parameter selection, and
implementation validation — not another planned family of basic
cryptanalytic attacks.

## 29.9 Evidence discipline

Do not describe the above as "quantum-secure" or "proven sequential."
The appropriate status is:

> Experimentally/analytically supported against the tested attack ideas;
> quantum preprocessing and asymptotic endpoint sequentiality remain
> unresolved.

# 30. Research Update — Quantum Attack Assessment

**Date:** 2026-12-24

## 30.1 Target

The candidate sequential function remains:

```text
F_A(x) = -A G^-1(x) mod q
```

where `A` is sampled from the specified lattice domain and `G^-1` is the
exact binary decomposition.

The principal security question is whether a quantum adversary can
compute `F_A^T(x)` with substantially less sequential circuit depth than
`T`.

This is a conjectural sequentiality assumption, not a proven
post-quantum security result.

## 30.2 Quantum attack assessment

| Attack | Assessment | Evidence classification |
|---|---|---|
| Grover / amplitude amplification | No direct method identified that removes the dependency between successive function evaluations. | Conceptual analysis; not a formal lower bound |
| Quantum meet-in-the-middle / walks | No concrete sublinear-depth endpoint algorithm established. | Conceptual analysis; unresolved |
| Quantum cascade precomputation | Published compression techniques apply to restricted circuit structures. Applicability to the exact lattice iteration remains untested. | Literature assessment |
| Quantum dynamic programming | Provides depth-width trade-offs for certain quantum recursions. Direct applicability to this classical function iteration is unestablished. | Literature assessment |

## 30.3 Relevant quantum-precomputation literature

### 30.3.1 Bene Watts, Chen, Helton and Slote (2025)

"Quantum precomputation: parallelizing cascade circuits and the
Moore-Nilsson conjecture is false."

https://arxiv.org/abs/2510.04411

The paper proves major depth reductions for controlled-unitary cascades
and gives reductions for broader controlled multi-qubit cascades.

It explicitly identifies general non-control cascades as a class that
its techniques do not immediately handle.

### 30.3.2 Bene Watts, Chen and Helton (2026)

"Parallelizing cascades of multicontrolled single qubit unitaries;
implications for 2D cascades."

https://arxiv.org/abs/2612.27007

Submitted 2026-12-16.

This extends cascade compression to multicontrolled single-qubit gates.
It does not establish compression of arbitrary full-state lattice
iterations.

### 30.3.3 Son, Gluza, Takagi and Ng (2025)

"Quantum Dynamic Programming."

https://arxiv.org/abs/2403.09187

Published in Physical Review Letters, 134, 180602 (2025).

It demonstrates exponential circuit-depth reductions for certain
quantum recursions, with increased circuit width and memory requirements.
Applicability to `F_A^T` has not been established.

## 30.4 Important correction to experimental evidence

A previous conversational update reported small toy results: 10/10
instances for one-step representation and 0/10 for later iterations,
together with specific ANF-degree measurements.

No reproducible experiment script or raw result artifact supporting
those exact figures has been located.

Those figures are therefore **not accepted as experimental evidence**
and must not be used to claim that the quantum attack was tested.

## 30.5 Current verdict

- No known attack in the reviewed literature has been shown to compute
  the exact candidate endpoint in sublinear depth.
- The 2025 and 2026 cascade-compression results have not been shown to
  represent the full-state lattice iteration.
- Quantum dynamic programming has not been shown to apply.
- No quantum lower bound for our exact function has been proved.
- The quantum-preprocessing applicability audit remains open.

**Decision: KEEP the candidate. Do not claim quantum security.**

**Classification:**

- Candidate validity: retained.
- Quantum resistance: plausible / unresolved.
- Quantum preprocessing: unresolved.
- Proven post-quantum sequentiality: not established.

## 30.6 Next experiment

Construct an explicit reversible quantum-circuit representation of the
exact map and test whether its repeated evaluation can be expressed as
any of the following:

1. Controlled multi-qubit cascades.
2. Multicontrolled single-qubit cascades.
3. 2D cascades.
4. Quantum dynamic-programming recursions.

For every proposed reduction, calculate:

- Online quantum circuit depth.
- Total circuit size.
- Number of qubits and ancillas.
- Preprocessing time and memory.
- Success probability.
- Whether the reduction works for arbitrary fresh inputs.

A reduction counts as a cryptanalytic break only if its resources fit
the stated adversary model and it obtains the required endpoint with a
meaningful depth advantage.

## 30.7 Primary references

- Lai and Malavolta, *Lattice-Based Timed Cryptography* (2024):
  https://eprint.iacr.org/2024/540
- Agrawal, Malavolta and Zhang, *Time-Lock Puzzles from Lattices*:
  https://eprint.iacr.org/2025/047
- *Quantum precomputation* (2025):
  https://arxiv.org/abs/2510.04411
- *Multicontrolled cascade parallelization* (2026):
  https://arxiv.org/abs/2612.27007
- *Quantum Dynamic Programming* (2025):
  https://arxiv.org/abs/2403.09187

# 31. Research Update — Reversible Arithmetic and Quantum Cascade Audit

**Date:** 2026-12-24

## 31.1 Objective

Investigate whether the exact-binary lattice sequential function can be
parallelized using reversible arithmetic and quantum cascade techniques
published in 2025–2026.

The target remains:

```text
F_A(x) = -A G^-1(x) mod q
q = 2^ell
```

where:

- `x` belongs to `Z_q^n`.
- `A` belongs to `Z_q^(n x nell)`.
- `G^-1(x)` is the exact coordinate-wise binary decomposition.
- State width: `k = nell`.

The security question is whether an adversary can compute `F_A^T(x)` in
online quantum circuit depth `o(T)`, with polynomial preprocessing,
circuit size, and memory.

## 31.2 Correct reversible representation

Since `F_A` is not assumed to be injective, an in-place transformation:

```text
|x> -> |F_A(x)>
```

is not generally a valid unitary operation.

The clean reversible oracle is:

```text
O_F: |x>|z> -> |x>|z XOR bits(F_A(x))>
```

The input is preserved and the output is written into a separate register.

A straightforward computation of `T` iterations uses successive state
registers:

```text
|x0, 0, ..., 0>
-> |x0, x1, 0, ..., 0>
-> ...
-> |x0, x1, ..., xT>
```

This creates a repeated `k`-control / `k`-target cascade.

The ordinary unrolled construction has depth `T D_F`, where `D_F` is the
depth of one map oracle. This is a construction cost, not a lower bound.

## 31.3 Reversible arithmetic implementation

Two clean CNOT/Toffoli implementations were constructed:

1. Ripple-carry modular addition.
2. A custom reversible Brent–Kung/Blelloch-style prefix carry scan.

The prefix implementation is independently constructed; it is not a
reproduction of the Draper–Kutin–Rains–Svore quantum carry-lookahead
adder.

### 31.3.1 Adder correctness

Both adders were checked as follows:

- Exhaustive verification of every input pair for widths `ell = 2,...,8`.
- 1,000 random input pairs per width for `ell = 9,...,32`.
- All outputs matched `a + b mod 2^ell`.
- All temporary scratch registers returned to zero.

### 31.3.2 Isolated adder measurements

| Width | Adder | Depth | Gates | Qubits | Toffoli |
|---:|---|---:|---:|---:|---:|
| 8 | Ripple | 22 | 89 | 47 | 28 |
| 8 | Prefix | 25 | 179 | 87 | 60 |
| 16 | Ripple | 38 | 185 | 95 | 60 |
| 16 | Prefix | 33 | 407 | 194 | 136 |
| 32 | Ripple | 70 | 377 | 191 | 124 |
| 32 | Prefix | 39 | 875 | 413 | 292 |

The prefix implementation eventually improves isolated addition depth,
but uses substantially more gates and qubits.

## 31.4 Full one-step lattice oracle

A clean reversible oracle for one iteration was assembled from:

- CNOT fan-out of input bits.
- Preparation of controlled coefficient terms.
- Modular addition trees.
- Output copying.
- Reverse computation to clean arithmetic workspace.

Parameters:

- `n = 2`
- `ell` in `{8, 16, 32}`
- One independently sampled matrix `A` per width.

The oracle was tested on random computational-basis inputs. Every tested
output matched the direct definition of `F_A`, and temporary scratch
registers returned to zero.

### 31.4.1 Full oracle resources

| Width | Method | Depth | Gates | Qubits | Toffoli |
|---:|---|---:|---:|---:|---:|
| 8 | Ripple | 92 | 5,832 | 1,329 | 1,680 |
| 8 | Prefix | 138 | 11,232 | 2,529 | 3,600 |
| 16 | Ripple | 144 | 25,028 | 5,492 | 7,440 |
| 16 | Prefix | 206 | 52,556 | 11,630 | 16,864 |
| 32 | Ripple | 224 | 103,188 | 22,224 | 31,248 |
| 32 | Prefix | 284 | 228,684 | 50,196 | 73,584 |

The resource depth is a conservative ASAP schedule of the actual
CNOT/Toffoli gate lists.

In this full-oracle implementation, the custom prefix adder loses to
ripple on total depth, gate count, and qubits. Its isolated-adder depth
advantage is outweighed by fan-out and prefix-network overhead.

These measurements are implementation results, not optimal circuit
bounds.

## 31.5 Important positive result — ripple carry is a 1D cascade

For an addition, define:

```text
p_i = a_i XOR b_i
g_i = a_i AND b_i
```

The carry recurrence is:

```text
c_1 = g_0
c_(i+1) = g_i XOR (p_i AND c_i),  i = 1,...,ell-2
```

The carry targets can be preloaded with `g_i` using parallel CNOTs.
The remaining update is:

```text
Toffoli(p_i, c_i; c_(i+1))
```

Each Toffoli has two controls:

- The previous carry `c_i`.
- A fresh propagate bit `p_i`.

Its target `c_(i+1)` becomes a control of the next Toffoli.

Therefore, this carry-propagation chain exactly matches the
one-dimensional multicontrolled cascade structure in:

Bene Watts, Chen and Helton (2026), *Parallelizing cascades of
multicontrolled single qubit unitaries; implications for 2D cascades.*

https://arxiv.org/abs/2612.27007

For `ell >= 4`, the parameter mapping is:

- Cascade length: `m = ell - 2`.
- Every gate is a 2-MultiC1 gate.
- `tau_j = 1`.
- `tau_max = 1`.
- `m_>1 = 0`.

Their Theorem 1.2.1, item 1, gives an exact QNC implementation with:

```text
D_carry = O(log ell)
```

and at most `ell - 3` ancillas for this carry chain.

**Classification: exact structural match to a published theorem.**

The mapping script checks the Boolean carry recurrence and verifies the
corresponding modular sum. It does not implement the paper's actual
cosine-sine-decomposition parallelization circuit.

**Important interpretation:** The theorem provides a real way to
parallelize an internal arithmetic subroutine. It does not remove the
dependency between successive complete lattice states.

## 31.6 Full 2D-cascade embedding — unresolved

The 2026 paper also gives a 2D cascade result.

Its grid is an `n x c` arrangement in which each single-qubit gate at
cell `(i,j)` is controlled by outputs of the immediately preceding
cells:

```text
(i-1,j)
(i,j-1)
```

The stated depth is `O(n log c)`, with `c` ancillas or the corresponding
MultiC1-depth result without ancillas.

Our full lattice oracle contains:

- Multiple output-coordinate dot products.
- Balanced trees of modular additions.
- Shared input-bit fan-out.
- Multiple output bits per iteration.
- A dense dependency from one complete state to the next.

No exact mapping has been constructed from the complete sum tree or the
repeated `F_A^T` dependency graph to the required 2D grid.

Two cases matter:

1. If the iteration axis is the grid height `n = T`, the theorem gives
   `O(T log c)`, which does not provide an `o(T)`-depth attack.
2. A potentially dangerous construction would put the iteration axis on
   the wide dimension `c = T`, while keeping grid height
   `n = poly(k)`. This could give a candidate bound `O(poly(k) log T)`.
   It would be sublinear in `T` only under an appropriate parameter-
   scaling relationship, such as `poly(k) log T = o(T)`.

**No such embedding has been found.**

The local two-predecessor condition is much stronger than simply having
a reversible arithmetic circuit.

## 31.7 Iterated resource projection

For the straightforward unrolled circuit, using the measured
`n = 2, ell = 32` one-step resources:

| Method | One-step depth | Projected depth at `T = 16` | Projected gates | Qubits with arithmetic workspace reused |
|---|---:|---:|---:|---:|
| Ripple | 224 | 3,584 | 1,651,008 | 23,184 |
| Prefix | 284 | 4,544 | 3,658,944 | 51,156 |

This remains linear in `T`.

The carry-chain theorem may lower the per-iteration depth factor, but
does not by itself remove the dependency:

```text
x_t -> x_(t+1)
```

## 31.8 Overall verdict

| Question | Result | Classification |
|---|---|---|
| Are the reversible adders correct? | Yes, under the stated tests | Experimentally validated |
| Can ripple carry be represented as a 1D cascade? | Yes | Exact structural match |
| Does the 2026 theorem parallelize that carry subroutine? | Yes, theorem gives `O(log ell)` depth | Literature-supported |
| Does the prefix adder improve the full oracle? | No, in the tested implementation | Experimentally measured |
| Does the full `F_A` oracle fit the 2026 2D cascade? | Not established | Unresolved |
| Does repeated `F_A^T` admit sublinear depth? | No attack constructed | Unresolved |

**Decision: KEEP THE CANDIDATE.**

Do not claim quantum security or proven sequentiality.

The exact-binary endpoint-sequentiality assumption remains conjectural.

## 31.9 Next experiment — full 2D embedding attack

The next attack must investigate whether the entire repeated lattice
computation can be embedded into the 2026 2D cascade or a fixed-dimensional
generalization.

Required tasks:

1. Construct the complete reversible circuit dependency DAG for one
   `F_A` iteration.
2. Represent the dot-product and modular-addition trees as explicit
   gate-level dependencies.
3. Try to embed the complete one-step circuit into the local
   two-predecessor grid.
4. Try to embed multiple iterations with the iteration count on the wide
   grid dimension.
5. Search for a polynomial-resource construction with candidate online
   depth `o(T)`.
6. Measure gate count, ancillas, peak live qubits, routing overhead,
   preprocessing cost, and circuit-description size.
7. Verify that the optimized construction computes the endpoint correctly
   for arbitrary fresh inputs.

A speedup that merely optimizes one map evaluation is not a
sequentiality break.

The attack succeeds only if the complete endpoint can be computed with
sublinear online depth and polynomial total resources under the stated
adversary model.

## 31.10 Reproducibility artifacts
**See Section 51.4 for corrected unpacked paths.**

The reversible arithmetic audit package contains:

- `reversible_lattice_arithmetic.py`
- `carry_cascade_mapping_test.py`
- `carry_cascade_mapping_results.json`
- `quantum_arithmetic_results_ell8.json`
- `quantum_arithmetic_results_ell16.json`
- `quantum_arithmetic_results_ell32.json`

The previous dense-block preprocessing package contains:

- `dense_precomputation_attack.py`
- `block_interaction_test.py`
- `four_russians_block_table.py`
- Raw JSON outputs for each tested setting.

**Workspace verification status:** The named reversible-arithmetic
scripts and JSON result files are not currently present in the workspace.
Only the prior dense-precomputation package's
`dense_precomputation_attack.py` was located. Accordingly, the reported
reversible arithmetic measurements should not be accepted as independently
reproducible until their scripts and raw outputs are restored.

## 31.11 References

- Lai and Malavolta, *Lattice-Based Timed Cryptography* (2024):
  https://eprint.iacr.org/2024/540
- Bene Watts, Chen, Helton and Slote, *Quantum precomputation* (2025):
  https://arxiv.org/abs/2510.04411
- Bene Watts, Chen and Helton, *Parallelizing cascades of
  multicontrolled single qubit unitaries; implications for 2D cascades*
  (2026):
  https://arxiv.org/abs/2612.27007
- Draper, Kutin, Rains and Svore,
  *A logarithmic-depth quantum carry-lookahead adder* (2006):
  https://arxiv.org/abs/quant-ph/0406142
- Cuccaro, Draper, Kutin and Moulton,
  *A new quantum ripple-carry addition circuit* (2004):
  https://arxiv.org/abs/quant-ph/0410184

# 32. Research Update — Quantum Preprocessing and Cascade Embedding

**Date:** 2026-12-24

## 32.1 Current research target

The candidate remains the exact-binary lattice sequential function:

```text
F_A(x) = -A G^-1(x) mod q
q = 2^ell
```

The state width is `k = nell`.

The central security question remains:

```text
Can a quantum adversary compute F_A^T(x) in online depth o(T)?
```

Total-work speedups are not sufficient to break the sequentiality
assumption. The investigation covers online quantum circuit depth,
preprocessing, circuit size, memory, ancillas, and success probability.

The exact-binary sequentiality assumption is conjectural. No quantum
lower bound has been established.

## 32.2 Important correction — function orientation

The apparent difference between:

```text
G^-1(Ax)
```

and:

```text
-A G^-1(x)
```

can be resolved algebraically.

Define:

```text
g = G^-1(A...)
h = A(G^-1(...))
```

The composition identity reported in the update is:

```text
g^T = G^-1 o h^(T-1) o A
```

for `T >= 1`.

For the negative-sign version, replace `A` with `-A`. When `A` is
uniformly sampled, `-A` has the same distribution.

**Conclusion:**

- The two orientations are related by an exact coordinate transformation.
- The iteration count is adjusted by one.
- Results can be transferred between orientations when boundary maps are
  accounted for.
- The transformation itself does not establish sequentiality or security.

This is a formula-orientation result, not an evidence of quantum
sequentiality.

## 32.3 Quantum attack status

| Attack | Result | Classification |
|---|---|---|
| Grover / amplitude amplification | No direct sequential-depth shortcut identified | No attack found |
| Quantum walk / MITM | No `o(T)` endpoint shortcut identified | No attack found |
| Simple repeated-squaring shortcut | No compact composition rule identified | Experimental structural diagnostic |
| 2025 quantum cascade precomputation | Does not directly cover the full-state control structure | Literature applicability gap |
| 2026 multicontrolled cascade | Applies to special single-target staircase structures | Partial applicability |
| Quantum Dynamic Programming | Required spectral-convergence conditions not established | No direct application established |
| Dense multi-control / multi-target preprocessing | No sublinear-depth algorithm constructed | Unresolved |
| Full 2D cascade embedding | Direct stationary-port approaches encounter structural obstructions | Unresolved |

Important papers:

1. Bene Watts, Chen, Helton and Slote (2025), *Quantum precomputation*:
   https://arxiv.org/abs/2510.04411
2. Bene Watts, Chen and Helton (2026), *Parallelizing cascades of
   multicontrolled single qubit unitaries; implications for 2D
   cascades*: https://arxiv.org/abs/2612.27007
3. Son, Gluza, Takagi and Ng (2025), *Quantum Dynamic Programming*:
   https://arxiv.org/abs/2403.09187

The reviewed results demonstrate significant parallelization for
particular cascade structures. None has been demonstrated to give a
sublinear-depth algorithm for the full exact-binary lattice iteration.

## 32.4 Dense Boolean dependency experiments

The map was exhaustively evaluated on small domains to investigate
whether repeated iteration creates local or sparse dependency structures.

### 32.4.1 Exact dependency results

Default campaign:

- `n = 4`
- `ell = 2`
- `q = 4`
- `k = 8`
- 20 independently sampled random matrices
- Iterations through `T = 5`

Mean dependency density:

| T | Mean dependency density | Mean fully dependent output bits |
|---:|---:|---:|
| 1 | 63.05% | 0.45 |
| 2 | 90.94% | 4.95 |
| 3 | 98.83% | 7.50 |
| 4 | 100% | 8.00 |
| 5 | 100% | 8.00 |

At `T = 4` and `T = 5`, every output bit depended on every input bit in
every tested instance.

Additional campaigns:

| State width | Instances | First tested complete interaction block |
|---:|---:|---:|
| 8 bits | 20 | `L = 4`, 18/20 complete |
| 12 bits | 20 | `L = 3`, 20/20 complete |
| 14 bits | 10 | `L = 3`, 10/10 complete |
| 16 bits | 6 | `L = 3`, 6/6 complete |

These are exact finite-domain observations for the stated toy instances.
They do not prove asymptotic density or quantum circuit-depth lower
bounds.

### 32.4.2 Additive block decomposition

One application of `F_A` admits an exact Four-Russians-style block-table
decomposition because it is additive in the binary input bits.

Exhaustive small-instance measurements verified:

| Parameters | Block table | Full truth table |
|---|---:|---:|
| `n = 4, q = 4, k = 8` | 160 bits | 2,048 bits |
| `n = 5, q = 4, k = 10` | 260 bits | 10,240 bits |
| `n = 4, q = 8, k = 12` | 384 bits | 49,152 bits |

However, mixed finite differences become nonzero across all tested
input-bit pairs after repeated iteration.

At `T = 3`, the tested interaction graphs were complete for:

- 20/20 instances at `k = 8`.
- 10/10 instances at `k = 10`.
- 6/6 instances at `k = 12`.

The base additive block-table strategy therefore does not transfer
directly to the iterated maps.

### 32.4.3 ANF and ROBDD tests

At `T = 5`, small-instance algebraic representations became dense.

| k | Mean ANF support / maximum | Mean max degree | Mean best-tested ROBDD nodes |
|---:|---:|---:|---:|
| 8 | 951.85 / 2,048 | 7.8 | 513 |
| 10 | 5,118.6 / 10,240 | 10 | 2,177 |
| 12 | 24,580.7 / 49,152 | 12 | 8,249 |

These results reject the tested simple representations as useful
compression methods. They are not lower bounds against other arithmetic
or quantum circuit representations.

## 32.5 Reversible arithmetic and cascade theorem result

A clean reversible oracle was constructed:

```text
O_F: |x>|z> -> |x>|z XOR bits(F_A(x))>
```

The input register is preserved because `F_A` is not assumed injective.

Two arithmetic implementations were constructed:

1. Ripple-carry modular addition.
2. A custom reversible Brent–Kung/Blelloch-style prefix addition.

Adder correctness:

- Exhaustive checks for widths 2 through 8.
- 1,000 random pairs per width from 9 through 32.
- All outputs correct.
- All scratch registers returned to zero.

### 32.5.1 Important positive result

The ripple-carry carry-propagation chain is exactly a one-dimensional
multicontrolled cascade.

Define:

```text
p_i = a_i XOR b_i
g_i = a_i AND b_i
```

The recurrence is:

```text
c_1 = g_0
c_(i+1) = g_i XOR (p_i AND c_i)
```

After parallel initialization, each carry update is:

```text
Toffoli(p_i, c_i; c_(i+1))
```

The target `c_(i+1)` becomes a control for the next gate.

For `ell >= 4`, the mapping into Theorem 1.2.1, item 1, of the 2026
cascade paper gives:

```text
D_carry = O(log ell)
```

with at most `ell - 3` additional ancillas for the carry chain.

**Classification: exact structural match to the published theorem.**

The mapping script verifies the carry recurrence. The paper's actual
cosine-sine-decomposition parallel circuit has not yet been generated or
benchmarked.

This is an internal arithmetic parallelization opportunity, not a break
of the full sequential function.

### 32.5.2 Full one-step oracle measurements

Parameters: `n = 2`, independently sampled matrix per width.

| Width | Method | Depth | Gates | Qubits |
|---:|---|---:|---:|---:|
| 8 | Ripple | 92 | 5,832 | 1,329 |
| 8 | Prefix | 138 | 11,232 | 2,529 |
| 16 | Ripple | 144 | 25,028 | 5,492 |
| 16 | Prefix | 206 | 52,556 | 11,630 |
| 32 | Ripple | 224 | 103,188 | 22,224 |
| 32 | Prefix | 284 | 228,684 | 50,196 |

In this full-oracle implementation, the prefix construction loses to
ripple on total depth, gates, and qubits.

These are measurements of the constructed circuits, not optimal circuit
bounds.

## 32.6 Fixed-grid cascade boundary audit

The 2026 2D cascade result uses a specific local geometry: each gate is
controlled by outputs of the immediately preceding cells above and to
its left.

The complete lattice transition does not automatically fit this geometry.

### 32.6.1 Stationary-port obstruction

In a stationary one-to-one state-port layout, every dependency must
respect the forward partial order of the grid.

A directed dependency cycle cannot be represented by strictly forward
edges while preserving distinct fixed port positions.

The exact toy dependency experiments found directed cycles in the tested
state dependency graphs.

This obstructs the tested stationary-port representation.

### 32.6.2 Moving-port / multi-iteration tests

For composed maps `F_A^L`, complete dependency blocks were observed in
the finite campaigns listed in Section 32.4.

When every output depends on every input across a block, all output ports
must be downstream of all input ports in the monotone grid ordering.

This suggests that a repeated fixed-grid embedding would need a growing
frontier or a more sophisticated encoding.

It is a structural obstruction for the tested layout, not a general
lower bound against all possible cascade embeddings.

### 32.6.3 Alternative state encodings

The following small-instance approaches were tested:

| Encoding | Samples | Cycles remaining |
|---|---:|---:|
| Invertible linear transformations | 72 | 72 |
| Random 100-gate reversible nonlinear transformations | 252 | 252 |

Neither tested family removed dependency cycles.

### 32.6.4 Monomial feature lifts

For `k = 8`, redundant encodings using Boolean monomial features were
tested.

| Maximum feature degree | Number of features | Exact update closure |
|---:|---:|---:|
| 1 | 9 | 0/12 |
| 2 | 37 | 0/12 |
| 4 | 163 | 0/12 |
| 8 | 256 | 12/12 |

The full degree-8 feature representation is the complete `2^8` feature
Boolean space. Its closure is exact but does not provide a useful
polynomial-size encoding as `k` grows.

**Classification:** sampled encoding strategies rejected; general
redundant encodings unresolved.

## 32.7 Quantum phase verdict

The following approaches have not produced an `o(T)`-depth endpoint
attack:

- Grover / amplitude amplification.
- Quantum walk / meet-in-the-middle.
- Simple repeated-squaring composition.
- Additive block-table reuse across iterations.
- Tested ANF and ROBDD compression.
- Direct application of the published special cascade models.
- Stationary fixed-port 2D embedding.
- Sampled invertible linear and reversible nonlinear state encodings.
- Low-degree monomial feature lifts.

The carry-chain theorem does apply to an internal arithmetic subroutine,
but it does not remove the dependency between full lattice iterations.

### 32.7.1 Current classification

- Exact algebraic orientation relationship: **reportedly proven**.
- Small-instance reversible arithmetic correctness:
  **experimentally reported, not yet reproduced**.
- Carry-chain cascade theorem applicability:
  **literature-supported / exact structural match**.
- Dense dependency growth in tested toy maps:
  **experimentally reported, not yet reproduced**.
- Stationary-port embedding obstruction:
  **structurally established for the stated layout**.
- General 2D/fixed-dimensional cascade embedding: **unresolved**.
- General redundant quantum encoding: **unresolved**.
- Exact-binary quantum sequentiality: **conjectural / unproven**.

**Decision: KEEP THE CANDIDATE. Do not claim quantum security.**

## 32.8 Next mathematical research target

The next task is to investigate whether an arithmetic redundant encoding
can make the complete transition local.

Specifically:

1. Investigate partial-sum and carry-state encodings.
2. Determine whether the enlarged state has exact update closure.
3. Measure encoding dimension and update-circuit size.
4. Test whether the representation is reversible and compatible with
   arbitrary fresh inputs.
5. Investigate whether the enlarged update can be embedded in a
   fixed-dimensional quantum cascade.
6. Account for all ancillas, gate count, routing, preprocessing, and
   online depth.

A candidate only counts as an attack if it computes the required endpoint
with meaningful `o(T)` online depth and polynomial total resources under
the declared adversary model.

Do not treat local arithmetic parallelization as a full sequentiality
break.

## 32.9 Reproducibility artifacts
**See Section 51.4 for corrected unpacked paths.**

Relevant research packages:

- `quantum_preprocessing_audit.zip`
- `quantum_preprocessing_dense_attack.zip`
- `quantum_arithmetic_2d_cascade_audit.zip`
- `quantum_cascade_boundary_audit.zip`

Important scripts and reports include:

- `quantum_preprocessing_structure_test.py`
- `dense_precomputation_attack.py`
- `block_interaction_test.py`
- `four_russians_block_table.py`
- `reversible_lattice_arithmetic.py`
- `carry_cascade_mapping_test.py`
- `FIXED_GRID_CASCADE_BOUNDARY_REPORT.md`
- `REVERSIBLE_ARITHMETIC_AND_2D_CASCADE_AUDIT.md`

**Workspace verification status:** The listed archive packages and most
named scripts and reports are not present in the workspace. The prior
dense-precomputation package exists only partially, and no raw outputs
were located for the reported reversible-arithmetic and cascade-boundary
campaigns. These experiments must remain finite-instance structural
diagnostics until their scripts and raw artifacts are supplied.

## 32.10 Overall research position

The exact-binary lattice candidate remains alive.

The classical attack work is substantially audited. The planned quantum
attacks have not found a sublinear-depth endpoint algorithm, but general
quantum preprocessing remains unresolved.

The most recent work has narrowed the attack target from generic quantum
cascade compression to:

> Finding an exact, polynomial-size redundant arithmetic encoding that
> makes the full repeated lattice transition local and parallelizable.

The next research phase should focus on that problem before moving to the
final security games, formal TLP reductions, parameter selection, and
implementation validation.

# 33. Latest Research Update — Functional Graphs, Adaptive Preimages, and Final Quantum-Security Stretch

**Date:** 2026-12-24

## 33.1 Status

The lattice/TLP research has reached the final focused stage.

The research should no longer repeatedly revisit previously tested
Grover, MITM, repeated-squaring, ordinary redundant-encoding, or
fixed-grid cascade ideas. The remaining work is to attack the complete
history-preserving computation of `F_A^T` under an explicitly frozen
quantum attacker model.

## 33.2 Functional-graph investigation

The exact-binary lattice map is:

```text
F_A(x) = -A G^-1(x) mod q
q = 2^ell
k = nell
```

It was compared against matched uniformly random functions on the same
`2^k`-state domain.

### 33.2.1 Experimental observation

For several complete finite functional graphs, the lattice map had
image-size evolution remarkably close to a random mapping.

At `k = 22`, the measured remaining image fractions were approximately:

```text
0.63255, 0.46897, 0.31252, 0.18946, 0.10690, ...
```

for `T = 1, 2, 4, 8, 16, ...`, compared with corresponding random-map
values:

```text
0.63205, 0.46845, 0.31202, 0.18904, 0.10671, ...
```

This is **experimentally supported**, not a theorem of
random-function equivalence.

### 33.2.2 Important qualification

The lattice maps are not actually random functions.

Their one-step image-size variance across matrices is substantially
larger than the variance of matched random functions, and exact algebraic
correlations remain.

The correct conclusion is:

> The candidate exhibits strong random-mapping-like behaviour in several
> global functional-graph statistics while retaining structured
> correlations.

Do not record this as “`F_A` is a random function.”

## 33.3 Exact pair-collision theorem

For distinct inputs `x != x'`:

```text
Pr_A[F_A(x) = F_A(x')] = q^-n = 2^-k
```

for uniformly random `A`.

Thus every distinct input pair has exactly the same collision probability
as a uniformly random function on a `2^k`-element domain.

This is **proven**.

It explains why the first-order collision/image statistics resemble
random mappings. It does not imply independence of all function values.

## 33.4 Algebraic correlation that survives

Despite the pair-collision result, the function retains exact
correlations.

Writing `b = G^-1(x)` and `c = G^-1(x')`, the least-significant output
bits satisfy a linear relation inherited from the binary input
representation.

In particular, for the corresponding binary output representation:

```text
F_A(b) mod 2 XOR F_A(c) mod 2
```

This was exhaustively verified in the small finite instance.

Therefore:

```text
pairwise collision-randomness != full random-function behaviour
```

This distinction must remain explicit in all future analysis.

## 33.5 Fixed-input preimage theorem

For a fixed input, let `K_b` be the number of other inputs that collide
with its output.

For fixed `ell >= 2`, as `n` grows with `k = nell`:

```text
K_b converges in distribution to Poisson(1)
```

The factorial-moment argument establishes this for every fixed moment
order.

This is **proven under the stated asymptotic model**.

Interpretation:

> For an independently fixed input, the number of alternate preimages
> behaves asymptotically like the corresponding quantity for a random
> function.

Again, this does not imply that the entire iterated function behaves as
a random mapping.

## 33.6 Adaptive first-iteration preimage result

The harder question is what happens when the input to the next inversion
step depends on `A`.

For:

```text
b1 = G^-1(F_A(b0))
```

an exact formula was derived for the expected number of alternate
preimages of `b1`, conditioned on `b0`.

Let:

- `h` be the Hamming weight of `b0`.
- `h0` be the number of 1-bits in the least-significant position of
  output coordinates.
- `N = 2^k`.

The reported formula is:

```text
1 - [2^-(h-h0) + indicator(h0=0) * 2^-h] / N
```

This was exhaustively verified in small complete finite instances with
zero mismatches.

This is **proven and experimentally verified** in the supplied report.

The full distribution of adaptive preimage counts at later iterations
remains unresolved.

## 33.7 Reversible-lift obstruction

The earlier partial-sum/carry representation gave an exact classical
redundant representation of the computation.

However, it cannot simply be used as an in-place fixed-width quantum
state transition.

If:

```text
x != x'
F_A(x) = F_A(x')
```

then a proposed transition:

```text
|Lambda(x)> -> |Lambda(F_A(x))>
```

would map two distinct basis states to the same basis state.

That is impossible for a unitary transformation.

Therefore:

```text
The canonical fixed-width in-place lift is NOT a valid reversible
quantum iteration.
```

This is **proven**.

The consequence is important:

> Any reversible implementation of repeated `F_A` must preserve enough
> history/garbage to maintain injectivity or use another reversible
> embedding.

This eliminates one major proposed route to a fixed-width cascade attack.

## 33.8 Quantum attack status after the latest work

The following have already been investigated and should not be restarted
without a new reason:

- Grover/amplitude amplification.
- Quantum walks.
- Meet-in-the-middle.
- Simple repeated-squaring/composition.
- Ordinary additive block tables.
- ANF/ROBDD compression.
- Linear reversible lifts.
- Nonlinear reversible lifts.
- Low-degree monomial feature lifts.
- Partial-sum lifts.
- Carry-state lifts.
- Ripple/carry cascade representations.
- Stationary fixed-port 2D cascade layouts.
- Direct application of published quantum cascade results to the
  arithmetic tile.

No demonstrated `o(T)`-depth endpoint algorithm has been found.

However, this is not a lower-bound proof.

# 34. Final Stretch — Remaining Quantum-Security Research

## 34.1 Step 1 — Freeze the quantum attacker model

Explicitly distinguish:

### 34.1.1 Model A — fixed-`A` preprocessing

The attacker knows `A` before seeing challenge `x` and may perform
polynomial-size preprocessing.

### 34.1.2 Model B — fresh challenge

`A` and `x` are fresh challenge data, so matrix-specific preprocessing
cannot be performed beforehand.

For each model, specify:

- Preprocessing time.
- Preprocessing memory/advice.
- Online circuit size.
- Online quantum depth.
- Ancilla count.
- Classical/quantum parallelism.
- Allowed success probability.

This must be frozen before claiming that a shortcut is absent.

## 34.2 Step 2 — Construct the complete history-preserving reversible computation

Construct the exact reversible oracle for `F_A^T(x)` while preserving
enough information to make every transformation unitary.

The target oracle is:

```text
O_(F_A^T): |x>|z> -> |x>|z XOR F_A^T(x)>
```

The construction must explicitly account for:

- All intermediate states.
- Partial sums.
- Carry bits.
- Temporary registers.
- Copying/fan-out.
- Uncomputation.
- Routing.
- Garbage/history preservation.

Do not use the previously rejected in-place fixed-width lift.

## 34.3 Step 3 — Attack the complete history circuit

Determine whether the complete computation can be reorganized into a
circuit with:

```text
D_online(T) = o(T)
```

while maintaining polynomial total resources.

Investigate:

- Fixed-dimensional cascade embeddings.
- Higher-dimensional predecessor structures.
- Reversible pebbling.
- Block composition.
- Quantum preprocessing.
- Reusable intermediate transformations.
- Any other polynomial-resource fast-forwarding mechanism.

A successful construction is an actual quantum attack.

Failure to find one is only evidence, not a proof.

## 34.4 Step 4 — Complete the mathematical security assessment

Resolve:

- Exact asymptotic parameter scaling.
- Classical preprocessing attacks.
- Quantum preprocessing attacks.
- Time-space tradeoffs.
- Multi-instance attacks.
- Adaptive attacks.
- The effect of the map's algebraic correlations.
- Security of the exact-binary encoding.
- Exclusion of degenerate parameter choices such as `ell = 1`.

The functional-graph and preimage results are supporting structural
evidence, not themselves a sequentiality theorem.

## 34.5 Step 5 — Complete the actual TLP/protocol security analysis

After the underlying iteration survives the attack audit, verify the
actual cryptographic construction:

- TLP/SRE definition.
- Endpoint verification.
- Hidden future puzzles.
- Serial composition.
- Cross-stage preprocessing.
- Parameter generation.
- Shared-matrix/security assumptions.
- AEAD composition.
- Implementation correctness.
- Side-channel considerations.

The final protocol claim must be tied to explicit assumptions rather than
to “no attack was found.”

## 34.6 What counts as research completion?

The five steps can establish a strong research conclusion, but the
wording must be precise.

### 34.6.1 If all five succeed

We can reasonably conclude:

```text
No known classical or quantum polynomial-resource shortcut was found.
```

and, if the assumptions and reductions are sufficient:

```text
The construction has a defensible quantum-security claim.
```

### 34.6.2 What would not be enough

Simply completing all five experiments without a reduction or hardness
assumption would not mathematically prove quantum security.

The strongest honest outcomes are:

- **PROVEN:** formal theorem/reduction.
- **EXPERIMENTALLY SUPPORTED:** extensive reproducible attack/structural
  evidence.
- **ASSUMPTION-BASED:** security follows from an explicitly stated
  sequentiality/hardness assumption.
- **UNRESOLVED:** no known attack, but no theorem excludes one.

The goal of the final stretch is therefore not merely to “find no
attack.” It is to determine which of these four categories the
exact-binary iteration can legitimately occupy.

## 35. Frozen Quantum Attacker Model v1.0 + Complete History-Preserving Reversible Computation

### 35.1 Frozen quantum attacker model

The current mathematical candidate is

$$
F_A(x)=-A\,G^{-1}(x)\pmod q,
\qquad q=2^\ell,\quad k=n\ell,
$$

with

$$
x\in\mathbb Z_q^n,\qquad A\in\mathbb Z_q^{n\times k}.
$$

The attack target is endpoint computation only:

$$
y=F_A^T(x).
$$

The attacker does **not** need to recover the intermediate execution trace. This is deliberately the weaker endpoint-only security requirement.

Two attacker models are frozen.

#### Model A — fixed-A preprocessing

1. The attacker receives $A$ before the challenge input $x$.
2. Arbitrary classical and quantum preprocessing depending on $A$ is allowed.
3. The attacker may retain classical data and quantum advice/state.
4. After preprocessing, a fresh challenge $x$ is supplied.
5. The attacker must compute $F_A^T(x)$.
6. The same preprocessing may be reused across multiple challenge inputs for the same $A$.

Question:

$$
\text{Can matrix-dependent preprocessing substantially reduce the online sequential depth?}
$$

This is a stress-test model.

#### Model B — fresh-(A,x) challenge

This is the primary intended model.

1. The attacker knows the complete construction and public parameters.
2. Arbitrary preprocessing independent of the fresh challenge is allowed.
3. A fresh random pair $(A,x)$ is then supplied.
4. Computation depending on the actual $A$ or $x$ begins counting as online work.
5. The attacker must compute $F_A^T(x)$.
6. The matrix $A$ remains unchanged through all $T$ iterations.
7. Fresh matrices are intended for separate puzzles/instances and should not be reused across them.

Equivalent instance-carried formulation:

$$
g(A,x)=(A,F_A(x)),
$$

so that

$$
g^T(A,x)=(A,F_A^T(x)).
$$

Important distinction:

The mathematical endpoint game gives the attacker $(A,x)$ as challenge input. The eventual TLP/SRE wrapper may hide these values, but that hiding cannot itself be treated as proof that the endpoint assumption holds. The relationship between the endpoint game and the actual TLP must be proved separately.

### 35.2 Attacker capabilities

The attacker is assumed to be very strong.

Allowed:

- Full knowledge of the algorithm.
- Full knowledge of public parameters.
- Classical preprocessing.
- Quantum preprocessing.
- Quantum advice and stored quantum states.
- Entanglement.
- Arbitrary reversible quantum computation.
- Large classical/quantum parallelism subject to explicit resource accounting.
- Adaptive computation after receiving the challenge.
- Time-space trade-offs.
- Reuse of preprocessing where the attacker model permits it.
- Any known or future algorithmic technique consistent with the resource model.

The analysis must explicitly account for:

- Preprocessing time.
- Preprocessing memory.
- Quantum advice.
- Online circuit size.
- Online circuit depth.
- Ancilla qubits.
- Classical workspace.
- Parallelism.
- Success probability.

### 35.3 What counts as a quantum shortcut

Ordinary sequential evaluation has approximately

$$
D_{\mathrm{ordinary}}=T D_F
$$

depth, where $D_F$ is the depth of one reversible evaluation of $F_A$.

The central attack target is an algorithm with polynomial total resources and meaningful/non-negligible success probability whose online sequential depth satisfies

$$
D_{\mathrm{online}}(T)=o(T)
$$

in the number of iterations.

The analysis must distinguish:

1. Faster evaluation of one $F_A$ iteration.
2. Genuine reduction in the number of sequential dependencies across the $T$ iterations.

Only the second is a fast-forwarding attack against the sequentiality assumption.

Guessing attacks must also be considered. If the endpoint distribution becomes sufficiently concentrated that an attacker can guess the answer with non-negligible probability, that is a genuine weakness.

---

## 35.4 Complete history-preserving reversible computation of $F_A^T$

A fixed-width reversible map

$$
|x\rangle\mapsto|F_A(x)\rangle
$$

cannot in general be used because $F_A$ may be non-injective.

Therefore a valid quantum implementation must preserve the input and/or sufficient history.

The target endpoint oracle is

$$
O_{F_A^T}:
|x\rangle|z\rangle
\longrightarrow
|x\rangle|z\oplus F_A^T(x)\rangle.
$$

### 35.4.1 One iteration

Let

$$
b=G^{-1}(x)\in\{0,1\}^k.
$$

For output coordinate $r$,

$$
F_A(x)_r
=
\sum_{j=0}^{k-1}c_{rj}b_j\pmod q,
\qquad
c_{rj}=-A_{rj}\pmod q.
$$

A reversible computation can construct the terms

$$
W_{rj}=b_jc_{rj}
$$

in $nk$ $\ell$-bit work registers, followed by balanced modular-addition trees.

There are

$$
nk\ell=k^2
$$

term-work bits.

A reversible modular addition can be represented as

$$
\operatorname{ADD}(a,b):
(a,b)\mapsto(a,a+b\bmod q),
$$

with inverse subtraction.

After the balanced addition tree, one root register per output coordinate contains

$$
F_A(x).
$$

The arithmetic workspace can then be uncomputed.

### 35.4.2 Clean one-step oracle

The resulting clean reversible oracle has the form

$$
U_{F_A}:
|x\rangle|z\rangle|0^w\rangle
\longrightarrow
|x\rangle|z\oplus F_A(x)\rangle|0^w\rangle.
$$

Conceptually,

$$
U_{F_A}
=
E_A^\dagger\,
\operatorname{CNOT}_{\mathrm{output}}\,
E_A,
$$

where $E_A$ computes the arithmetic workspace and the output is copied into $z$ before the workspace is uncomputed.

This is valid even when $F_A$ is non-injective because $x$ is preserved.

---

## 35.5 Complete T-iteration history construction

Allocate state registers

$$
X_0,X_1,\ldots,X_T
$$

with each $X_i$ containing $k$ bits.

Initially,

$$
X_0=x,\qquad X_1=\cdots=X_T=0.
$$

Compute sequentially:

$$
U_{F_A}(X_0,X_1),
$$

$$
U_{F_A}(X_1,X_2),
$$

and so on until

$$
U_{F_A}(X_{T-1},X_T).
$$

The registers then contain

$$
X_i=F_A^i(x),
$$

so in particular

$$
X_T=F_A^T(x).
$$

Copy the endpoint into the external output register:

$$
Z\leftarrow Z\oplus X_T.
$$

Then uncompute the history by applying the same reversible iteration oracles in reverse order.

The final transformation is

$$
\boxed{
|x\rangle|z\rangle|0^{Tk+w}\rangle
\longrightarrow
|x\rangle|z\oplus F_A^T(x)\rangle|0^{Tk+w}\rangle
}
$$

and therefore gives a valid clean reversible implementation of the complete endpoint function.

This construction also works on arbitrary quantum superpositions.

---

## 35.6 Resource accounting

Let a reversible modular adder use

- $S_{\rm add}(\ell)$ gates,
- $D_{\rm add}(\ell)$ depth,
- $a_{\rm add}(\ell)$ temporary qubits.

For one arithmetic computation:

- Term registers: $k^2$ bits.
- Number of modular additions: $n(k-1)$.
- Balanced tree depth: $O(\log k)$.

A generic one-iteration depth estimate is therefore

$$
O\!\left(\log k\,(1+D_{\rm add}(\ell))\right).
$$

With a conventional ripple-carry implementation,

$$
D_{\rm total}=O(T\ell\log k).
$$

With the previously investigated faster carry-cascade implementation, the candidate estimate is

$$
D_{\rm total}=O(T\log k\log\ell),
$$

subject to exact gate-level applicability verification.

The history construction requires

$$
O(Tk)
$$

bits for the $T$ state registers plus the arithmetic workspace, giving peak workspace approximately

$$
\boxed{Q_{\rm total}=O(Tk+k^2)}
$$

when the matrix is treated as an input/read-only object.

The matrix itself contains

$$
k^2
$$

bits and must be counted in the eventual protocol/resource analysis.

---

## 35.7 What has been established

### PROVEN

1. $F_A$ can be computed reversibly while preserving its input.
2. A complete $T$-iteration endpoint oracle can be constructed while preserving sufficient history.
3. The history can be uncomputed after copying the final endpoint.
4. The resulting clean oracle implements

   $$
   |x\rangle|z\rangle
   \mapsto
   |x\rangle|z\oplus F_A^T(x)\rangle.
   $$

5. The explicit construction has depth linear in $T$.

### NOT PROVEN

The following do **not** follow from the construction:

$$
\boxed{
\text{Every possible quantum circuit for }F_A^T
\text{ requires }\Omega(T)\text{ depth.}
}
$$

In particular, we have **not** proved that:

- Quantum preprocessing cannot compress the computation.
- Another representation cannot compute $F_A^T(x)$ in $o(T)$ depth.
- A sublinear-depth quantum algorithm cannot exist.
- The exact-binary candidate is quantum-secure.

The linear-depth result applies only to the explicit history-preserving circuit we constructed.

---

## 35.8 Important correction to the fresh-A attacker model

For Model B, the attacker must be allowed to inspect the actual sampled matrix $A$ after receiving the challenge and construct an $A$-dependent computation.

We must not artificially forbid this.

Correct rule:

- **Model A:** matrix-dependent preprocessing occurs before $x$ is supplied.
- **Model B:** $A$ and $x$ arrive together; all computation dependent on the actual $A$ or $x$ counts as online work.
- The attacker may exploit the actual values of $A$.
- The algorithm must remain uniform; we do not restrict the attacker to a preselected circuit independent of $A$.

This prevents accidentally weakening the adversary.

---

## 35.9 Immediate next research task

The complete reversible construction is now frozen as the baseline implementation.

The next task is a **dependency-graph / cascade audit of the complete $T$-iteration computation**.

The central structure is

$$
X_0
\rightarrow
F_A
\rightarrow
X_1
\rightarrow
F_A
\rightarrow
X_2
\rightarrow\cdots\rightarrow
X_T.
$$

We must determine whether this block cascade can be reorganized using polynomial resources through:

1. Quantum cascade/preprocessing techniques.
2. Reversible pebbling and history compression.
3. Block composition.
4. Alternative representations of $F_A^T$.
5. Higher-dimensional predecessor/cascade structures.
6. Quantum preprocessing specific to fixed $A$.
7. Any other method yielding

$$
D_{\mathrm{online}}(T)=o(T).
$$

Previously investigated isolated arithmetic attacks should **not** be repeated unless the complete dependency graph reveals a new applicability route.

### Current central unresolved question

$$
\boxed{
\text{Can the complete history-preserving computation of }F_A^T(x)
\text{ be parallelized with polynomial resources to }o(T)\text{ depth?}
}
$$

Current status:

$$
\boxed{\text{UNRESOLVED}}
$$

No successful sublinear-depth quantum attack has been demonstrated so far, but no matching lower bound has been proved.

## 36. Quantum Fast-Forwarding / Composition-Growth Audit

This section records the work completed after the construction of the attacker model and the complete history-preserving reversible circuit.

### 36.1 Cascade-parallelization audit

Known quantum cascade-parallelization results were compared against the complete T-iteration structure:

```text
X_0 -> F_A -> X_1 -> F_A -> ... -> X_T
```

The published cascade results do **not** directly apply to our dense k-bit-to-k-bit iteration block.

In particular:

- The 2025 cascade result for general controlled-unitary cascades does not produce an o(T) bound for our setting.
- The 2026 result achieving logarithmic-depth behavior applies to a much more restricted multicontrolled-single-qubit cascade structure.
- Our `F_A` iteration is a dense arithmetic transformation whose output bits depend on many input bits through modular arithmetic.

Therefore: **known quantum cascade-parallelization results do not currently provide an o(T) attack.**

Status: **REJECTED as a direct attack / no applicability established.**

This does not prove that no other circuit representation of `F_A^T` can be parallelized.

---

### 36.2 Quantum Dynamic Programming audit

Quantum Dynamic Programming (QDP) techniques were checked as a possible way to bypass the iteration chain.

The required QDP structure involves state-dependent recursion operators and additional spectral/convergence conditions. Our construction uses the same fixed classical map `F_A` at every iteration, with the difficulty arising from the sequential dependence:

```text
x -> F_A(x) -> F_A^2(x) -> ...
```

The required QDP structure has not been identified for `F_A`.

Therefore: **no direct QDP fast-forwarding route has been identified.**

Status: **REJECTED as a direct attack.**

---

### 36.3 Generic iterated-function composition

Generic quantum composition results do not automatically yield sublinear-depth evaluation of `F_A^T`.

Known composition algorithms can have complexity that grows with the composition depth and do not provide a polynomial-resource o(T) method for this specific family.

Therefore no generic quantum composition theorem currently gives the desired fast-forwarding attack.

Status: **NO ATTACK FOUND.**

---

### 36.4 Repeated-squaring closure test

A major remaining possibility was:

```text
F_A^(2^i) = F_(A_i)
```

or some equivalent compact closure under composition.

This was tested explicitly.

For the small case:

```text
n = 1
ell = 2
```

one example gives:

```text
F_A = [0, 3, 3, 2]
F_A^2 = [0, 2, 2, 3]
```

Every function in the original `F_B` family satisfies the corresponding binary-representation relation:

```text
f(3) = f(1) + f(2) mod 4
```

but:

```text
F_A^2(3) = 3
F_A^2(1) + F_A^2(2) = 2 + 2 = 0 mod 4
```

Therefore `F_A^2 != F_B` for every `B` in this instance.

Exhaustive closure testing for `n=1, ell=4` gave:

```text
1902 / 65536 ~= 2.90%
```

of sampled/original-family maps whose square remained representable by another member of the same `F_B` family.

Thus the simple repeated-squaring strategy:

```text
F_A -> F_A^2 -> F_A^4 -> ...
```

does not remain inside the original compact matrix family.

Status: **REJECTED for the simple family-closure strategy.**

Important limitation: this does **not** rule out a different compact representation of `F_A^(2^i)` outside the original `F_B` family.

---

### 36.5 Algebraic-composition growth

Exact small-instance composition was examined at the Boolean level through Algebraic Normal Form (ANF).

For representative k=8 instances (`n=2, ell=4`), the observed average ANF structure became much denser with repeated composition.

Representative trend:

| Iteration | Mean ANF monomial density | Mean degree |
|---|---:|---:|
| T=1 | ~0.115 | ~2.96 |
| T=2 | ~0.384 | ~6.42 |
| T=4 | ~0.463 | ~7.38 |

For `n=2, ell=3`, a similar trend was observed:

```text
T=1: 0.128
T=2: 0.331
T=4: 0.445
```

Thus repeated composition rapidly destroys the low-degree/simple Boolean structure visible in a single iteration.

This is evidence that compact ANF-like representation is not obviously preserved under iteration.

However, **dense ANF does not constitute a circuit lower bound.** A dense ANF may still admit a different compact or structured circuit representation.

Status: **EXPERIMENTALLY SUPPORTED structural complexity growth.**

---

### 36.6 Generic functional-graph fast-forwarding

Any finite function `f: [N] -> [N]` can be fast-forwarded using sufficiently large preprocessing/storage by representing its functional graph and using pointer-jumping or table-based methods.

For our domain:

```text
N = 2^k
```

Therefore a generic unrestricted fast-forwarding strategy requires approximately `2^k` scale preprocessing/storage in the natural representation.

This is exponential in the security parameter and therefore outside the intended polynomial-resource attacker model.

This establishes an important boundary:

```text
Exponential preprocessing => generic fast-forwarding is possible
```

but it does **not** establish:

```text
Polynomial preprocessing => fast-forwarding is impossible
```

The latter remains one of the core open questions.

Status: **PROVEN generic upper-bound observation; not a security proof.**

---

### 36.7 Hidden-conjugacy / easy-map audit

Another possible fast-forwarding mechanism is that a complicated-looking function may be conjugate to a very simple map, for example `z -> z+1`, making large iterates easy to compute.

The current `F_A` family does not exhibit the obvious structural characteristics of those simple permutation/conjugacy constructions:

- `F_A` is generally non-injective.
- Its functional graphs experimentally resemble random mappings in several global statistics.
- Repeated composition quickly leaves the original `F_A` family.
- No explicit conjugating map to a simple closed-form dynamical system has been identified.

Therefore no simple conjugacy-based fast-forwarding route is currently known.

Status: **NO APPLICABLE ROUTE FOUND.**

This is not a proof that no hidden conjugacy exists.

---

## 36.8 Current fast-forwarding status

The following major representation-level routes have now been investigated:

- Grover
- Quantum walks
- MITM
- Repeated squaring in original `F_A` family
- Cascade parallelization
- Quantum Dynamic Programming
- Generic composition
- ANF / low-degree structure
- Fixed-width reversible embedding
- Partial-sum / carry representations
- Simple conjugacy to an easy map

No demonstrated polynomial-resource o(T) quantum endpoint algorithm has been found.

However, this remains **UNRESOLVED** because absence of a known attack is not an Omega(T) lower bound.

---

## 36.9 The current main unresolved attack

The next major unresolved case is **fixed-A quantum preprocessing**.

The attacker receives `A` well before receiving `x`, and may perform arbitrary polynomial-time classical/quantum preprocessing depending on `A`.

The central question is:

```text
How much of the F_A functional graph/dynamics can a polynomial-resource
quantum attacker precompute?
```

and, more importantly:

```text
Can that preprocessing reduce the online depth of computing F_A^T(x)
below o(T)?
```

The attacker is allowed to exploit the actual value of `A`, retain classical/quantum advice, and use time-space trade-offs.

The generic full-graph solution is exponential in `k`, so the relevant question is specifically whether a **polynomial-resource** compressed representation or preprocessing method exists.

### Current status

- No known polynomial-resource fixed-A fast-forwarding attack.
- No proof that such an attack is impossible.

---

## 36.10 Immediate next research task

The next research phase should focus on:

### Fixed-A quantum preprocessing and time-space trade-offs

Investigate whether an attacker can:

1. Precompute compressed representations of the functional graph of `F_A`.
2. Precompute selected powers `F_A^(2^i)` without exponential storage.
3. Build quantum advice states useful for repeated endpoint evaluation.
4. Use meet-in-the-middle structures with polynomial memory.
5. Precompute local/block transformations that compose across iterations.
6. Exploit graph structure, collisions, cycles, or basins of attraction.
7. Obtain sublinear online depth while keeping total preprocessing and storage polynomial.

The target attack remains:

```text
D_online(T) = o(T)
```

with polynomial total resources and non-negligible success probability.

Until this audit is completed:

**Exact-binary sequentiality remains an open research question.**

## 31. Directional Rank of the Mod-4 Preimage MQ System and Coding-Theory Connection

The full derivation, code, CSVs, and experimental methodology are in `step4_mod4_directional_rank_research_2026-12-25.md`.

### 31.1 Setting

For a fixed matrix

$$
A=A_0+2A_1\pmod4,
\qquad A_0,A_1\in\mathbb F_2^{n\times k},
$$

preimage search first solves

$$
A_0b=y_0\pmod2.
$$

When A0 has full row rank and k=2n, choose a public particular solution b0 and a basis V for ker(A0). Every mod-2 candidate is

$$
b=b_0+Vz\pmod2,
\qquad z\in\mathbb F_2^n.
$$

The remaining mod-4 constraints become a planted system of n quadratic Boolean equations:

$$
f_1(z)=\cdots=f_n(z)=0.
$$

### 31.2 Basis-invariant directional rank

Let Pi be the alternating polar matrix of the quadratic part of equation fi. For nonzero v in F2^n, define

$$
r(v)=\operatorname{rank}_{\mathbb F_2}
\begin{bmatrix}
P_1v&P_2v&\cdots&P_nv
\end{bmatrix}.
$$

This rank is invariant under invertible changes of equation basis.

If r(v)=r, an equation-basis change makes n-r independent combinations invariant under translation z -> z+v. Only r combinations retain a nonzero directional polar derivative.

### 31.3 Exact identity with a matroid cut

The quadratic structure satisfies

$$
P_c=V^T\operatorname{Diag}(A_0^Tc)V
$$

for equation combination c.

Put

$$
s=Vv\in\ker A_0,
\qquad S=\operatorname{supp}(s).
$$

The image of the map c -> P_c v is exactly

$$
\operatorname{col}(A_{0,S})
\cap
\operatorname{col}(A_{0,\bar S})
$$
$$

Therefore:

$$
\boxed{
r(v)=
\operatorname{rank}(A_{0,S})
+
\operatorname{rank}(A_{0,\bar S})-n.
}
$$

Since A0s=0, the columns in A0,S sum to zero. Thus

$$
r(v)\leq
\min(\operatorname{wt}(s)-1,\ k-\operatorname{wt}(s)).
$$

Define

$$
d_0=\min_{0\ne s\in\ker A_0}\operatorname{wt}(s),
$$

$$
d_1=\min_{s\in\ker A_0}
\operatorname{wt}(\mathbf1+s).
$$

Then

$$
\boxed{
\min_{v\ne0}r(v)\leq\min(d_0-1,d_1).
}
$$

**Do not promote this upper bound to equality.** Equality held in all sampled finite matrices, but it is not proved for arbitrary full-rank A0. The exact theorem is the matroid-cut rank identity.

### 31.4 Finite exhaustive results

All nonzero directions were enumerated for each sampled matrix.

| n | k=2n | Matrices | Mean minimum directional rank |
|---:|---:|---:|---:|
| 8 | 16 | 30 | 1.57 |
| 10 | 20 | 20 | 1.90 |
| 12 | 24 | 12 | 2.42 |
| 14 | 28 | 8 | 3.13 |
| 16 | 32 | 8 | 3.13 |
| 18 | 36 | 8 | 4.13 |
| 20 | 40 | 4 | 4.00 |

The direct directional rank agreed with the matroid-cut formula with zero mismatches.

The sampled minimum directional rank also equalled min(d0-1,d1) in all 90 cases. This remains experimental, not a general theorem.

### 31.5 Candidate versus generic random quadratic controls

Mean minimum directional rank:

| n | Candidate | Random MQ control |
|---:|---:|---:|
| 8 | 1.43 | 4.83 |
| 10 | 1.95 | 6.50 |
| 12 | 2.33 | 8.00 |
| 14 | 3.00 | 10.00 |
| 16 | 3.50 | 11.75 |
| 18 | 4.00 | 14.00 |
| 20 | 5.00 | 15.00 |

The candidate's MQ quadratic forms have unusually low-directional-rank directions compared with generic random alternating-form controls.

This is an experimentally supported algebraic structure, not evidence of a forward fast-forwarding algorithm.

### 31.6 Elimination check and limitation

For 45 small public-target MQ instances with n=5 through 10:

- The derivative map had exactly 2^r(v) branches.
- Derivative fibres had the predicted equal sizes.
- The one-coordinate elimination procedure recovered exactly the original root set.
- There were no roots in the zero-derivative branch in these planted test instances.

This was a correctness check, not a faster solver. The validator still enumerated all 2^(n-1) lines.

Eliminating one coordinate leaves a quadratic system in n-1 variables. No asymptotic solving improvement has been demonstrated.

Low-weight equation bases also had common radicals that shrank to zero after enough independent equations.

### 31.7 Status

- **PROVEN:** Basis-invariant directional-rank definition and exact matroid-cut formula.
- **PROVEN:** Codeword-weight upper bound.
- **EXPERIMENTALLY VERIFIED:** Zero identity mismatches in the exhaustive finite datasets.
- **EXPERIMENTALLY VERIFIED:** Sampled equality with min(d0-1,d1) in all 90 matrices.
- **EXPERIMENTALLY SUPPORTED:** Candidate MQ forms have lower directional ranks than generic random alternating-form controls in the tested dimensions.
- **NOT PROVEN:** General equality with code distances.
- **NOT PROVEN:** An efficient method to find and use these directions at cryptographic dimensions.
- **NOT PROVEN:** Any asymptotic inversion improvement.
- **NOT FOUND:** Any o(T) forward endpoint algorithm for F_A^T(x).

This is an inversion/preimage result, not a forward fast-forwarding result.

### 31.8 Next Step 4 task

Investigate:

1. Asymptotic minimum distances of ker(A0) and 1+ker(A0) for k=2n.
2. Classical and quantum decoding costs to find low-rank directions.
3. Whether multiple directions can eliminate a growing-dimensional subspace.
4. The resulting solver cost for the public-target mod-4 MQ system, including direction-finding cost.
5. Whether any inversion improvement can help reverse-graph preprocessing.

**Step 4 — DONE — substantially exhausted.**

## 33. Fixed-A Compressed Reverse-Graph / Time-Memory Preprocessing Exhaustiveness

Step 4 investigated whether a fixed public matrix `A` allows a quantum/classical preprocessing strategy that turns the endpoint problem

```text
x -> F_A^T(x)
```

into an o(T)-depth online computation for fresh challenges.

The final planned attack family was **compressed reverse-graph / time-memory preprocessing**, including checkpoint tables, Hellman/rainbow-style compression, trajectory storage, and related coverage tradeoffs.

### Objective

Determine whether polynomial preprocessing memory can cover enough of the functional graph that a fresh challenge can reach the endpoint using substantially fewer than `T` online iterations.

### Main finding

No useful polynomial-resource shortcut was found.

For a random-map-like trajectory space of size

```text
N = 2^k
```

storing `M` checkpoint states over trajectories of length `T` gives approximate hit probability

```text
P[hit] ~= 1 - e^(-MT/N)
```

Therefore constant fresh-challenge coverage requires approximately

```text
Omega(2^k / poly(k))
```

when `T = poly(k)`.

Thus polynomial preprocessing cannot cover a non-negligible fraction of the `2^k`-state graph.

### Actual `F_A` experiments

Matched experiments comparing `F_A` against random functional-graph controls found no systematic reverse-graph coverage advantage sufficient to change this conclusion.

Previously observed cache coverage also decayed rapidly with increasing `k`. The earlier full-path cache attack therefore remains an exact algorithm with useful coverage only at small parameter sizes, not a scalable polynomial-resource attack.

### Important conceptual limitation

Hellman/rainbow-style preprocessing is primarily an **inverse-query accelerator**.

Our security target is a **forward endpoint**

```text
F_A^T(x)
```

so a reverse table helps only when it provides a shortcut that effectively jumps forward along many iterations.

No such generic jump mechanism was found.

### Combined Step 4 conclusion

Across the investigated fixed-A preprocessing attack families, no concrete polynomial-resource o(T) endpoint algorithm was found.

Investigated families include:

- full trajectory caching
- checkpoint/time-memory tradeoffs
- compressed reverse graphs
- Hellman/rainbow-style coverage
- reverse-preimage solving
- subset-sum formulations
- mod-4 MQ inversion
- directional-rank elimination
- kernel low-weight directions
- multiple-direction elimination
- quantum/amplitude-amplification approaches
- quantum walks / MITM
- algebraic and structural representations
- ANF / ROBDD / Walsh / MPO / low-rank approaches
- generic function-composition / fast-forwarding attempts
- reversible pebbling and history-space tradeoffs

### Status

**STEP 4 — SUBSTANTIALLY EXHAUSTED**

Evidence level:

**EXPERIMENTALLY SUPPORTED / ATTACK-SEARCH RESULT**

This is **not a proof of sequentiality**.

It establishes only that the investigated preprocessing and structural attack routes did not produce a concrete polynomial-resource o(T) endpoint shortcut.

### Remaining caveat

A previously unknown algebraic, quantum, or structural attack could still exist.

Therefore Step 4 does **not** justify the claim:

> "`F_A` is proven sequential."

Instead it justifies moving to Step 5: formulating the strongest defensible **endpoint-sequentiality assumption or reduction target**, explicitly incorporating all Step 4 evidence and limitations.

## 37. Step 6 — Initial Parameter-Selection Screen (2026-12-25)

Step 6 is **IN PROGRESS**. No final parameter set is justified yet.

Frozen L1 candidate:

```text
F_A(x) = -A G^-1(x) mod q
q = 2^ell
k = n*ell
A in Z_q^(n x k)
ell >= 2
```

### Exact cost accounting

- `A` has `n*k` coefficients of `ell` bits each, hence exactly `n*k*ell = k^2` raw bits, or `k^2/8` bytes.
- The state has `k` input bits and `k` output bits.
- One iteration computes `n*k` selected coefficient additions modulo `q`; a bit-operation proxy is `Theta(n*k*ell)=Theta(k^2)`.
- Total straightforward work is `Theta(T*k^2)`. This is a scaling estimate, not a wall-clock benchmark.

### Generic width yardstick

For generic quantum preimage search, the Grover yardstick is `2^(k/2)`. Thus k=256,384,512 correspond to about 128,192,256 bits respectively. This does not establish one-wayness or endpoint sequentiality. Generic collision search has a different yardstick (roughly `2^(k/3)` in the black-box model), so collision-sensitive applications may need wider outputs.

### Binary kernel code scaling

For `A0=A mod 2`, assuming full row rank, `ker(A0)` is a binary `[k,k-n]` code with rate `1-1/ell`. Its GV relative distance estimate solves `H2(delta)=1/ell`.

| ell | q | kernel rate | GV delta | estimated weight/n |
|---:|---:|---:|---:|---:|
| 2 | 4 | 0.500 | 0.11003 | 0.22006 |
| 3 | 8 | 0.667 | 0.06149 | 0.18447 |
| 4 | 16 | 0.750 | 0.04169 | 0.16677 |
| 6 | 64 | 0.833 | 0.02462 | 0.14774 |
| 8 | 256 | 0.875 | 0.01713 | 0.13703 |
| 16 | 65536 | 0.938 | 0.00733 | 0.11723 |
| 32 | 4294967296 | 0.969 | 0.00321 | 0.10286 |

The directional-rank identities and mod-4 MQ experiments from Step 4 were specific to ell=2; do not extrapolate their exact finite-instance results to larger ell.

### Low-weight direction search screen

For ell=2, the kernel code has length `N=k` and rate 1/2. A 2025 quantum full-distance ISD paper gives an asymptotic exponent estimate of `2^(0.058326*N)` for that codeword-search family. If used only as a rough screening estimate for low-weight kernel-vector discovery, a 128-bit exponent requires approximately:

```text
ell=2, q=4, n=1098, k=2196
explicit A storage = 602,802 bytes (~0.575 MiB)
per-round selected coefficient additions = 1,205,208
per-round bit-operation proxy = k^2 = 4,822,416
```

This is **not** an endpoint break, a lower bound, or a final security requirement. It only screens the cost of finding low-weight code directions. The exponent is asymptotic and the exact `d0` / `d1` problems, finite sizes, and applicability must be checked. 2026 progressive sieving-ISD results may change concrete codeword-search estimates and need a dedicated audit.

### Initial parameter families

- Baseline width family: `k=256` with `(n,ell,q)=(128,2,4),(64,4,16),(32,8,256)`. Raw `A` is 8 KiB. This is only a baseline; for ell=2 the low-weight ISD screen is about 14.93 exponent bits.
- Conservative direction-finding screen: `(n,ell,q,k)=(1098,2,4,2196)`. Use as a benchmark point, not as a secure deployment choice.
- Higher target screens: see `step6_directional_ISD_screen.csv` for rough 192/256-bit exponent dimensions.

### Matrix distribution and preprocessing

Uniform explicit `A` matches the random-matrix game but costs `k^2/8` bytes. Seed-expanding `A` with a PQ-secure XOF saves representation size but changes uniformity to computational pseudorandomness and requires a quantum PRG/XOF hybrid. A public seed still reveals a fixed `A`; if released before fresh `x`, Model A preprocessing applies. Releasing a fresh independent seed with the challenge may support Model B, subject to the complete TLP/SRE transcript and multi-instance proof.

### T selection

T is a deployment-delay knob, not a substitute for choosing n/ell. Earlier `T=k^2` is a research scaling point only. Benchmark at several T values and choose the deployment T only after measuring the full implementation. Work scales as `Theta(T*k^2)` under the straightforward implementation.

### Ed25519 target

The aspirational 32-byte seed / 32-byte public key / 64-byte signature remains frozen. These sizes do not follow from parameter selection. A 32-byte seed can encode a pseudorandom matrix description, but the signature, proof, nonce, global parameters and metadata must all be counted. RFC 8032 specifies Ed25519 sizes; ML-DSA-44 uses 1,312-byte public keys and 2,420-byte signatures, while SLH-DSA-SHA2-128s uses a 32-byte public key but a 7,856-byte signature.

### Status and next actions

**Completed:** storage/work formulas, generic quantum width yardstick, GV kernel-code scaling, ell=2 low-weight ISD screening, initial candidate families, fixed-A vs fresh-A distribution analysis.

**Open:** concrete finite-size decoding estimates for d0/d1; 2026 progressive-sieving applicability; ell>2 low-bit projection attacks; complete MQ inversion cost; multi-instance quantum effects; finite-gate estimates; T latency; PRG hybrid; complete TLP/signature sizes and benchmarks.

**Recommendation:** retain ell=2 as the primary experimentally grounded branch; keep k=256 as a small baseline and k≈2196 as a conservative low-weight-direction benchmark. Neither is presently a "secure parameter set."

### Papercraft comparison (new parameter constraint)

Papercraft (2025) is a useful implemented exact-binariness lattice-VDF benchmark, not a direct parameter source for our scalar map. It reports >6 minutes evaluation, ~7 seconds verification, ~4 hours proving and 15.38 MB communication for one configuration. It uses a cyclotomic-ring construction and a prime modulus around 2^62 selected for ring-switching/challenge-set requirements. Our current map uses integer `q=2^ell`; these are not interchangeable without a proof. Step 7 must check compiler compatibility before Step 6 can be finalized.

### Seed lengths

For a generic quantum brute-force seed-search target of lambda bits, a simple seed-length yardstick is `2*lambda` bits (32/48/64 bytes for 128/192/256). This is only the compact matrix description; the complete public key, proof and signature sizes still need accounting. A shared global seed means shared fixed A and matrix-specific preprocessing; per-user seed still gives Model A; a fresh seed released with x is the candidate Model B timing rule.

## 39. Advanced ISD Literature and Rate-Specific Security Audit (Step 6)

This update records only the advanced-ISD work completed in the December 25, 2026 batch. It supersedes any interpretation of the previous Step 6 Prange-only screen as a complete decoding-attack estimate.

### 39.1 Code mapping

Let `A0=A mod 2 in F2^(n x k)`, `C=ker A0`, and assume `A0` has full row rank. Then `C` is a binary `[k,k-n]` code with rate:

```text
R = 1 - 1/ell
```

The relevant distances are:

```text
d0 = min( wt(s): 0 != s in C )
d1 = min( wt(1+s): s in C )
```

The affine set `1+C` contains zero only in the exceptional case `1 in C`, whose probability for uniform full-row-rank A0 is `(2^(k-n)-1)/(2^k-1) ~= 2^-n`. The first-moment GV threshold for distance to a fixed nonzero target vector is `delta_GV=H2^-1(1/ell)`, but that does not make its decoding distribution identical to independent-syndrome SD.

### 39.2 Important decoding-distribution correction

- **d0:** minimum nonzero codeword search can be reduced by coordinate shortening to standard syndrome-decoding instances: fix the first nonzero coordinate to 1 and solve on the remaining columns. The fixed column is independent of the remaining random columns. A polynomial coordinate-choice overhead is sufficient.
- **d1:** the affine coset problem is `A0e=A0 1`. The syndrome is derived from the same public matrix; it is not literally an independently sampled random syndrome. A random-syndrome ISD exponent must not be applied without an explicit reduction or a solver analysis for this structured coset. Previous d1 ISD work factors are provisional analogies pending this proof.

### 39.3 Quantum ISD literature

- Kachigar-Tillich (2017) report a quantum MMT + Grover + quantum-walk GV exponent of 0.05869, but this is the **maximum over all rates**. Multiplying by k is only a coarse global envelope. It is not the rate-specific exponent and cannot certify security.
- Li-Wang-Pan (2026), Theorem 4, report `TQ=O(2^(0.057866*N))`, `MQ=O(2^(0.026094*N))` at `R=0.454`, `delta=0.125869`. Our candidate rates are 0.5, 2/3, 0.75, 5/6, and 7/8; this single point cannot be transplanted to them.
- The original Both-May 2018 full-distance exponent near 0.0885 is invalidated by a flaw in the analysis. Corrected BM18 full-distance exponent is around 0.0950-0.0951; BM17 is around 0.0953.
- 2026 progressive sieving-ISD reports concrete NIST-KEM improvements but leaves worst-case full-distance asymptotics open.
- Quantum code-sieving work reports that a natural quantum sieving-ISD construction does not beat the first quantum ISD algorithm.
- 2026 quantum circuit improvements lower the resource count of Grover-ISD elimination oracles, but do not give a rate-specific full-distance MMT/BJMM exponent for our candidates.

### 39.4 Coarse global envelope only

The prior candidates and the coarse `0.05869*k` products are:

| ell | q | n | k | R | GV delta | 0.05869k (bits) |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 4 | 1068 | 2136 | 0.5000 | 0.110028 | 125.36 |
| 3 | 8 | 826 | 2478 | 0.6667 | 0.061490 | 145.43 |
| 4 | 16 | 732 | 2928 | 0.7500 | 0.041693 | 171.84 |
| 6 | 64 | 647 | 3882 | 0.8333 | 0.024623 | 227.84 |
| 8 | 256 | 605 | 4840 | 0.8750 | 0.017129 | 284.06 |

These are not rate-specific work factors or lower bounds. The threshold `ceil(128/0.05869)=2181` (rounded to legal multiples of ell) is only an envelope bookkeeping point, **not a security recommendation**. A narrower consequence is that d0 can be shortened to standard SD, so for ell=2 this coarse Q-MMTQW envelope is only about 125.36 bits at full length k (and shortening cannot increase the length); ell=2 therefore misses a standalone 128-bit d0-discovery screen under this asymptotic algorithm estimate. That is not an endpoint break: the full directional-rank/MQ inversion step still has to be attacked. For ell>=3 the envelope is too loose to certify anything because the rate-specific attack exponent may be smaller.

### 39.5 Multi-target caveat

A 2026 multi-instance code-based analysis shows that multiple syndromes under one public key can enable DOOM speedups. This does not automatically break a single specified endpoint challenge. The protocol must specify whether one fixed A may be used for many challenges, whether many target syndromes are exposed, and whether the attacker may solve any one target or must solve a designated target.

### 39.6 Status / next actions

**Step 6 remains IN PROGRESS. No parameters are frozen.**

Next:

1. Numerically optimize Li-Wang-Pan's quantum BJMM/SS/NN formulas at each of our candidate rates.
2. Rate-match Kachigar-Tillich quantum MMTQW and time-space variants.
3. Finish a valid d0 finite-size ISD analysis and derive a direct algorithm/reduction for d1's structured coset.
4. Compare logical qubits, Toffoli count/depth, memory and time-space tradeoffs.
5. Reassess multi-target fixed-A exposure and then combine decoding with the full mod-4 MQ inversion cost.

Evidence labels:

- d0 shortening reduction **PROVEN** under the random full-row-rank model.
- d1 random-syndrome equivalence **UNRESOLVED**.
- Published exponents are attack-algorithm estimates, never lower bounds.
- No candidate has 128-bit endpoint or decoding security established.


---

# 40. Rate-Specific Quantum ISD Optimization and Exact d0/d1 Shortening Reduction

**Date:** 2026-12-25  
**Roadmap:** Step 6 — parameter selection, still **IN PROGRESS**.  
**Scope:** current rate-optimization batch only. No historical archives are included in its ZIP.

## 40.1 Exact reduction of both low-weight direction problems

Let $A_0=A\bmod2\in\mathbb F_2^{n\times k}$, $k>n$,
$$
C=\ker A_0,\qquad d_0=\min_{0\ne s\in C}\operatorname{wt}(s),
\qquad d_1=\min_{s\in C}\operatorname{wt}(\mathbf1+s).
$$
For each coordinate $j$, let $a_j$ be column $j$ of $A_0$, and let $H_j$ be $A_0$ with column $j$ deleted. Define
$$
\mu(H,t)=\min\{\operatorname{wt}(z):Hz=t\},
$$
with $+\infty$ if unsolvable. Then the exact identities are
$$
\boxed{d_0=1+\min_j\mu(H_j,a_j)},\qquad
\boxed{d_1=\min_j\mu(H_j,A_0\mathbf1)}.
$$
The proofs are algebraic and included in `proof_d0_d1_shortening.md`.

For iid-uniform $A_0$, each fixed $H_j$ is independent of its deleted column $a_j$. Thus $(H_j,a_j)$ is exactly a random parity-check matrix and independent uniform syndrome. Since
$$
A_0\mathbf1=H_j\mathbf1+a_j,
$$
conditioned on $H_j$, the $d_1$ syndrome is also uniform and independent. This resolves the earlier concern that the $d_1$ target might be structurally unsuitable for a random-syndrome-decoding estimate.

**Important:** the $k$ punctured instances are correlated with one another. The exact result concerns each fixed-coordinate marginal distribution. It does not rule out a joint algorithm exploiting all puncturings at once. Conditioning the original ensemble on full row rank changes the iid distribution by at most the negligible rank-failure probability $<2^{n-k}$; the corresponding punctured-matrix rank-failure probability is $<2^{n-k+1}$.

## 40.2 Exhaustive validation

The implementation enumerates every full-row-rank binary matrix for:
- $n=1,k=3$: 7 matrices;
- $n=2,k=4$: 210 matrices.

Both shortening identities pass all 217 checks with zero mismatches. The algebraic proof is the basis of the theorem; the exhaustive test checks the implementation.

## 40.3 Quantum ISD algorithms optimized at the actual code rates

For $k=n\ell$, the shortened syndrome-decoding instance has length $N=k-1$, redundancy $n$, and asymptotic rate
$$
R=1-\frac1\ell.
$$
The optimizer compares:
1. Grover–Prange;
2. Kachigar–Tillich quantum MMTQW, using their rate-specific constrained expression (not the global worst-rate exponent as if it applied to every rate);
3. Li–Wang–Pan quantum subset-sum plus quantum nearest-neighbor formulas.

The Li–Wang–Pan values at $R\in\{0.5,2/3,3/4,5/6,7/8\}$ are formula-driven optimizations performed in this project. Their paper gives a numerical example at $R=0.454$; our implementation reproduces its published time and memory exponents to rounding precision. The results at our rates are not tabulated values copied from the paper.

| $\ell$ | $R$ | GV weight | Grover–Prange time exponent | KT MMTQW time exponent | LWP derived time exponent | LWP memory exponent |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 0.5000 | 0.110028 | 0.059933 | 0.058272 | 0.056529 | 0.032193 |
| 3 | 0.6667 | 0.061490 | 0.051706 | 0.050179 | 0.047987 | 0.029908 |
| 4 | 0.7500 | 0.041693 | 0.043717 | 0.042316 | 0.040197 | 0.026233 |
| 6 | 0.8333 | 0.024623 | 0.032987 | 0.031780 | 0.029995 | 0.020460 |
| 8 | 0.8750 | 0.017129 | 0.026475 | 0.025404 | 0.023914 | 0.016627 |

Exponents are asymptotic log-time/log-memory rates per shortened code length $N$. The LWP formula optimizer found lower time exponents than the two other included algorithm families at all five rates. This is a comparison among these included algorithms only—not proof that LWP is globally optimal or that no better quantum ISD attack exists.

## 40.4 Illustrative direction-discovery size screen

Using the LWP derived time exponent, finite shortened rate $R'=(k-1-n)/(k-1)$, and rounding $k$ to a multiple of $\ell$, the illustrative 128-bit direction-discovery screen is:

| $\ell$ | $n$ | $k$ | $N=k-1$ | Explicit full $A$ storage |
|---:|---:|---:|---:|---:|
| 2 | 1,133 | 2,266 | 2,265 | 641,845 bytes |
| 3 | 890 | 2,670 | 2,669 | 891,113 bytes |
| 4 | 797 | 3,188 | 3,187 | 1,270,418 bytes |
| 6 | 712 | 4,272 | 4,271 | 2,281,248 bytes |
| 8 | 670 | 5,360 | 5,359 | 3,591,200 bytes |

Full explicit $A$ storage is $k^2/8$ bytes. The package also contains 192-bit and 256-bit screens.

These values target only the low-weight direction-discovery decoding subproblem under the selected algorithm/formula. They are not security parameters for the complete $F_A^T$ endpoint function, are not lower bounds, and do not imply that an attacker who finds a direction can invert $F_A$ or fast-forward it.

## 40.5 Status and limitations

- **PROVEN:** exact $d_0,d_1$ puncturing identities.
- **PROVEN:** for iid-uniform $A_0$, each fixed-coordinate punctured instance has the random-syndrome distribution, including the $d_1$ instance.
- **EXPERIMENTALLY CHECKED:** 217 exhaustive small full-rank matrices, zero identity mismatches.
- **DERIVED / NUMERICALLY OPTIMIZED:** formula-based rate-specific exponents for three included quantum ISD families; LWP formula checked against its published numerical point.
- **UNRESOLVED:** joint exploitation of the correlated $k$ puncturings; quantum lifting of 2026 progressive-sieving ISD; full multi-challenge fixed-$A$ / DOOM analysis; circuit-level logical-qubit and depth accounting; end-to-end cost after directional-rank/MQ elimination.

Step 6 remains **IN PROGRESS**. Do not freeze parameters and do not move to Step 7.

## 40.6 Next work

1. Analyze the correlation and potential joint decoding speedup across the $k$ punctured instances.
2. Audit the 2026 progressive-sieving ISD framework and determine what is known, or plausibly possible, for a quantum adaptation.
3. Analyze multi-challenge / decoding-one-out-of-many attacks for fixed public $A$.
4. Combine direction-discovery cost with the subsequent directional-rank/MQ solver to obtain an end-to-end inversion estimate.
5. Translate abstract attack exponents into circuit-level time, logical qubits, and memory where source formulas support it.

## 45. Multi-target MQ, corrected one-step inversion, and residual degree profile

### 45.1 Section-independent target-variation rank

For full-row-rank `A0 in F2^{n x k}`, let `V` span `ker(A0)` and `R` be any linear right inverse (`A0 R=I`). The target-dependent linear term in the mod-4 reduced MQ system is

`L_R(y0)=(V^T P_i R y0)_i`,

where `P_i` are the alternating polar matrices of the row quadratic forms.

Define `W={u : V^T P_i u=0 for every i}`. Exact theorem: `W` consists of indicator vectors of unions of connected components of the binary column matroid of `A0`; `dim(W)` is the number of components. For every linear right inverse,

`rank(L_R) >= n-rank(A0(W))`.

If the column matroid is connected, `W=span{1}` and `rank(L_R)>=n-1`. Thus no single linear section makes all targets share one MQ polynomial differing only by constants. This does not exclude nonlinear sections or a general batch solver.

Under the uniform random-matrix/full-row-rank model with `k=2n`, a union bound on matroid disconnection is at most `2.37e-2` at n=12, `1.526e-4` at n=20, `5.96e-8` at n=32, and `2.78e-17` at n=64. These are rigorous upper bounds from a union bound, not estimated true probabilities.

### 45.2 Correct one-step inversion cost

For a known image point `y`, solve `A0 b=-y mod2`. If `rank(A0)=n`, the candidates form an affine space `b=b0+Vz` with `k-n=n(ell-1)` free bits. Checking the full map with Grover gives

`O(2^((k-n)/2) poly(k,ell))`.

At `ell=2`, the residual inverse system is square Boolean MQ in `n` variables; the generic Grover exponent is `n/2`. Thus `n=128,k=256` gives 64 bits, not the earlier incorrectly assumed 128 bits. This is a one-step inverse algorithmic upper bound, not a forward endpoint shortcut.

Faugere et al.'s expected `2^((0.462+eps)n)` quantum BooleanSolve algorithm requires 0.17-strong semi-regularity. Their deterministic 0.47 exponent requires a separate 0.13-strong condition. We have not proved either condition for the structured system.

### 45.3 General residual Boolean degree theorem

Let `d=k-n=n(ell-1)` be the free variables after low-bit elimination. For each row's integer linear form `S(b)=sum_j a_j b_j`, the bit-r of `S mod2^(r+1)` equals `binom(S,2^r) mod2`. Expanding `(1+X)^{S(b)}=product_j[1+b_j((1+X)^{a_j}-1)]` shows that the coefficient of `X^(2^r)` has Boolean degree at most `2^r`. Negation adds only the OR of lower bits, whose degree is at most `2^r-1`. Affine substitution `b=b0+Vz` cannot increase degree.

Therefore each residual output bit r has degree at most `min(d,2^r)`. The complete residual system has `d` variables and `d` constraints, with layers of increasing degree:

- ell=2: square quadratic MQ;
- ell=3: square mixed-degree system, including quartic constraints;
- ell=4: includes degree-8 constraints;
- general ell: top bit has degree bounded by `min(d,2^(ell-1))`.

Exact ANF enumeration (five small independent matrices per ell) observed maximum degrees 2, 4, 8, 11, 15 for ell=2,3,4,5,6 respectively. This supports the bound but the theorem is the proof.

### 45.4 Strong semi-regularity finite diagnostics

For ell=2, two independent structured instances and two planted-random MQ controls were checked exhaustively over all `2^16` specializations, with four variables remaining free. The structured systems had 117 degree-3-prefix failures out of 131,072; controls had 121; neither had degree-4+ failures.

At n=30, gamma=1/6, 40,000 specializations per family were sampled across three structured instances and three controls. Both families had four prefixes without a degree-2 certificate: three root prefixes and one inconsistent degree-3 prefix. This is finite evidence only. The theorem's allowed bad-prefix bound at epsilon zero is about 2.72 million of 33.55 million prefixes; sampling 40,000 cannot prove the global condition.

Therefore the 0.462n quantum MQ estimate remains conditional/unresolved for our family.

### 45.5 Fixed-A endpoint low-bit distribution

For T=1, the low bits are exactly uniform whenever `rank(A0)=n`, because the low input bits are uniform and `A0` is surjective. For T>=2, exact finite full-state enumeration (correct negative sign) found low-bit collision ratios close to uniform: for six n=12 matrices, mean ratio was approximately 1.00019 at T=2, 1.00069 at T=4, and 1.00167 at T=8. One n=12 matrix had ratio 1.00709 at T=32 and 1.01455 at T=64. A random-map control at T=32 had ratio 1.00794. This is not an asymptotic proof.

An earlier run accidentally used `+A G^{-1}`. It is invalidated and must not be cited; only the corrected negative-sign scripts/data are authoritative.

### 45.6 Step 6 status

Step 6 remains **IN PROGRESS**. No parameters are frozen. Next: staged higher-bit inversion for ell>=3, larger structured semi-regularity tests, general batch MQ solving for target-linear variants, and a joint attack-cost screen that keeps one-step inversion separate from forward endpoint computation.

## 46. Step 6 — Staged Inversion Test

The one-step inversion problem was tested as a staged system after solving the low output bit.

For full-rank `A0`, the first low-bit equation `A0 b = y0` leaves

`d = k-n = n(ell-1)`

binary residual variables. The first higher output bit is an `n`-equation Boolean quadratic system in these `d` variables; later output bits have degree at most `min(d,2^r)`.

### Results

1. **Candidate-space pruning**
Exhaustive small-state experiments show that each additional output bit prunes approximately `n` bits of candidate entropy. No early layer collapsed the candidate space substantially more than the random-like expectation.

2. **First-layer structure**
The first quadratic layer is not a generic independent random MQ distribution. Its quadratic polars are generated from the common public `A0`, and the equations are correlated.

3. **Common radical**
The quadratic polar matrices exhibit a noticeably larger common radical at small `n` than independent random quadratic controls. The average radical dimension decreases rapidly as `n` grows in the tested ranges. Most of the radical coordinates are constrained by the linear terms, so the apparent low-rank structure has not produced a scalable free-variable attack.

4. **Square restriction**
Fixing `d-n` variables and leaving an `n x n` quadratic system produced root counts close to random planted-MQ controls in the tested small cases. No strong finite-size collapse was observed.

5. **Conditional staged quantum attack**
Direct Grover over the residual space costs `2^{n(ell-1)/2}`. A speculative staged strategy using a square-MQ solver with exponent `0.462n` plus coherent amplitude amplification over the remaining stages would cost about

`2^{0.462n + (ell-2)n/2}`

if its strong extra assumptions held. This is only `0.038n` exponent improvement over direct Grover. The coherent state-preparation step is not presently available as a proved reusable algorithm for our system.

6. **Briaud et al. 2026 quantum advantage**
Their polynomial-time quantum solver applies to specific underdetermined polynomial distributions satisfying shift-invariance, 2-wise independence, and independent polynomial sampling. We have not established these hypotheses for our correlated first-layer system. Therefore the result is **not currently an applicable attack**.

### Status

**NO CONCRETE STAGED-INVERSION BREAK FOUND.**

- candidate pruning: EXPERIMENTALLY SUPPORTED
- first-layer degree bound: PROVEN
- common-radical behavior: EXPERIMENTALLY SUPPORTED
- scalable low-rank exploit: UNRESOLVED
- coherent staged solver: SPECULATIVE
- direct quantum polynomial-time underdetermined-MQ attack: UNRESOLVED

### Next Step 6 task

Formally derive the coefficient distribution of the first-stage quadratic system from `(A0,A1,b0,V)`, and test/attempt to prove or disprove the structural hypotheses needed by underdetermined-MQ quantum algorithms (especially shift invariance and 2-wise independence), followed by a dedicated search for a joint solver exploiting the shared `A0` correlation.

Do not freeze parameters yet.

## 47. First Quadratic Layer: Exact Distribution and Applicability of Modern Quantum MQ Algorithms

We tested the modern quantum underdetermined-polynomial avenue against the first higher-bit inversion layer.

### Exact distribution result

For `A=A0+2A1 mod 4`, `rank(A0)=n`, nonzero low-bit target `y0`, and

\[
A_0b_0=y_0,\qquad b=b_0+Vz,\qquad V:\mathbb F_2^d	o\ker A_0,\ d=k-n,
\]

the first higher-bit equation for each row has the form

\[
p_i(z)=q_i(z)+\ell_i(z)+c_i,
\]

where `q_i` is fixed by `A0,V,b0` and the random part comes from the uniformly random row of `A1`.

Because `y0 != 0`, `b0` is outside `ker(A0)`, so `[V b0]` has rank `d+1`. Thus

\[
a_{1,i}\mapsto(a_{1,i}V,\ a_{1,i}b_0)
\]

is surjective, giving a uniform affine component.

Therefore, conditional on `A0,y0 != 0`:

- each row-polynomial distribution is exactly shift-invariant;
- each row-polynomial distribution is exactly 2-wise independent;
- rows are independently sampled because the rows of `A1` are independent.

The exceptional `y0=0` case occurs with probability `2^{-n}` for a uniform random low-bit target and must still be handled separately for worst-case security.

Exact exhaustive `n=2,k=4` checks over all full-row-rank `A0`, every nonzero `y0`, every possible `A1` row, and every pair of distinct evaluation points produced zero violations.

### Modern quantum MQ applicability

Briaud et al.'s SODA 2026 quantum polynomial-solving theorem accepts shift-invariant and 2-wise independent polynomial distributions, but the construction/theorem also relies on a specific global linear-code architecture:

- polynomial equations are placed on disjoint variable blocks;
- a dense extension-field Reed–Solomon / generalized Reed–Solomon code couples the blocks.

Our first-stage system does not have this architecture:

- all row polynomials share the same residual variables;
- the natural binary linear relation `A0 b=y0` has already been eliminated by parameterizing `b=b0+Vz`;
- there is no matching extension-field RS code constraint.

Therefore the published polynomial-time quantum algorithm **does not directly apply** to our inversion system.

### Quadratic polar-rank screen

Finite samples of individual first-layer quadratic polar ranks increase toward the ambient dimension:

`n=4 ~1.8`, `6 ~3.6`, `8 ~5.4`, `10 ~7.4`, `12 ~9.3`, `16 ~13.2`, `20 ~17.0`, `24 ~21.0`, `32 ~28.8`.

This means low quadratic rank is not the obvious reason the modern framework fails to transfer. A custom adaptation would need to exploit the shared-variable / missing-code structure.

### Literature caution

The 2024 quadratic precursor was withdrawn after the authors reported being informed of a classical attack. The current relevant source is the revised degree-general SODA 2026 paper. A secondary web critique flags possible issues in its decoding proof; this is not treated as established invalidity because no author correction/retraction was found.

### Status

- polynomial-side shift invariance: PROVEN (conditional on nonzero `y0`)
- polynomial-side 2-wise independence: PROVEN (conditional on nonzero `y0`)
- row independence: PROVEN (conditional on `A0,y0`)
- direct application of Briaud et al. quantum solver: REJECTED
- custom adaptation to shared-variable system: UNRESOLVED
- new quantum break: NONE FOUND

### Next Step 6 attack

Investigate whether `A0 b=y0` can be retained in a mathematically equivalent formulation that supplies the kind of global code constraint needed by the Briaud framework, without changing the original inversion problem. If not, attack the shared-variable quadratic family directly using Fourier/root-state methods.

## 48. 128-bit Security Gate Before Step 7

Before moving to Step 7, a dedicated 128-bit screening was performed against the concrete attack families established through Steps 4-6.

### Candidate family

The cleanest conservative family is ell=2, so

q=4, k=2n.

For ell=2, one-step inversion after the exact low-bit linear reduction becomes a square Boolean MQ system in n residual variables.

### Why n=256 is insufficient for a conservative 128-bit gate

Generic Grover inversion costs about

2^(n/2).

Thus n=256 gives 128 bits.

However, Faugere et al. give a Las-Vegas quantum square-MQ algorithm with average complexity

O(2^(0.462 n))

under a natural algebraic assumption. Therefore n=256 gives only about 118.27 bits under that known attack model.

### Threshold

The 0.462 exponent reaches 128 bits at

n >= ceil(128/0.462) = 278.

### Working conservative parameter set

The next-stage working candidate is

n=320,
ell=2,
k=640,
q=4.

This gives:

- generic Grover inversion: 160 bits;
- 0.462 square-MQ estimate: 147.84 bits;
- explicit matrix size: k^2 bits = 409,600 bits = 51,200 bytes = 50 KiB.

A compact 32-byte seed for A remains an aspirational representation, not yet a proven compact-public-key construction.

### Important caveats

The 0.462 MQ result is conditional on its algebraic assumption and is not a lower bound. We have no proof that the structured MQ family generated by the construction satisfies that assumption asymptotically.

The quantum ISD estimate for low-weight kernel directions is only a subproblem cost. No full inversion or endpoint attack from that direction-finding procedure has been established, so it must not be treated as the security level of F_A.

ell>=3 remains less attractive for the conservative gate because the first higher-bit layer is underdetermined and modern quantum algorithms for certain underdetermined polynomial distributions create an additional unresolved attack surface.

### Decision

Step 6 can be considered complete enough to enter Step 7 using (n,ell,k,q)=(320,2,640,4) as the working research candidate.

This does NOT mean the construction is proven 128-bit secure or that its sequentiality is proven. It means the current known concrete attack screen clears 128 bits with margin under the stated assumptions.

## 49. Step 7 — Exact-Binary F_A Compatibility with the Lattice TLP Compiler

### Working parameters

For Step 7 the temporary research candidate is:

- n=320
- ell=2
- q=4
- k=n*ell=640
- A in Z_4^(320 x 640)
- state encoding = 640 bits = 80 bytes

These parameters are not yet a final security selection.

### Exact compiler-compatible encoding

Let Enc_2 map each q=4 coordinate to its unique 2-bit binary representation. Then

Enc_2 : Z_4^320 -> {0,1}^640

and define

f_A = Enc_2 o F_A o Enc_2^{-1}.

Therefore

f_A^T(Enc_2(x)) = Enc_2(F_A^T(x)).

The generic lattice-TLP compiler of Agrawal–Malavolta–Zhang requires only an efficiently computable sequential function f:X->X; it does not require their listed candidate f_A(x)=G^{-1}(Ax). Hence the earlier orientation mismatch is not a compiler incompatibility.

### Output-only security match

The compiler defines sequentiality as hardness of computing f^T(x) itself in o(T) depth for random x. This directly matches the Step-5 endpoint-only sequentiality assumption for F_A.

The compiler proof uses an endpoint reduction; it does not require a full binary trace to be recovered by the attacker.

### Conditional TLP composition

With a secure reusable rGC/SRE (or the paper's plain-model sublinear randomized encoding), the generic theorem gives:

  endpoint sequentiality of f_A

- encoding/garbling security
=> secure TLP.

For the quantum claim, every encoding/garbling assumption must be instantiated against QPT adversaries; the word "lattice" alone is insufficient.

### Two deployment modes

**Fixed-A reusable mode:** A is part of the public circuit and is reused. This is the natural match for reusable setup and corresponds to Model A, so multi-challenge/preprocessing security must be included in the endpoint assumption.

**Fresh-A plain mode:** A changes per puzzle. This better matches Model B but does not allow one reusable setup to cover all distinct circuits. A plain/sublinear-encoding instantiation is the cleaner route.

### Parameterization caveat

The compiler paper uses one symbol lambda for both the cryptographic security parameter and f's input length. Our candidate has a 128-bit cryptographic target but a 640-bit function state. The final theorem should therefore be restated with separate parameters kappa=128 and L=640=5*kappa. This is a formal parameterization cleanup, but must be written explicitly.

### Implementation validation

A deterministic 320x640 q=4 KAT passed using both the direct definition and a packed bit-mask implementation.

The packed C++ implementation measured approximately 33.9 microseconds per one-step iteration on the available container over 20,000 iterations. This is not a user's-machine benchmark and carries no cryptographic performance/security claim.

### Status

**STEP 7 — COMPATIBILITY PROVED AT INTERFACE/REDUCTION LEVEL.**

Step 7 does not yet justify calling the complete TLP quantum-secure because the concrete SRE/rGC instantiation, quantum assumptions, parameterization, and setup model remain to be finalized.

Next roadmap step: **Step 8 — complete multi-bit key release**, with explicit multi-instance/quantum analysis.

## 50. Step 8 — Multi-Bit Key Release

Goal: derive a 256-bit key from the single delayed endpoint without running 256 independent sequential chains.

Recommended construction:

```text
z = F_A^T(x)
K = SHAKE256(
    "D1-KDF-v1" || sid || A_id || x || z
)[0:32]
```

The preferred design is one 640-bit endpoint (temporary Step-7 candidate n=320, ell=2, q=4, k=640) followed by a domain-separated 256-bit SHAKE output.

Security reasoning:

- Do NOT claim that ordinary one-wayness/sequentiality alone makes H(z) pseudorandom in the standard model.
- In the QROM, use a One-Way-to-Hiding (O2H) reduction.
- If a pre-release quantum adversary distinguishes H(context||z) from a random 256-bit string, O2H yields an algorithm that recovers/queries the hidden input context||z with related non-negligible success.
- Therefore a successful early key distinguisher gives a successful early endpoint-finding algorithm, contradicting the Step-5 endpoint-sequentiality assumption.

Classification:

- Single endpoint -> 256-bit key: PROVEN by construction.
- QROM key hiding from endpoint sequentiality: PROVEN CONDITIONALLY via O2H.
- Standard-model extractor security: UNRESOLVED.
- 256-bit key does NOT imply 256-bit overall security; overall target remains 128-bit under Step-6 screening.

Rejected preferred design:

- 256 independent sequential locks. It multiplies sequential instances and creates unnecessary multi-target/preprocessing complexity.

Optional variant:

- Domain-separated subkeys K_i from the same endpoint use the same QROM/O2H argument.

Important implementation rule:

- Do not derive the key from only low bits of z without an independent extraction/hardcore-bit theorem.


---

# 51. Re-Audit Remediation & Evidence-Label Reconciliation (2026-12-26)

This section resolves the P1–P3 audit findings without deleting historical text.

## 51.1 P1 — Missing Sources & Quarantine Status

- **`step6_directional_ISD_screen.csv`:** **`UNREPRODUCED — DO NOT CITE`**. The generating source (`step6_directional_ISD_screen.c`) and its compile/run command are missing from the repository. Also quarantined in `03_Direction 1-State Dependent Hypergraph Rewriting/step6_parameter_selection_research_package_2026-12-25/step6_parameter_selection_research_2026-12-25/README.md`.
- **`nested_lattice_tlp_chain_pilot` (Section 28):** **Archived / missing from repository**. Both `nested_lattice_tlp_chain_pilot.py` and `nested_lattice_tlp_chain_pilot_report.md` are absent and should not be cited as active reproducible artifacts.
- **Step 8 KDF harness:** Added `03_Direction 1-State Dependent Hypergraph Rewriting/step8_multibit_key_release_current_batch_2026-12-26/test_kdf.py` (deterministic SHAKE256 KAT for `K = SHAKE256("D1-KDF-v1" || sid || A_id || x || z)[0:32]`, domain-separation checks on `sid`, `A_id`, `x`, `z`, and exact 32-byte length). Updated `SHA256SUMS.txt` (`67f929dc6960177d38af2df9a6718164574f52a0c0b618c678005dea403e88d9`).

## 51.2 P2 — Step 7 Test Rigor & Scope

All changes in `03_Direction 1-State Dependent Hypergraph Rewriting/step7_tlp_compatibility_current_batch_2026-12-26/`:
- **`f4_reference.py`:** Removed dead `if False else 0` expression in `build_masks`; `__main__` now loads and verifies SHA-256 digests of `kat_A_packed.bin`, `kat_x_packed.bin`, `kat_y_packed.bin`, tests `f_naive` vs. `f_masked` across sequential rounds `T = 1..100`, and writes `kat_multi.txt` (`T = 1, 2, 10, 100`).
- **`verify_kat.cpp`:** Verifies `T = 1` byte-exact against `kat_y_packed.bin` and verifies `T = 1, 2, 10, 100` checkpoint sums and packed q=4 buffers against `kat_multi.txt`.
- **`bench_q4.cpp`:** Runs `verify_against_kat()` using bit-sliced `m1/m2/m3` against `kat_A_packed.bin`, `kat_x_packed.bin`, `kat_y_packed.bin` and exits non-zero on mismatch before the 20,000-iteration timing loop.
- **`tlp_interface.py`:** Strictly a shape/interface check (`toy_psolve` ignores `endpoint`); **not** cryptographic TLP testing. Recorded in `REPORT.md`.
- **`Makefile` and `run_tests.sh`:** Single command to compile both C++ targets with `-O2 -Wall -Wextra -std=c++20` and run `f4_reference.py`, `tlp_interface.py`, `verify_kat`, and `bench_q4`.

## 51.3 P3 — Strict Evidence Labels (Reconciling Section 0)

| Step | Evidence Label | Notes |
|---|---|---|
| Step 1 | `SPEC-FROZEN` | Problem definition & attacker model frozen. |
| Step 2 | `SPEC-FROZEN` | Not yet tested end-to-end. |
| Step 3 | `CONDITIONAL-PROVED` / pointer to Sec. 35.4–35.6 | Reconciles Section 0 with the history-preserving reversible construction in Sec. 35.4–35.6. |
| Step 4 | `EXHAUSTED-SEARCH` / `TESTED-REPRODUCIBLE` | Explicitly **not** a lower-bound proof. |
| Step 5 | `ASSUMED/CONJECTURAL` | Exact-binary sequentiality is **not** proved. |
| Step 6 | `IN PROGRESS` | Reconciles Sec. 0 with Sec. 48; `step6_directional_ISD_screen.csv` is quarantined (`UNREPRODUCED — DO NOT CITE`). |
| Step 7 | `CONDITIONAL-PROVED` (interface only) + `TESTED-REPRODUCIBLE` | After P2 harness fixes above; `tlp_interface.py` is shape-only. |
| Step 8 | `CONDITIONAL-PROVED` (QROM O2H only) | Standard-model unresolved; linked to `test_kdf.py`. |
| Step 17 | `TARGET-FROZEN` | Aspirational target only. |

## 51.4 Corrected Paths for Sections 31.10 and 32.9

The following unpacked directories replace the referenced missing `.zip` archives (`quantum_preprocessing_audit.zip`, `quantum_preprocessing_dense_attack.zip`, `quantum_arithmetic_2d_cascade_audit.zip`, `quantum_cascade_boundary_audit.zip` — archives no longer present):
- `03_Direction 1-State Dependent Hypergraph Rewriting/quantum_arithmetic_test/`
- `03_Direction 1-State Dependent Hypergraph Rewriting/quantum_preprocessing_dense_attack/`
- `03_Direction 1-State Dependent Hypergraph Rewriting/quantum_cascade_boundary_audit/`

## 51.5 Repo Hygiene

- Removed tracked `__pycache__/dense_precomputation_attack.cpython-313.pyc` from `03_Direction 1-State Dependent Hypergraph Rewriting/quantum_preprocessing_dense_attack/`.
- Added `.gitignore` ignoring `__pycache__/` and `*.py[cod]`.

## 52. Low-Rank Quadratic Pencil, Row-Space Codes, and Joint-Radical Attack (2026-12-26)

### 52.1 Research objective

Investigate whether the first quadratic layer of the mod-4 preimage MQ system has exploitable low-rank structure.

The objective is not merely to identify low-rank quadratic forms. It is to determine whether an attacker can exploit them to solve the complete preimage problem faster than the existing generic quantum search estimates.

The temporary candidate remains:

`n=320, ell=2, k=640, q=4`

No parameters are frozen, and no end-to-end 128-bit security claim is established.

### 52.2 Exact quadratic-pencil representation

Let

`H=A0 in F2^(n x k)`

and define

`C=ker(H)`

and

`D=Row(H)=C^\perp`.

Let `V` be a `k x n` basis matrix for `C`.

After solving the low-bit equation and parameterizing the remaining binary variables, the first quadratic layer consists of polynomials

`p1(z), ..., pn(z)`.

For a coefficient vector `s in F2^n`, define `P_s` as the polar matrix of `sum_i s_i p_i`.

The exact identity is

`P_s = V^T diag(H^T s) V`.

Consequently, the quadratic matrix pencil is directly related to the binary row-space code `D`.

This is a MinRank-type structure: low-rank combinations of quadratic equations correspond to low-weight or otherwise structurally special codewords in `D`.

**Status: PROVEN.**

### 52.3 General rank identity

For a nonzero codeword

`c=H^T s in D`,

define:

- `S=support(c)`
- `w=wt(c)`
- `D_S={d in D : support(d) subset of S}`
- `gamma=dim(D_S)`
- `delta=dim(D_S intersection D_S^\perp)`

Let `U` be the projection of `C` onto the coordinates in `S`.

The exact orthogonality relation is

`U^\perp=D_S`.

Therefore,

`rank(P_s)=w-gamma-delta`.

For a minimum-weight nonzero codeword, `gamma=1`. Its self-orthogonality depends on its weight parity, giving

- `rank(P_s)=w-1` if `w` is odd
- `rank(P_s)=w-2` if `w` is even

For non-minimum codewords, larger supported subcodes and their self-orthogonality may reduce the rank further. This remains important when searching for the complete rank spectrum.

**Status: PROVEN.**

### 52.4 Probability of the minimum supported-codeword case

For a uniformly random binary `[640,320]` code, an ordered-pair counting argument considers distinct nonzero codewords `c,d` satisfying

`wt(c)<=75`

and

`support(d) subset of support(c)`.

The expected number of such offending pairs is bounded by approximately `2^-235.67`.

By Markov's inequality,

`Pr[exists c,d violating gamma=1] <= 2^-235.67`.

Thus, in the stated random-code model, with probability at least `1-2^-235.67`, every nonzero row-space codeword of weight at most 75 has `gamma=1`.

Consequently, its polar rank follows the parity-dependent formula in Section 52.3.

**Status: PROVEN probabilistically under the random-code model.**

### 52.5 Expected number of low-weight row-space codewords

For a uniformly random binary `[640,320]` code, the expected number of nonzero codewords of weight at most 75 is

`((2^320-1)/(2^640-1)) * sum(j=1..75, C(640,j)) ~= 692.08`.

The expected number of exact-weight-75 codewords is approximately `600.58`.

The membership indicators for distinct nonzero vectors in a uniformly random fixed-dimensional subspace are pairwise negatively correlated. Therefore,

`Var(Z)<=E[Z]`.

Chebyshev's inequality gives

`Pr[Z<512] <= E[Z]/(E[Z]-512)^2 ~= 0.02135`.

A binary vector space of dimension 9 contains only 511 nonzero vectors. Hence,

`Pr[lambda_10(D)<=75] >= 97.86%`.

Here `lambda_r(D)` denotes the smallest weight threshold whose codewords span a subspace of dimension at least `r`.

This establishes a likely supply of multiple independent low-rank equation combinations, not a complete low-rank basis.

**Status: PROVEN probabilistic bound under the random-code model.**

### 52.6 Independent low-rank combinations

A separate dependency count considers exact-weight-75 codewords.

Because every such word has odd Hamming weight, any binary linear dependency among distinct such words must contain an even number of terms.

The reported expected counts for minimal dependencies of sizes four and six are approximately

`2^-27.93`

and

`2^-81.17`,

respectively.

Together with the fact that a dependency among seven distinct words must contain a minimal even dependency of size at most six, these estimates support the existence of at least seven independent exact-weight-75 words with high probability.

The previous analytical screen reported a conservative probability exceeding 99.8%.

The detailed expectation calculations should be retained with the reproducibility artifacts and independently rechecked before using this figure in a formal security argument.

**Status: PROBABILISTIC / ANALYTICAL SCREEN; arithmetic audit required.**

### 52.7 Joint-radical identity for seven forms

Let `c1,...,c7` be seven independent exact-weight-75 row-space codewords, and let

`Si=support(ci)`

and

`U=union(Si)`.

Since each codeword has odd weight, the radical of its polar form has the exact coordinate characterization

`v|Si=lambda_i 1`.

For `v in C=D^\perp`,

`ci dot v=75 lambda_i=0`

implies `lambda_i=0`.

Therefore,

`Rad(p1,...,p7) subset of C intersection F2^(U^c)`,

and the joint-radical direction must vanish on the union of all seven supports.

This is stronger than simply measuring the individual ranks. Seven forms of rank 74 can have individual radicals of dimension 246, while their joint radical can be trivial.

**Status: PROVEN, conditional on the seven selected codewords being independent and having odd weight.**

### 52.8 Support-union experiment

A support-distribution experiment sampled 20,000 sets of seven independent uniformly chosen 75-coordinate supports from a 640-coordinate universe.

Reported results:

- Mean union size: approximately 372.5.
- Smallest observed union: 343.

These are support-sampling results, not a complete sampling of actual independent weight-75 codewords in a random binary code. The distinction must be retained.

Conditional on a selected seven-dimensional codeword span `L` with union support `U`, the code `C=D^\perp` is modeled as a uniformly random 320-dimensional subspace of the 633-dimensional space `L^\perp`.

The coordinate subspace supported on `U^c` has dimension

`d=640-|U|`.

The exact probability of a nonzero intersection is

`1 - 2^(dK) * GaussianBinomial(M-d,K)/GaussianBinomial(M,K)`,

where

`M=633`, `K=320`,

and `GaussianBinomial(a,b)_2` denotes a Gaussian binomial coefficient.

At the smallest observed union size 343, the calculated probability is approximately `1.526 x 10^-5`.

At the mean union size, it is approximately `2^-45`.

These estimates support the conclusion that the obvious common-radical elimination is unlikely under the stated support model. They do not prove that all possible joint algebraic attacks fail.

**Status: EXPERIMENTALLY SUPPORTED + EXACT CONDITIONAL SUBSPACE FORMULA.**

### 52.9 Equation-basis transformation does not automatically simplify MQ solving

For the full system

`p(z)=t`,

an invertible equation transformation

`p'(z)=M p(z)`

and

`t'=M t`

preserves the polynomial ideal:

`<p1-t1, ..., pn-tn>`.

Therefore, merely expressing the system in a basis of low-rank quadratic forms does not change its solution set or generic ideal invariants.

A specialized algorithm may still exploit the matrix-pencil structure, but that requires a concrete solver and a demonstrated complexity improvement.

This is a key distinction: low-rank equations are an attack lead, not an inversion result.

**Status: PROVEN algebraically.**

### 52.10 Relation to MinRank and code-distortion algorithms

The low-rank pencil naturally connects the inversion problem to MinRank and successive-minima problems in binary linear codes.

The 2026 MinRank literature warns that generic Hilbert-series estimates may fail to predict specialized Macaulay behavior. Therefore, the existence of low-rank equation combinations must be tested with actual solvers rather than dismissed using generic MQ heuristics.

A generic successive-minima method with `O*(2^K)` complexity is still exponential for `K=320`. It does not establish a practical method for finding a complete low-rank basis at our candidate dimensions.

**Status: LITERATURE CONNECTION; NO COMPLETE ATTACK ESTABLISHED.**

### 52.11 Security implications

The new result corrects the earlier impression that the quadratic pencil has no significant low-rank structure.

What we now know:

1. Low-weight row-space words produce genuinely low-rank quadratic forms.
2. Multiple independent low-rank forms are likely available.
3. The obvious shared-radical attack is weakened substantially when combining seven such forms.
4. An invertible equation-basis transformation alone does not simplify the underlying ideal.
5. A specialized MinRank/MQ solver exploiting the full pencil remains possible.

What we do not know:

- Whether low-weight words span a large fraction or the entirety of the row space at the target parameters.
- Whether the attacker can find a useful low-rank basis efficiently.
- Whether a specialized Grobner, XL, SAT, MinRank, or quantum solver exploits that basis.
- Whether such a solver improves complete one-step inversion.
- Whether it can improve the endpoint computation `F_A^T(x)` in sublinear depth.

**No inversion break or endpoint fast-forwarding algorithm has been demonstrated.**

### 52.12 Correct status and next work

Step 6 remains IN PROGRESS.

No 128-bit end-to-end security claim is established. The temporary candidate

`(n,ell,k,q)=(320,2,640,4)`

is not frozen.

Next research tasks:

1. Construct actual toy instances with a known low-rank equation basis.
2. Compare Grobner, XL, SAT, and MinRank-style solving against planted-random MQ controls.
3. Preserve and exploit the linear terms, not only polar ranks.
4. Study successive minima for increasing `r`, especially near `r=n=320`.
5. Determine whether a useful low-rank basis can be found efficiently.
6. Recalculate the full inversion cost only if an actual solver improvement is established.

The governing distinction remains:

`low-rank discovery != MQ inversion != endpoint fast-forwarding`.

No changes to the original roadmap completion criteria are authorized by this result.


# 53. Low-Rank Attack Follow-Up: MinRank Literature and Quantum-ISD Benchmarks (2026-12-26)

## 53.1 Purpose

This section records the follow-up literature cross-check and quantitative benchmark analysis prompted by Section 52.

The key question remains unchanged:

`low-rank discovery != MQ inversion != endpoint fast-forwarding`.

The presence of low-rank quadratic combinations is now established/probabilistically expected under the stated code model. The unresolved question is whether an attacker can exploit them to obtain a materially cheaper complete preimage solver, and whether that solver can translate into sublinear online depth for `F_A^T`.

## 53.2 2026 MinRank literature strengthens the need for concrete solver testing

The 2026 paper **Cryptanalysis of MinRank 2.0** (Aragon, Bros, Perlner, Smith-Tone, Verbel, Cryptology ePrint Archive 2026/2733) is directly relevant to the Section 52 attack lead.

The paper reports:

- Improved kernel-search techniques that lower costs by 3--6 bits on the reported Mirath parameters and Courtois challenges, with further improvement in some hybrid variants.
- A solution of Courtois challenge D over `F_2` with 19x19 matrices, 81 unknowns, and target rank 10, using 11,434 CPU-days and an estimated `2^61` bit operations.
- Evidence that generic Hilbert-series assumptions can fail to predict the actual ranks of Macaulay matrices arising in Kipnis--Shamir attacks.
- Corrected Kipnis--Shamir complexity estimates that are 1--24 bits above the best competing attack on the reported Mirath parameter sets.
- Extensions of Support-Minors and Minors modelings with field equations that substantially change estimates over small fields.
- Rank predictions for the algebraic estimates are treated as assumptions and checked experimentally rather than accepted as automatic consequences of generic heuristics.

This does **not** give an attack on the present construction. It does establish that dismissing the Section 52 pencil using generic MQ/Hilbert-series intuition would be methodologically unsafe.

**Status: LITERATURE CONFIRMATION; NO ATTACK ON THE PRESENT INSTANCE.**

Reference:
https://eprint.iacr.asia/2026/2733

## 53.3 Quantum-ISD benchmark for finding low-weight row-space words

For the temporary random-code model `D = Row(H)` with parameters `[640,320]`, the expected number of exact-weight-75 codewords is approximately

`2^9.23 ~= 600.6`.

The expected number of nonzero codewords of weight at most 75 is approximately

`2^9.43 ~= 692.1`.

These values are already recorded in Section 52 and are model expectations, not measurements of the concrete candidate matrix.

A simple quantum-Prange-style benchmark for finding a weight-75 codeword gives

`(1/2) [ log2(C(640,320)) - log2(C(565,320)) ] ~= 41.05`

quantum search iterations in the idealized square-root-search model.

This `2^41.05` figure is **only a rough benchmark** for one low-weight-word discovery task. It is not the complexity of a complete MinRank attack, not the complexity of MQ inversion, and not an estimate of endpoint fast-forwarding.

The broader quantum-ISD literature confirms that quantum search/walk techniques can substantially reduce generic low-weight-codeword/decoding search exponents. Kachigar--Tillich reported an improvement from Bernstein's `2^(0.06035 n)` quantum ISD exponent to `2^(0.05869 n)` for their best algorithm. Later work continues to optimize quantum ISD circuits and tradeoffs.

Therefore, low-weight row-space codewords should be treated as potentially discoverable at a much lower cost than the full preimage search, which makes the subsequent specialized-solver experiment more important rather than less.

References:
- https://opencryptology.org/2017/213
- https://opencryptology.org/2026/1411

**Status: BENCHMARK + LITERATURE SUPPORT; NOT A COMPLETE ATTACK.**

## 53.4 Security interpretation

The combined evidence changes the attack priority but does not change the current security classification.

What is now better supported:

1. Low-rank quadratic combinations are a genuine structural property of the first layer.
2. Under the random-code model, many weight-75 combinations are expected.
3. At least some low-rank combinations may be much cheaper to discover than a generic 320-bit preimage.
4. Current MinRank literature demonstrates that specialized combinatorial and algebraic behavior can differ materially from generic MQ estimates.
5. Consequently, actual solver experiments are required before assigning a security cost to the low-rank pencil.

What remains unestablished:

- An efficient method to obtain a useful low-rank basis for the concrete candidate.
- A complete inversion algorithm exploiting that basis.
- A demonstrated reduction in one-step inversion complexity.
- A demonstrated sublinear-depth algorithm for `F_A^T`.
- A quantum attack that beats the current sequentiality assumption.

The correct research posture is therefore **attack-first, not heuristic-dismissal**: construct concrete solver experiments, compare against planted-random MQ controls, preserve the linear terms, and measure whether low-rank structure produces an actual end-to-end advantage.

## 53.5 Next experiments

Priority order:

1. Implement/reproduce small MinRank-style kernel-search, Kipnis--Shamir, Support-Minors/Minors, Grobner/XL, and SAT baselines on controlled toy systems.
2. Use planted low-rank systems and matched random MQ controls so that any observed speedup can be attributed to the pencil structure.
3. Test whether retaining the linear terms changes the attack substantially.
4. Measure successive minima `lambda_r(D)` for increasing `r`, rather than focusing only on the first few low-weight words.
5. Test whether a collection of low-rank forms can be converted into an efficient basis or reduced instance.
6. Only after a concrete inversion improvement is measured, propagate that cost into the full `F_A^T` endpoint analysis.

**Step 6 remains IN PROGRESS.**

No 128-bit end-to-end security claim is established, and the temporary candidate `(n,ell,k,q)=(320,2,640,4)` remains unfrozen.


# 54. Low-Rank Rank-Decomposition / Branching Solver Experiment (2026-12-27)

## 54.1 Purpose

This experiment tests the next attack hypothesis from Section 53:

`low-rank quadratic form -> canonical rank decomposition -> fewer solving branches`.

The question is not whether low-rank forms exist. Section 52/53 already establishes that they do. The question is whether the rank structure itself gives a measurable inversion advantage when the attacker actually solves the resulting quadratic system.

The experiment used fresh random full-rank `A0 in F2^(n x 2n)`, random `A1`, a planted binary preimage `b`, exact mod-4 output `y=(A0+2A1)b mod 4`, and the exact first-layer quadratic system obtained after solving `A0 b = y0` and writing `b=b0+Vz`.

Small dimensions were used so that the complete solution set could be enumerated exactly.

**Status: EXPERIMENTALLY TESTED; TOY-SCALE ONLY.**

## 54.2 Rank-guided single-equation test

For each quadratic equation, its polar matrix was computed and the equation was ordered by increasing quadratic rank.

The important observation is that canonical decomposition of a rank-`2m` Boolean quadratic form does not by itself shrink its zero set. The exact zero-set size was therefore measured rather than inferring a branch reduction from the rank.

Representative fresh-instance results:

| n | z variables | minimum quadratic rank | zero assignments of a minimum-rank equation | all assignments |
|---:|---:|---:|---:|---:|
| 5 | 5 | 2 | 16 | 32 |
| 6 | 6 | 2 | 32 | 64 |
| 7 | 7 | 4 | 64 | 128 |
| 8 | 8 | 4 | 128 | 256 |
| 9 | 9 | 2 | 256 | 512 |
| 10 | 10 | 4 | 512 | 1024 |

Thus the lowest-rank equation still leaves approximately one half of the assignments. Rank alone did not produce a sub-half branching factor.

**Status: EXPERIMENTALLY SUPPORTED.**

## 54.3 Sequential equation filtering

The next test applied the equations one by one, ordering the structured system by increasing quadratic-term support, and compared the surviving assignments with a planted-random quadratic control having the same number of variables and equations.

Exact survivor counts were:

| n | Structured survivors, including initial state | Random planted control |
|---:|---|---|
| 8 | 256, 128, 80, 42, 22, 11, 7, 3, 3 | 256, 128, 72, 34, 11, 5, 4, 3, 2 |
| 10 | 1024, 512, 272, 132, 74, 39, 21, 13, 6, 3, 2 | 1024, 544, 280, 148, 74, 41, 27, 15, 9, 7, 4 |
| 12 | 4096, 2048, 992, 496, 236, 106, 61, 35, 18, 10, 6, 4, 2 | 4096, 2016, 1008, 520, 264, 130, 60, 38, 17, 5, 3, 1, 1 |

The structured systems therefore do not exhibit a systematic branch-count advantage over matched random quadratic systems. Some prefixes retain fewer candidates than the control and some retain more.

This is a stronger negative result than simply observing that the equations have low rank: the low-rank ordering did not create a consistently smaller search tree in these exact toy instances.

**Status: EXPERIMENTALLY SUPPORTED; NO SOLVER ADVANTAGE OBSERVED.**

## 54.4 Interpretation

The experiment does not prove that no specialized low-rank solver exists.

It does establish the following narrower point:

`low-rank discovery != low-rank branching advantage`.

In particular:

1. Canonicalizing a low-rank quadratic form does not automatically reduce its solution set.
2. Choosing the lowest-rank equations first does not produce a consistent reduction versus matched random MQ controls.
3. The observed low-rank pencil therefore cannot currently be converted into an inversion shortcut merely by rank decomposition and equation ordering.
4. The result is compatible with the Section 52 algebraic observation that an invertible equation-basis transformation preserves the polynomial ideal.

The main unresolved attack possibilities remain specialized MinRank/Kipnis--Shamir methods, Gröbner/XL behavior at higher degree, SAT/XOR methods, code-decoding-assisted attacks, and quantum algorithms.

**Status: EXPERIMENTALLY SUPPORTED; ATTACK LEAD NARROWED, NOT ELIMINATED.**

## 54.5 Security consequence

This experiment does **not** justify increasing or freezing the candidate security level.

The temporary candidate remains:

`(n,ell,k,q)=(320,2,640,4)`.

No 128-bit end-to-end security claim is established.

The result does, however, reduce the immediate priority of the simplest rank-decomposition/branching hypothesis. The next solver work should concentrate on attacks that use the low-rank pencil in a genuinely algorithm-specific way rather than merely changing its basis.

The governing distinction remains:

`low-rank discovery != MQ inversion != endpoint fast-forwarding`.

**Step 6 remains IN PROGRESS.**

# 55. Correction of Low-Weight-Codeword Benchmark and Stern/Span Follow-Up (2026-12-27)

## 55.1 Purpose

This section corrects a methodological issue identified in Section 53.3 and records the next low-rank attack experiment.

The previous Section 53.3 described

(1/2)[log2(C(640,320))-log2(C(565,320))] ~= 41.05

as a rough "quantum-Prange-style benchmark for finding a weight-75 row-space codeword."

That interpretation was too strong and is superseded by this section.

## 55.2 Benchmark correction

A standard Prange-style information-set probability is naturally a syndrome-decoding quantity. In syndrome decoding one is given

H e = s, wt(e)=w

for a generally nonzero target syndrome. The basic information-set argument does not transfer unchanged to the zero-syndrome low-weight-codeword problem

H c = 0, c != 0, wt(c)=w.

For the latter problem, the nonzero codeword is itself the object being discovered. A naive choice of a square parity-check submatrix can be nonsingular and therefore have only the zero kernel vector. Consequently, the previous 41.05-bit expression is not a justified direct complexity estimate for low-weight row-space-word discovery.

The correction is important because the Section 52 MinRank lead concerns exactly this low-weight-codeword problem.

The literature confirms that Stern's algorithm was originally designed to search for codewords of a given weight and that the decoding formulation can be specialized to the zero-codeword target. It therefore provides a legitimate starting point for this attack class, but its combinatorial parameters must be analyzed explicitly rather than replaced by the basic Prange success probability.

Reference:
https://eprint.iacr.org/2009/589.pdf

**Status: CORRECTED.**

## 55.3 Simplified Stern/Lee-Brickell attack screen

A first quantitative screen was performed using the standard Stern geometry:

- code length N=640;
- code dimension K=320;
- target weight w=75;
- information set of size N-K=320;
- redundant set of size K=320, split into two 160-coordinate halves;
- p selected positions in each half;
- optional L zero-tested positions in the information set.

For a fixed target support, the idealized success probability of one round is

P = C(160,p)^2 C(320-L,w-2p) / C(640,w).

The per-round list-construction scale was approximated by

C(160,p).

Optimizing only this simplified work model gives:

- p=8;
- L=0;
- log2(1/P) ~= 26.655;
- log2(list work) ~= 44.020;
- combined classical work proxy ~= 2^70.675.

This is not a state-of-the-art ISD complexity, not a lower bound, and not a quantum complexity. It is an explicit attack screen showing why the previous 2^41.05 figure cannot simply be reused.

The L=0 optimum also shows that this simplified objective is effectively selecting a generalized Lee-Brickell-style branch rather than demonstrating an advantage from Stern's collision filter. A serious estimate must optimize the complete cost model, including list matching, Gaussian work, memory, and the best available ISD variants.

**Status: DERIVED TOY/ASYMPTOTIC SCREEN; NOT A SECURITY BOUND.**

## 55.4 Direct meet-in-the-middle sanity check

A separate direct low-weight-codeword search splits the 640 coordinates into two 320-coordinate halves and searches for weight-37 and weight-38 partial vectors whose syndromes cancel.

The dominant list sizes are

C(320,37) ~= 2^161.484

and

C(320,38) ~= 2^164.381.

Thus this elementary meet-in-the-middle construction is far too expensive to threaten the candidate at the classical level, and an idealized square-root quantumization would still be on the order of 2^82 list-search scale before accounting for the substantial memory/oracle costs.

This result is only a sanity check. It does not rule out Stern, Dumer, MMT, BJMM, progressive-sieving, or other ISD families.

**Status: BASELINE ONLY.**

## 55.5 Empirical successive-minima / low-rank-basis experiment

The next question is not merely whether low-weight words exist, but whether the low-weight words can span the entire binary row-space code.

For random full-rank [2n,n] binary codes, exhaustive enumeration was used at toy dimensions n=12,14,16,18,20. The threshold at which the span of all codewords up to that weight reached the full dimension n was measured.

Representative results from 3 samples:

| n | minimum threshold for full span |
|---:|---|
| 12 | 5, 6, 6 |
| 14 | 6, 6, 7 |
| 16 | 7, 7, 7 |

A larger 20-sample run gave:

| n | observed full-span threshold range | mean |
|---:|---:|---:|
| 16 | 6--7 | 6.85 |
| 18 | 7 | 7.00 |
| 20 | 7--8 | 7.45 |

These experiments are small enough for complete codeword enumeration and therefore measure the actual code, not a heuristic count.

The important observation is that, in these toy random codes, the minimum-weight codewords do not merely exist: low-weight words can rapidly span the entire code.

This does not establish the same property at [640,320]. It does establish that the correct target is the successive-minima profile lambda_r(D) rather than merely the minimum distance or the number of low-weight words.

**Status: EXPERIMENTALLY SUPPORTED AT TOY SCALE.**

## 55.6 Security interpretation

The research picture is now sharper:

1. The low-rank pencil is a genuine structural feature.
2. The earlier 41.05-bit "quantum-Prange" number must not be used as the direct cost of finding a low-weight row-space word.
3. A legitimate low-weight-codeword attack should use an actual codeword-search algorithm such as Stern/Lee-Brickell/related ISD families.
4. A simplified Stern/Lee-Brickell screen gives a classical work proxy around 2^70.7 for one weight-75 word at [640,320], but this is not a best-known-attack estimate.
5. Toy exhaustive experiments show that low-weight words can span the full code at surprisingly small relative weights.
6. Therefore, the next critical question is whether an attacker can obtain a large independent low-rank basis efficiently at the target dimensions.

The attack chain remains:

low-weight discovery -> independent low-rank basis -> specialized MQ/MinRank solver -> one-step inversion -> endpoint attack.

No link in this chain beyond the first structural correspondence has yet produced a complete inversion attack.

**No 128-bit end-to-end claim is established.**

## 55.7 Next research actions

Priority order:

1. Implement a complete Stern low-weight-codeword solver on toy codes and compare measured work with the analytic screen.
2. Extend to Dumer/MMT/BJMM-style codeword-search formulations where applicable.
3. Measure lambda_r(D) for r=1,2,4,8,...,n in the largest exhaustively enumerable toy codes.
4. Determine whether low-weight words are unusually linearly dependent or instead rapidly generate the full code.
5. Test whether the resulting low-rank basis materially changes Gröbner/XL/SAT/MinRank solving.
6. Only then propagate any measured solver improvement into the one-step inversion and endpoint-sequentiality analysis.

**Step 6 remains IN PROGRESS. The candidate (n,ell,k,q)=(320,2,640,4) remains unfrozen.**


# 56. Actual Stern-Style Toy Search and Multiplicity Audit (2026-12-27)

## 56.1 Purpose

Section 55 corrected the conceptual error in the old 2^41.05 benchmark, but its Section 55.3 screen was still only analytic. This section performs an actual Stern-style zero-syndrome low-weight-codeword search on random toy binary codes and uses the experiment to audit the role of low-weight-codeword multiplicity.

A small numerical correction is also recorded: in Section 55.3, for p=8 the list exponent is 43.020 bits, not 44.020 bits. Therefore the fixed-support work proxy is 2^69.675, not 2^70.675. The probability exponent 26.655 was correct.

**Status: CORRECTED + EXPERIMENTALLY TESTED.**

## 56.2 Implemented toy attack

For a random full-rank binary parity-check matrix H of size n x 2n, the experiment:

1. Randomly chooses an information set I of n coordinates and complementary set J of n coordinates.
2. Rejects the round if H_I is singular.
3. Splits J into two halves J1,J2 of n/2 coordinates.
4. Enumerates all p-subsets of J1 and J2 and computes their syndromes.
5. Combines pairs of partial supports and solves the unique H_I system for the information-set portion.
6. Accepts a nonzero weight-w codeword when the recovered information-set vector has weight w-2p.

This is a genuine zero-syndrome codeword-search experiment, rather than a syndrome-decoding calculation with a fixed nonzero target.

The implementation was tested on random toy instances where exhaustive enumeration can independently verify that weight-w codewords exist.

## 56.3 Measured toy results

The following measurements report the number of random information-set rounds until a weight-w codeword was found.

| n | N=2n | w | p | samples | mean rounds | median rounds |
|---:|---:|---:|---:|---:|---:|---:|
| 10 | 20 | 4 | 1 | 10 | 4.1 | 4.5 |
| 12 | 24 | 6 | 2 | 40 | 3.55 | 2.0 |
| 16 | 32 | 6 | 2 | 40 | 3.325 | 2.5 |
| 20 | 40 | 8 | 3 | 40 | 3.175 | 2.0 |

The probability that a random n x n binary matrix is invertible approaches the product of (1-2^-i), approximately 0.288788.

Thus roughly 1.79 bits of expected-round overhead arise solely from rejecting singular information sets. The observed round counts are consistent with this structural overhead and with the presence of multiple low-weight codewords.

## 56.4 Multiplicity is real and must be included

For a uniformly random [2n,n] code, the expected number of weight-w codewords is

E[A_w] = C(2n,w) / 2^n

up to the negligible finite-subspace correction.

For the target [640,320] model at w=75,

log2 E[A_75] ~= 9.230

and therefore

E[A_75] ~= 600.58.

For a fixed target support, the p=8 Stern pattern probability is

log2 P_fixed ~= -26.655.

The corresponding list-construction exponent is

log2 C(160,8) ~= 43.020.

Hence the fixed-support proxy is

43.020 + 26.655 = 69.675 bits

before accounting for memory, matching cost, Gaussian work, information-set rejection, and other ISD overheads.

However, the actual attack target is any weight-75 codeword, not one preselected support. To first order, the expected number of codewords matching one Stern pattern is multiplied by the expected number of weight-75 codewords, reducing the round exponent by approximately

log2(600.58) ~= 9.230 bits.

This gives an exploratory multiplicity-adjusted proxy of approximately

69.675 - 9.230 = 60.445 bits

before the additional implementation and algorithmic costs above.

This 60.445-bit figure is not a best-known ISD estimate and must not be treated as a security bound. It is a useful correction to the question being measured: the attack searches for any low-weight word in a code that is expected to contain hundreds of such words.

## 56.5 Why the toy experiment matters

The toy measurements reproduce the qualitative effect predicted by the multiplicity calculation.

For example, at n=20, w=8, p=3, the expected number of weight-8 codewords is about 73.34. The expected number matching a single Stern pattern is about 2.61 before conditioning on information-set invertibility. The empirical search therefore often succeeds after only a few random rounds, despite the fact that a fixed-support calculation would predict a much smaller per-round probability.

This is not an accidental implementation artifact: it is the expected consequence of searching for any codeword rather than one designated codeword.

## 56.6 Successive-minima connection

The earlier exhaustive toy experiments found full-span thresholds:

| n | observed full-span threshold examples |
|---:|---|
| 12 | 6, 6, 6, 6, 6 |
| 14 | 6, 6, 6, 7, 6 |
| 16 | 6, 7, 6, 7, 6 |
| 18 | 7, 7, 7, 7, 7 |
| 20 | 8, 8, 8 |

These measurements reinforce the reason for tracking the successive-minima function lambda_r(D): low-weight words may be plentiful enough to generate the entire code, even though the cost of finding those words is still the critical issue.

At the target dimensions, however, the toy evidence does not establish that the approximately 600 expected weight-75 words span a large fraction of the 320-dimensional row space. That remains an untested scaling question.

## 56.7 Security interpretation

The attack picture has changed in an important but still limited way:

1. The old 2^41.05 number remains inappropriate as a direct low-weight-codeword complexity.
2. The corrected simple Stern fixed-support proxy is about 2^69.7 classical work.
3. Because the target code is expected to contain about 600 weight-75 words, an attacker searching for any such word may obtain roughly a 9.23-bit multiplicity advantage in the first-order model.
4. This motivates a rough multiplicity-adjusted screen around 2^60.4 classical work, not a 2^69.7 fixed-target search.
5. Actual toy Stern searches exhibit the predicted multiplicity effect.
6. None of this demonstrates one-step MQ inversion, and still less an endpoint fast-forwarding attack.

The correct attack chain remains:

low-weight discovery -> independent low-rank basis -> specialized MQ/MinRank solver -> one-step inversion -> endpoint attack.

No 128-bit end-to-end claim is established.

## 56.8 Next research action

The next experiment should use the actual Stern search repeatedly on toy codes and track the rank of the accumulated low-weight codewords:

- cost to obtain 1 independent word;
- cost to obtain 2, 4, 8, ... independent words;
- fraction of discoveries that are linearly dependent;
- threshold weight required to reach full rank;
- comparison with exhaustive lambda_r(D) results;
- then feed the recovered low-rank forms into the quadratic solver experiment.

This directly measures whether the structural low-rank pencil can be turned into a useful attacker basis.

**Step 6 remains IN PROGRESS. The candidate (n,ell,k,q)=(320,2,640,4) remains unfrozen.**


# 57. Repeated Stern Rank-Accumulation Audit (2026-12-27)

# Section 57 — Repeated Stern Rank-Accumulation Audit (2026-12-27)

## Purpose

Section 56 established that multiplicity makes 'find any low-weight codeword' materially different from a fixed-support calculation. The next question is whether repeated Stern-style discovery actually produces an independent low-rank basis quickly, or whether most discoveries become linearly dependent.

This experiment measures:

- rounds to obtain rank 1, 2, 4, 8, and full rank;
- syndrome-pair tests accumulated at those milestones;
- dependent-discovery fraction;
- exact toy-code successive-minima profiles for comparison.

This is a toy-scale experiment only. It does not extrapolate the measured costs to [640,320].

## 57.1 Experimental method

For each random full-rank H in F_2^(n x 2n), the kernel has dimension n.

A Stern-style round samples a random information set I of size n, rejects when H_I is singular, splits the remaining n coordinates into two halves, enumerates p-subsets, matches syndrome pairs, solves the information-set coordinates, and records every nonzero weight-w kernel word found.

For the rank-accumulation campaign, several nearby weights were searched cyclically:

| n | searched (w,p) pairs |
|---:|---|
| 12 | (4,1), (5,2), (6,2) |
| 16 | (5,2), (6,2), (7,3) |
| 20 | (5,2), (6,2), (7,3), (8,3) |

Ten independent random codes were used at each dimension, with up to 100 cycles of the schedule. The schedule deliberately includes the low weights needed by the exact successive-minima profiles; this is an attack experiment, not an automatic parameter-selection algorithm.

The reported pair-test cost is the number of cross-list syndrome-pair combinations processed in invertible information-set rounds. Singular-round rejection is reported separately.

## 57.2 Rank accumulation results

Median / mean rounds to reach independent rank:

| n | rank 1 | rank 2 | rank 4 | rank 8 | full rank |
|---:|---:|---:|---:|---:|---:|
| 12 | 6.5 / 7.6 | 7.5 / 8.6 | 9.0 / 10.7 | 19.0 / 18.4 | 44.5 / 66.6 |
| 16 | 4.5 / 6.3 | 8.0 / 10.3 | 13.5 / 15.9 | 29.5 / 34.5 | 181.0 / 173.6 |
| 20 | 8.0 / 10.9 | 14.0 / 18.3 | 23.0 / 25.0 | 42.0 / 45.0 | 126.0 / 133.2 |

All 10/10 campaigns reached full rank within the 100-cycle budget.

The corresponding median / mean accumulated syndrome-pair tests were:

| n | rank 1 | rank 2 | rank 4 | rank 8 | full rank |
|---:|---:|---:|---:|---:|---:|
| 12 | 243 / 228 | 261 / 280 | 261 / 362 | 747 / 777 | 2,354 / 3,200 |
| 16 | 1,176 / 1,490 | 2,744 / 3,763 | 7,056 / 7,134 | 14,112 / 15,758 | 78,792 / 77,851 |
| 20 | 16,425 / 20,723 | 33,863 / 33,053 | 46,238 / 49,073 | 92,363 / 98,753 | 301,838 / 310,635 |

These pair counts are an internal combinatorial work proxy, not wall-clock or bit-operation complexity.

## 57.3 Dependent discoveries

At completion, the fraction of discovered weight-constrained codewords that were linearly dependent on the already accumulated basis was:

| n | mean dependent fraction | median |
|---:|---:|---:|
| 12 | 0.521 | 0.508 |
| 16 | 0.537 | 0.492 |
| 20 | 0.297 | 0.231 |

Thus multiplicity does not imply that every discovered low-weight word gives a new basis vector. A substantial fraction of hits are redundant.

However, redundancy did not prevent full-rank recovery in these toy campaigns when the search included the successive-minima weight range.

## 57.4 Exact successive-minima audit

For comparison, exhaustive enumeration of the entire 2^n-word kernel was performed for five fresh random codes at each dimension.

The rank-at-weight profiles were:

### n = 12

- sample 1: 2,4,5,5,5,5,5,5,5,5,5,6
- sample 2: 2,4,5,5,5,5,5,5,5,6,6,6
- sample 3: 3,4,4,4,5,5,5,5,5,5,5,5
- sample 4: 4,4,5,5,5,5,5,5,5,5,5,6
- sample 5: 3,4,4,4,5,5,5,5,5,6,6,6

### n = 16

- sample 1: 5,5,6,6,6,6,6,6,6,6,6,6,7,7,7,7
- sample 2: 5,6,6,6,6,6,6,6,6,6,6,6,6,6,7,7
- sample 3: 4,5,5,5,5,5,6,6,6,6,6,6,6,7,7,7
- sample 4: 5,5,5,5,5,6,6,6,6,6,6,6,6,6,7,7
- sample 5: 4,5,5,6,6,6,6,6,6,6,6,6,6,6,6,7

### n = 20

- sample 1: 6,6,6,6,7,7,7,7,7,7,7,7,7,7,7,7,8,8,8,8
- sample 2: 6,6,6,6,6,6,7,7,7,7,7,7,7,7,7,7,7,7,7,7
- sample 3: 5,6,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,8,8
- sample 4: 5,5,6,6,6,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7
- sample 5: 5,6,6,6,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,8

Each list gives the minimum weight at which rank 1,2,...,n is attained.

## 57.5 Interpretation

**Finding 1 — low-weight words can form a basis quickly at toy scale.**

Repeated Stern search did not stall at a tiny low-rank subspace. When the searched weight range covered the exact successive-minima range, all 10/10 toy campaigns reached full rank.

**Finding 2 — multiplicity creates both opportunity and redundancy.**

The attack often finds many low-weight words per successful round, but a substantial fraction are dependent. Therefore the correct quantity is not simply the number of low-weight words; it is the rank-growth rate of the discovered set.

**Finding 3 — the relevant attack cost is a basis-recovery cost.**

The earlier 2^60.445 multiplicity-adjusted figure only concerns a first low-weight-word screen. This experiment shows that an attacker may need a sequence of searches across weights, and that the cost to reach rank r is a distinct quantity.

**Finding 4 — the result is still far from a target-scale break.**

Nothing here establishes that a [640,320] instance can be attacked with a comparable exponent. The toy dimensions are tiny, the search schedules use experimental knowledge of the successive-minima range, and the measured cost counts only syndrome-pair tests.

## 57.6 Security consequence

The low-rank structural weakness is now stronger than merely 'low-rank words exist': at toy scale, repeated actual codeword search can recover enough independent low-weight words to span the entire row-space code.

That is a meaningful attack lead, but it is **not yet an inversion attack**.

The remaining critical bridge is:

low-weight basis recovery -> useful specialized MQ/MinRank reduction -> one-step inversion.

Until the middle arrow is demonstrated at meaningful dimensions, the candidate cannot be declared broken. Conversely, this result makes a claim that the low-rank structure is harmless increasingly difficult to defend without a solver-level test.

**No 128-bit end-to-end claim is established.**

## 57.7 Next action

The next experiment should use the recovered low-rank bases directly against the quadratic system:

1. reconstruct the first-layer quadratic pencil from the recovered basis;
2. compare the resulting specialized MinRank instance against the original structural pencil;
3. test Gröbner/XL, SAT/XOR, and rank-decomposition solvers with and without the recovered basis;
4. measure whether basis recovery materially lowers solving cost;
5. only if a solver advantage appears, propagate it into the one-step inversion and endpoint analysis.

**Step 6 remains IN PROGRESS. The candidate (n,ell,k,q)=(320,2,640,4) remains unfrozen.**


# 58. Recovered Low-Rank Basis / MQ Solver-Impact Audit (2026-12-27)

The critical downstream question after Section 57 was whether recovered low-rank structure materially simplifies the first-stage MQ system. A conservative toy proxy was tested using the existing first-stage ANF construction at ell=2 and SymPy GF(2) F5B Groebner computation. Each instance was solved in original equation order and with equations sorted by increasing polar rank.

Five instances were tested at n=4,5,6. Median runtimes were: n=4, 0.00489 s original versus 0.00400 s low-rank ordered (0.82x); n=5, 0.01443 versus 0.01583 s (1.10x); n=6, 0.01944 versus 0.02037 s (1.05x). One n=6 instance timed out in both orderings at 5 s. Individual n=6 results were mixed: 0.236->0.111 s, 0.00866->0.00806 s, 0.01137->0.03213 s, and 0.01944->0.02037 s. Paired runs produced the same basis size and maximum degree.

Interpretation: simply exposing low-rank equations first does not produce a reproducible Groebner advantage. This does NOT prove that a dedicated low-rank/MinRank attack fails; equation ordering is only a weak proxy. The attack chain is now experimentally separated into: low-weight structure exists; low-weight words can be recovered into an independent basis at toy scale; recovered basis materially simplifies MQ inversion — NOT DEMONSTRATED. The third link is the current bottleneck.

The next research action is a direct specialized-pencil experiment: construct the recovered low-rank quadratic pencil, enumerate low-rank coefficient combinations, test dedicated rank-decomposition/MinRank recovery, compare against random symmetric pencils with matched dimensions/rank spectra, and test whether the recovered pencil enables coordinate restriction or variable elimination.

**Step 6 remains IN PROGRESS. The candidate (n,ell,k,q)=(320,2,640,4) remains unfrozen.**


# 59. Direct Variable-Elimination Attack Audit (2026-12-28)

## 59.1 Attack definition

The next attack was made explicit rather than inferred from Groebner equation ordering. For the first-stage Boolean MQ system, construct the union graph G_Q whose vertices are Boolean variables and whose edge (i,j) exists when any equation contains the quadratic monomial x_i*x_j.

If S is a vertex cover of G_Q, fixing the variables in S removes every quadratic monomial among the remaining variables. The complete system is then affine-linear in the remaining variables and can be solved by Gaussian elimination over F_2.

Therefore an exact variable-elimination attack has cost approximately 2^tau * poly(d), where tau is the minimum vertex-cover size of G_Q.

This is a genuine direct elimination algorithm, not an equation-ordering proxy.

## 59.2 Rank-matched control

For each structured instance, a random alternating-quadratic control was generated with the same per-equation polar ranks. Linear terms were random and the constant term was chosen so that z=0 was a planted root.

The experiment is toy-scale only.

## 59.3 Results

Ten independent instances were measured for n=4,...,10, with five additional instances for n=11,12.

| n | structured mean tau | control mean tau | gain | structured mean edges | control mean edges |
|---:|---:|---:|---:|---:|---:|
| 4 | 2.1 | 2.2 | 0.1 | 4.1 | 5.1 |
| 5 | 2.6 | 3.5 | 0.9 | 6.1 | 9.5 |
| 6 | 3.8 | 4.6 | 0.8 | 10.8 | 14.4 |
| 7 | 5.0 | 5.5 | 0.5 | 18.3 | 20.4 |
| 8 | 5.9 | 6.9 | 1.0 | 24.5 | 27.9 |
| 9 | 7.0 | 7.8 | 0.8 | 32.2 | 35.8 |
| 10 | 7.9 | 9.0 | 1.1 | 41.5 | 45.0 |
| 11 | 9.4 | 9.8 | 0.4 | 53.2 | 54.8 |
| 12 | 10.2 | 11.0 | 0.8 | 63.2 | 66.0 |

The structured system consistently has a somewhat smaller quadratic-support graph and therefore a somewhat smaller exact vertex-cover elimination exponent. At n=10 the mean exponent is about 7.9 instead of 9.0, a reduction of about 1.1 bits.

## 59.4 Root-count sanity check

The exact vertex-cover solver was also used to count roots. No reproducible root-multiplicity explosion appeared relative to the planted random controls. The earlier full-equation planted-root audit measured structured versus random means of 1.90 vs 1.87 at n=4, 2.20 vs 1.83 at n=5, 1.70 vs 2.30 at n=6, and 1.83 vs 1.73 at n=7.

Thus the current signal is tied to quadratic-support geometry rather than an obvious excess of preimages.

## 59.5 Interpretation

The result establishes a real direct variable-elimination signal at toy scale: the structured system has a smaller union quadratic graph than the rank-matched random control, and minimum vertex cover gives an exact 2^tau-style elimination algorithm.

The advantage is modest. Across the tested range it is roughly 0.4-1.1 bits in the mean vertex-cover exponent, not an exponential-collapse phenomenon.

This is stronger evidence than the earlier equation-ordering experiment because it measures a concrete attack algorithm.

However, it does NOT establish:

- target-scale security or insecurity;
- asymptotic behavior at d=320;
- sublinear growth of tau;
- polynomial-time inversion;
- a quantum speedup;
- a 128-bit security level.

## 59.6 New attack metric

The correct object to track is now

`tau(G_Q)` = minimum vertex-cover size of the union quadratic-interaction graph.

The previous common-radical experiment asked whether several low-rank forms jointly leave a large radical. That was nearly negative. The vertex-cover experiment asks whether a small set of variables hits every quadratic interaction. The current data says there is a small finite-size advantage, but not a demonstrated asymptotic weakness.

## 59.7 Next experiment

The next step is stronger than vertex cover: measure treewidth/pathwidth-style elimination width and fill-in using exact minimum-degree and min-fill orderings at toy dimensions, compare structured and rank-matched controls, and then execute actual symbolic quadratic elimination using the resulting ordering.

If induced width remains close to d, the current variable-elimination lead is likely a finite-size artifact. If it remains materially below the controls and scales favorably, this becomes a serious attack path.

**Step 6 remains IN PROGRESS. The candidate (n,ell,k,q)=(320,2,640,4) remains unfrozen. No security level is claimed.**


# 60. Treewidth / Induced-Width and Stronger Attack Audit (2026-12-28)

## 60.1 Main result

The direct variable-elimination attack does not scale favorably. The stronger reason is that the union quadratic-support graph becomes essentially complete at target-relevant dimensions.

For H=A0 in F2^(n x 2n) and V a basis of ker(H), the first-stage polar matrices are P_i = V^T diag(H_i) V. Their union quadratic graph has edge (a,b) iff some row of V contains both coordinates a,b, equivalently iff the integer Gram support of V^T V contains (a,b).

For dense random V, a fixed pair is absent with probability approximately (3/4)^n, so the expected number of missing edges is C(n,2)(3/4)^n.

## 60.2 Induced-width scaling

Fresh random full-rank instances gave:

| n | observed union edges | induced width |
|---:|---:|---:|
| 16 | 119-120 of 120 | 14-15 |
| 32 | 494-496 of 496 | 30-31 |
| 64 | 2016 of 2016 | 63 |
| 128 | 8128 of 8128 | 127 |
| 160 | 12720 of 12720 | 159 |
| 240 | 28680 of 28680 | 239 |
| 320 | 51040 of 51040 | 319 |

At n=64 and above the sampled graphs were complete. Since K_n has exact treewidth n-1, there is no variable ordering that reduces the quadratic elimination width once the graph is complete.

Expected missing-edge counts under the dense-random support model are approximately 1.20 at n=16, 0.0498 at n=32, 2.0e-5 at n=64, 8.3e-13 at n=128, and 5.3e-36 at n=320.

Thus K_320 is overwhelmingly expected under the random-code support model, rather than a sampling accident.

For K_320, both minimum vertex cover and exact treewidth are 319. Ordinary quadratic-support variable elimination therefore requires essentially 2^319 branches.

## 60.3 Toy min-fill comparison

At n=8,10,12, min-fill and minimum-degree gave the same maximum induced widths on the tested systems. Mean maximum widths were:

| n | structured | rank-matched random |
|---:|---:|---:|
| 8 | 5.4 | 6.8 |
| 10 | 8.2 | 9.0 |
| 12 | 10.2 | 10.9 |

Mean sums of elimination widths were 24.6 vs 27.65 at n=8, 42.3 vs 45.0 at n=10, and 63.15 vs 66.0 at n=12. The advantage shrinks rather than grows.

## 60.4 Stronger degree-3 XL/Macaulay screen

A degree-3 XL/Macaulay linearization was also tested: each quadratic equation and each variable-times-equation multiple was represented as a linear equation in Boolean monomials through degree 3. Twenty independent instances were tested at n=5,...,10 against rank-matched random alternating-quadratic controls.

Mean linearization ranks:

| n | structured | control | control-structured |
|---:|---:|---:|---:|
| 5 | 21.6 | 23.85 | 2.25 |
| 6 | 36.15 | 39.55 | 3.40 |
| 7 | 53.95 | 55.90 | 1.95 |
| 8 | 71.35 | 72.00 | 0.65 |
| 9 | 89.65 | 90.00 | 0.35 |
| 10 | 109.90 | 110.00 | 0.10 |

The difference disappears with dimension. This gives no evidence of a persistent degree-3 XL advantage.

## 60.5 Attack triage

Deprioritize ordinary quadratic-support variable elimination, treewidth-based sparse elimination, simple equation ordering by polar rank, naive common-radical elimination, and the assumption that low rank automatically creates excess preimages.

Prioritize:

1. target-relevant Dumer/MMT/BJMM-style ISD cost analysis for recovering independent low-weight words;
2. dedicated coefficient-space MinRank/rank-decomposition attack;
3. degree-4/5 Macaulay rank-growth experiments;
4. hybrid low-rank-normal-form plus partial elimination;
5. quantum acceleration only after a classical attack cost is established.

## 60.6 Security interpretation

Structural anomaly is established: the quadratic pencil has an unusual low-rank spectrum and low-weight codewords may be recoverable. Inversion weakness is not established: direct variable elimination collapses at target dimensions and degree-3 XL shows no persistent advantage.

**Step 6 remains IN PROGRESS. Candidate (n,ell,k,q)=(320,2,640,4) remains UNFROZEN. No 128-bit claim is established.**


# 61. Target-Scale ISD / Low-Weight-Basis Cost Audit (2026-12-28)

## 61.1 Purpose and model

Section 60 eliminated ordinary quadratic-support elimination as a plausible target-scale shortcut. The next attack path is:

low-weight codeword discovery -> independent low-rank basis recovery -> specialized MinRank/MQ attack.

Target screen: [640,320], W=75. Under the random-code model,

log2 E[A_75] = log2(C(640,75)) - 320 = 9.23021675,

so E[A_75] = 600.5817 expected weight-75 row-space words.

The zero-syndrome setting is a low-weight-codeword search. The multiplicity adjustment used here treats the expected 600 words as approximately Poisson/independent at the information-set level. This is a first-order random-code heuristic, not a target security estimate.

## 61.2 Generic ISD results

The concrete Prange/Stern/MMT/BJMM formulas were optimized at N=640,K=320,W=75. The literature basis is the concrete ISD survey of Biasse et al.; it explicitly warns that dense-error asymptotic gains should not simply be applied to sparse-error cryptographic parameters.

### Prange

Fixed-support:
- classical: 2^82.1002;
- quantum Grover screen: 2^41.0501.

After first-order multiplicity adjustment by 600.5817:
- classical any-word screen: 2^72.8699;
- quantum any-word screen: 2^36.4350.

Explicit information-set invertibility probability contributes about 1.7919 classical bits, or 0.8960 quantum bits, if singular draws are counted.

### Stern

Full concrete windowed Stern optimization found:
- ell=25;
- p=8.

Results:
- fixed-support classical: 2^78.4959;
- multiplicity-adjusted classical: 2^69.2657;
- fixed-support quantum: 2^43.3915;
- multiplicity-adjusted quantum: 2^38.7764.

Including the constant invertibility correction gives approximately 2^71.06 classical and 2^39.67 quantum.

This corrects the interpretation of Section 55: the earlier ~2^69.675 value was a fixed-support probability/list-size proxy, not a complete Stern total-cost estimate.

### MMT

The simplified two-level MMT optimizer does not beat Prange/Stern at W=75. The global minimum degenerates to p=0/Prange at 2^72.8699 after multiplicity adjustment. The best nonzero-p point found was ell=14,p=2 at about 2^80.68 classical in the same first-order model.

### BJMM

The simplified two-level BJMM screen also does not beat Prange/Stern. The best non-degenerate point found was approximately ell=0,p=4,epsilon=1 at about 2^86.15 classical after multiplicity adjustment.

These MMT/BJMM numbers are only the stated two-level formulas; they do not rule out more elaborate tree-depth, nearest-neighbor, or concrete implementation variants.

## 61.3 Security interpretation

The immediate conclusion is not that the candidate has 69- or 72-bit security. These are generic random-code attack screens under a multiplicity heuristic. They omit target-specific structure, rank-accumulation effects, memory constraints, implementation constants, dependencies among low-weight words, and the cost of converting recovered words into an actual inversion attack.

The real unresolved quantity is the cost to obtain an independent low-rank basis. Section 57 showed full-rank recovery at toy scale when the search schedule covered the successive-minima range, but no target-scale rank-accumulation result exists.

A deliberately optimistic uniform-vector sanity model would need about 321.6 discovered vectors to span a 320-dimensional space, but this is not a target attack estimate because the low-weight subset need not be uniformly distributed and one ISD round can return multiple candidates.

## 61.4 Next attack

The next experiment is therefore a combined ISD + basis-recovery + coefficient-space MinRank audit:

1. run optimized low-weight search while maintaining an incremental basis;
2. measure cost to ranks 1,2,4,8,...,320;
3. reconstruct the recovered polar pencil;
4. solve coefficient-space MinRank/rank-decomposition;
5. compare with matched random symmetric pencils;
6. test low-rank normal forms and hybrid elimination;
7. only if a solver-level reduction appears, propagate it to one-step inversion.

**Step 6 remains IN PROGRESS. Candidate (320,2,640,4) remains UNFROZEN. No 128-bit claim is established.**


## 62. MinRank equivalence / rank-decomposition audit (2026-12-28)

A dedicated MinRank audit was completed. For the structured first-stage pencil
\[
P_s=V^T\operatorname{diag}(H^Ts)V,
\]
coefficient-space MinRank is algebraically tied to the low-weight/structured codeword problem because the exact rank identity is
\[
\operatorname{rank}(P_s)=w-\gamma-\delta.
\]

At target parameters [640,320], the random-code model predicts about 600.58 weight-75 words, but these occupy only about
\[
600.58/2^{320}\approx2^{-310.77}
\]
of coefficient space. Thus uniform coefficient sampling is useless; MinRank is not an independent easy escape from ISD.

Toy coefficient-space enumeration with deliberately recovered low-weight bases confirms that the structured pencil has a heavier low-rank spectrum than rank-matched random controls, but this advantage is measured after the hard low-weight-basis discovery step.

The coefficient-to-polar map showed no persistent large kernel for n>=10 in the tested random full-rank instances. The planted-root audit likewise showed no reproducible excess solution multiplicity.

Conclusion: structural MinRank weakness is supported, but no independent target-scale inversion shortcut has been found. The next serious attack is hybrid low-rank-normal-form + partial elimination, followed by degree-4/5 Macaulay rank-growth.

**Step 6 remains IN PROGRESS. Candidate (n,ell,k,q)=(320,2,640,4) remains UNFROZEN. No 128-bit claim is established.**


# 63. Hybrid Low-Rank Normal Form + Partial Elimination Audit (2026-12-28)

The next attack after the MinRank audit tested whether a small recovered set of low-rank first-stage quadratic forms can be used in a joint-radical normal form to eliminate variables without increasing quadratic degree.

The experiment uses the exact structured polar pencil from Sections 47 and 52,

P_s = V^T diag(H^T s) V,

with independent uniform affine coefficients, matching the documented Section 47 affine distribution conditional on a nonzero low-bit target. Rank-matched random alternating quadratic controls were used.

For t=4 recovered low-rank forms, the structured system showed a finite-size joint-radical elimination advantage:

| d | structured eliminated | control eliminated | structured remaining vars | control remaining vars | degree-4 columns structured/control | log2(control/structured) |
|---:|---:|---:|---:|---:|---:|---:|
| 8 | 2.0 | 1.6 | 6.0 | 6.4 | 65.6 / 85.2 | 0.38 |
| 10 | 2.6 | 2.0 | 7.4 | 8.0 | 129.7 / 168.8 | 0.38 |
| 12 | 3.4 | 2.6 | 8.6 | 9.4 | 234.5 / 342.2 | 0.55 |
| 14 | 3.2 | 1.8 | 10.8 | 12.2 | 538.0 / 908.7 | 0.76 |
| 16 | 3.0 | 0.83 | 13.0 | 15.17 | 1119.3 / 2054.7 | 0.88 |
| 18 | 3.5 | 2.17 | 14.5 | 15.83 | 1723.7 / 2441.2 | 0.50 |

For t=8, the advantage largely disappeared because the joint radical was already near zero. The degree-4 column-space log2 advantage was only 0.06, 0.21, 0.23, 0.13, 0.06, and 0.15 bits for d=8,10,12,14,16,18 respectively.

A smaller degree-5 check at d=8,10,12 with t=4 was mixed: the log2 column-space differences were -0.13, 0.50, and 0.00 bits.

Interpretation:

- The joint-radical elimination mechanism is algebraically valid and does not increase quadratic degree.
- A real finite-size structured signal exists beyond marginal polar-rank matching.
- The degree-4 advantage is small and unstable, and degree-5 does not reproduce it persistently.
- The experiment starts after low-weight-form recovery and therefore does not reduce the target-scale ISD/basis-recovery bottleneck.
- This is not an inversion break and cannot be converted into a security exponent.

**Step 6 remains IN PROGRESS. Candidate (n,ell,k,q)=(320,2,640,4) remains UNFROZEN. No 128-bit claim is established.**

The reproducibility artifacts are in:
03_Direction 1-State Dependent Hypergraph Rewriting/step6_hybrid_low_rank_partial_elimination_current_batch_2026-12-28/


# 64. Target-Scale Low-Weight-Basis Recovery Cost Audit (2026-12-28)

The next question was whether obtaining several independent low-weight forms materially costs more than obtaining one. Under the existing random [640,320] code model:

- Expected exact weight-75 row-space words: 600.5817; log2 = 9.23021675.
- Simplified Stern optimum remains ell=25, p=8.
- Multiplicity-adjusted any-word classical screen: 2^69.2657.
- Multiplicity-adjusted quantum screen: 2^38.7764.
- Information-set rejection adds about 1.7919 classical bits and 0.8960 quantum bits.

Assuming discovered weight-75 words behave like random vectors in the 320-dimensional row space, after rank r the next word is independent with probability 1-2^(r-320). Expected discovery multipliers are essentially t for small t:

| independent words | expected discoveries | classical exponent | quantum screen exponent |
|---:|---:|---:|---:|
| 1 | 1.0000 | 71.06 | 39.67 |
| 2 | 2.0000 | 72.06 | 40.67 |
| 4 | 4.0000 | 73.06 | 41.67 |
| 8 | 8.0000 | 74.06 | 42.67 |
| 16 | 16.0000 | 75.06 | 43.67 |
| 32 | 32.0000 | 76.06 | 44.67 |
| 64 | 64.0000 | 77.06 | 45.67 |
| 128 | 128.0000 | 78.06 | 46.67 |
| 256 | 256.0000 | 79.06 | 47.67 |
| 320 | 321.6067 | 79.39 | 48.00 |

A random-vector union bound gives failure probability below 2^-280 for 600 vectors to span F2^320. This is only a random-code model statement, not a target-scale fact about the actual structured row space.

Interpretation:

- [Likely] Four independent low-weight forms do not cost much more than one successful discovery under the stated heuristic: about two additional bits.
- [Likely] Therefore, if the four-form hybrid solver advantage scaled to target dimensions, low-weight recovery would not automatically kill the attack.
- [Certain] No target-scale inversion algorithm has been demonstrated.
- [Certain] These exponents are exploratory attack screens, not security levels and not complete best-known ISD estimates.

Step 6 remains IN PROGRESS. Candidate (320,2,640,4) remains UNFROZEN. The decisive next test is whether the four-form joint-radical/Macaulay signal persists with increasing d and non-cherry-picked low-weight bases.

Reproducibility artifacts:
03_Direction 1-State Dependent Hypergraph Rewriting/step6_lowweight_basis_cost_current_batch_2026-12-28/

# 65. Randomized Low-Weight-Basis Hybrid Audit and Section 63 Correction (2026-12-28)

Section 63's algebraic joint-radical observation remains valid, but its solver-impact implementation was incomplete: it retained only the U-U quadratic block for remaining equations rather than fully substituting eliminated radical variables. Therefore the Section 63 degree-4/5 solver-impact numbers are withdrawn as solver evidence.

A corrected experiment was run with:
- four independent low-weight forms selected by random permutation among all nonzero codewords of weight <= max(4,floor(d/2)), avoiding selection of the globally lowest-weight four;
- full adapted basis x=Uu+Rv;
- actual affine substitution of pivot radical variables into every remaining quadratic equation over F2;
- degree-4 and degree-5 Macaulay linearization;
- rank-matched alternating quadratic controls.

Toy results:

| d | reps | structured eliminated | control eliminated | structured vars | control vars | D4 rank structured/control | D5 rank structured/control |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 | 6 | 2.50 | 1.17 | 5.50 | 6.83 | 45.3 / 86.2 | 51.2 / 109.3 |
| 10 | 6 | 1.00 | 0.00 | 9.00 | 10.00 | 239.7 / 315.0 | 402.7 / 624.3 |
| 12 | 6 | 1.17 | 0.17 | 10.83 | 11.83 | 474.0 / 580.0 | 979.3 / 1478.0 |
| 14 | 5 | 0.80 | 0.00 | 13.20 | 14.00 | 895.2 / 1005.0 | 2647.2 / 3458.6 |
| 16 | 4 | 1.00 | 0.00 | 15.00 | 16.00 | 1380.0 / 1566.0 | 5172.0 / 6870.0 |
| 18 | 3 | 0.33 | 0.00 | 17.67 | 18.00 | 2219.0 / 2303.0 | 11020.3 / 11837.0 |

Monomial-column counts:

| d | D4 structured/control | D5 structured/control |
|---:|---:|---:|
| 8 | 48.5 / 95.7 | 54.3 / 117.5 |
| 10 | 268.3 / 386.0 | 413.0 / 638.0 |
| 12 | 542.0 / 755.3 | 989.0 / 1492.3 |
| 14 | 1184.4 / 1471.0 | 2658.4 / 3473.0 |
| 16 | 1994.0 / 2517.0 | 5179.0 / 6885.0 |
| 18 | 3770.0 / 4048.0 | 11544.7 / 12616.0 |

Interpretation:
- [Certain] Section 63 solver-impact numbers are superseded.
- [Certain] Corrected randomized low-weight bases still produce more radical elimination than rank-matched controls at tested dimensions.
- [Likely] Actual substitution preserves a finite-size structured solver signal, with lower D4/D5 Macaulay ranks.
- [Likely] The signal weakens strongly with dimension; eliminated variables are a small fraction of d by d=18.
- [Certain] A d=20 exact Macaulay-rank attempt timed out and is not evidence.

The hybrid route remains a finite-size structural signal, not a demonstrated scalable inversion path. Priority returns to target-scale independent low-weight-basis recovery, advanced ISD/list reuse, and asymptotic behavior of the four-form radical dimension.

Step 6 remains IN PROGRESS. Candidate (320,2,640,4) remains UNFROZEN. No 128-bit security claim is established.

Reproducibility artifacts:
03_Direction 1-State Dependent Hypergraph Rewriting/step6_hybrid_randomized_basis_corrected_current_batch_2026-12-28/
