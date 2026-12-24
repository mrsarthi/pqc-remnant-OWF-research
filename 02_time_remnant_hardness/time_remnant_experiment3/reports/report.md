# Time-Remnant Experiment 3 — Realistic Key-Binding Audit

**Status:** Completed controlled experiment  
**Purpose:** Test whether public-key matching identifies the genuine particle when candidate histories are known, and whether it bypasses history search when they are hidden.  
**Control:** Ed25519 public-key derivation from 32-byte seeds.  
**Important:** Ed25519 is a classical control, not a proposed time-remnant primitive and not post-quantum secure.

## Executive verdict

The experiment separates two attack situations:

1. **Candidate histories are available:** public-key matching immediately identifies the genuine member of the candidate list using ordinary candidate checks. The cost is linear in the number of supplied candidates, at most `K` public-key derivations.
2. **Candidate histories are not available:** the public key does not directly reveal the history in this experiment. The attacker must generate candidate histories, derive their public keys and compare. The observed search cost is governed by the number of histories consistent with the public signal. A public signal that leaks `l` bits reduces an `n`-bit search to `2^(n-l)` candidates.

Therefore, the earlier public-key concern needs precise wording: **public-key verification does not magically reveal an unknown history; it gives the attacker a cheap and exact test for each proposed history.** If the candidate histories are already enumerable or supplied, this test identifies the genuine one. If not, the history-recovery problem remains.

No new hardness property was discovered. This experiment does not test the full original particle dynamics.

---

## Experimental setup

A history is encoded as an integer and placed in a 32-byte Ed25519 seed. The candidate public key is derived using the `cryptography` library's Ed25519 implementation. The genuine candidate's derived public key is the registered public key.

The attacker can derive a public key from any guessed seed and compare it with the registered key. This is the intended public-key candidate-checking interface.

### Test A — supplied candidate histories

The attacker receives a list of `K` distinct 128-bit candidate histories and the registered public key. One candidate is the genuine history; its index is selected uniformly. The attacker derives each candidate public key until one matches.

| Candidate count K | Genuine index (0-based) | Public-key derivations observed | Expected derivations for uniform order |
|---:|---:|---:|---:|
| 16 | 6 | 7 | 8.5 |
| 64 | 4 | 5 | 32.5 |
| 256 | 247 | 248 | 128.5 |
| 1,024 | 379 | 380 | 512.5 |

All four trials recovered the genuine candidate. The observed check counts vary because there was one sampled candidate ordering per K; they are not stable timing estimates. In a uniformly random order the expected number of checks is `(K+1)/2`, with worst case `K`.

**Interpretation:** if the fake/genuine histories are explicitly available to the attacker, deceptive signals do not hide which candidate corresponds to the registered public key. This does not mean the attacker can recover an arbitrary unknown 256-bit Ed25519 seed efficiently; the attack is only as easy as obtaining and checking the candidate list.

### Test B — hidden history, prefix signal

The attacker does not receive the history. Instead, the public signal reveals the `l` most-significant bits of an `n`-bit history. The attacker enumerates the histories consistent with that prefix, derives a public key for each and stops at the registered-key match.

For a signal leaking `l` bits, the remaining candidate space is exactly `2^(n-l)`.

| History bits n | Signal bits leaked l | Candidate histories consistent with signal | Checks observed | Time (seconds) |
|---:|---:|---:|---:|---:|
| 8 | 0 | 256 | 163 | 0.0059 |
| 8 | 2 | 64 | 7 | 0.0002 |
| 8 | 4 | 16 | 6 | 0.0002 |
| 8 | 6 | 4 | 2 | 0.0001 |
| 8 | 8 | 1 | 1 | <0.0001 |
| 12 | 0 | 4,096 | 231 | 0.0488 |
| 12 | 3 | 512 | 330 | 0.0112 |
| 12 | 6 | 64 | 39 | 0.0013 |
| 12 | 9 | 8 | 6 | 0.0003 |
| 12 | 12 | 1 | 1 | <0.0001 |
| 16 | 0 | 65,536 | 64,351 | 3.6216 |
| 16 | 4 | 4,096 | 3,994 | 0.1504 |
| 16 | 8 | 256 | 162 | 0.0059 |
| 16 | 12 | 16 | 15 | 0.0005 |
| 16 | 16 | 1 | 1 | <0.0001 |
| 18 | 0 | 262,144 | 227,070 | 8.2084 |
| 18 | 4 | 16,384 | 9,871 | 0.3714 |
| 18 | 9 | 512 | 256 | 0.0094 |
| 18 | 13 | 32 | 3 | 0.0001 |
| 18 | 18 | 1 | 1 | <0.0001 |
| 20 | 0 | 1,048,576 | 68,812 | 2.6460 |
| 20 | 5 | 32,768 | 2,904 | 0.1061 |
| 20 | 10 | 1,024 | 939 | 0.0345 |
| 20 | 15 | 32 | 27 | 0.0008 |
| 20 | 20 | 1 | 1 | <0.0001 |

The measurements are single seeded trials per `(n,l)` pair, so timing/check-count variation is expected from the randomly selected target's position in the enumeration order. The exact search-space size is the more important result.

**Interpretation:** the public key provides an exact equality test for each candidate. It does not bypass search when the history is unknown. A leaking public signal can reduce the search space directly. This prefix signal is only a controlled leakage model, not an output generated by the original remnant rules.

### Test C — precomputation

For a 16-bit history domain, the experiment precomputed the Ed25519 public key for all 65,536 possible histories.

- Table-build public-key derivations: 65,536
- Table-build time: 2.635 seconds
- Per-challenge lookup: approximately 0.000020 seconds
- Recovered history: correct

**Interpretation:** a lookup table can make subsequent challenges cheap if the domain and derivation are reused, but the initial exhaustive precomputation still costs `2^n` key derivations and stores a table of that size. This is amortization, not a shortcut that removes the search cost.

### Test D — repeated executions and accumulated leakage

A stable 128-bit history was split into four disjoint 32-bit chunks. Each of four sessions revealed one new chunk. After four sessions the attacker reconstructed the complete history and confirmed it against the registered public key.

A separate control generated a fresh independent 128-bit history and public key for each of four sessions. The histories and public keys were distinct; by construction, prior histories do not reveal the later independent history.

**Interpretation:** freshening fake destinations alone is not sufficient if a stable genuine history leaks different portions across executions. Conversely, fully independent histories/keys do not accumulate into one secret in this simplified model. The actual remnant signal-generation rule must be tested for cross-session leakage.

---

## Answers to the central questions

### 1. Does the public key make the genuine candidate identifiable only after its history is found?

In the hidden-history experiment, yes: the attacker must first generate a candidate history/seed. Once the candidate seed is known, checking it against the registered public key is straightforward.

If the complete candidate-history list is already supplied, the genuine member is identifiable by checking the list. No separate signal classifier is needed.

### 2. Can the attacker find the history faster than exhaustive search?

No faster-than-enumeration attack was implemented or demonstrated in this experiment. The hidden-history attack is direct enumeration over all histories compatible with the public prefix signal. This is a baseline, not a proof that no faster attack exists.

### 3. Does deception reduce or increase search cost?

If deception supplies a finite list of candidate histories, it creates an `O(K)` candidate-checking task. If histories are not disclosed, deception does not by itself make the history space harder or easier; the cost depends on the number and structure of histories consistent with the public information. A fake signal is not a security barrier if the attacker can derive candidate keys from all candidates and compare them with the registered key.

### 4. Does the construction offer anything beyond ordinary public-key candidate search?

Not yet demonstrated. This experiment only confirms how a real public-key interface behaves when connected to candidate histories. It does not show that remnant branching contributes hardness.

### 5. Is there a useful unexplored property left?

Potentially, but it must be a property of the actual history-to-output map: public signals must leave a large and structurally difficult candidate set, while honest generation and verification remain efficient. The original dynamics must be instrumented to determine whether they leak history, collapse histories or permit algebraic/MITM recovery.

---

## Final verdict

**The public-key candidate-checking attack is real but conditional.** If the attacker already has candidate histories, the registered public key identifies the genuine candidate with ordinary candidate enumeration. If the histories are hidden, the public key only verifies proposed histories; it does not automatically recover them.

The next meaningful experiment is not another synthetic key interface. It is to connect this exact Ed25519 control to a formally specified remnant history-to-signal function and measure how many histories remain consistent with the real public output, then attack that map with exhaustive search, reverse traversal, MITM, algebraic solving and repeated-execution analysis.

## Limitations

- The experiment is not integrated with the original single-origin, branching/interacting/pruning particle dynamics.
- The hidden history sizes are at most 20 bits for direct exhaustive measurements. This does not test full 256-bit key-seed search.
- The supplied-candidate test uses 128-bit candidate histories; the attacker is explicitly given the candidate list.
- The public signal is a prefix-leakage control, not the original model's signal.
- Ed25519 is a classical scheme, not post-quantum secure. Its public-key derivation is used only as a realistic candidate-key interface.
- No cryptographic security claim or new hardness assumption is established.
