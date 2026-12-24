# Stage 9I.1 — Independent Logistic Branching Attack Audit

> **Scope:** This is an independent clean-room reproduction of the assistant's documented Stage 9I v2 model. It is not a run of the user's Windows implementation. The attack depends on independent per-particle evolution; check this precondition against the project code.

## 1. Configuration

- N = 12
- T = 6
- Logistic precision p = 8 bits
- r = 4/1
- Logistic threshold = 1/2
- Decay limit D = 16
- Initial particles = 2
- One-particle input states M = 6,168
- Ordered pair input domain M² = 38,044,224
- Ordered pair input entropy = 25.1812 bits under uniform independent sampling

## 2. Exact model reconstructed

- **logistic_fixed:** `X_next = floor(4*X*(Q-X)/Q), Q=2^p`
- **route_offset:** `(1 + 17*destination + 29*source + 13*edge_id) mod (Q+1)`
- **child_logistic_input:** `(X + route_offset) mod (Q+1)`
- **edge_cost:** `1 + ((3*source + 5*destination + 7*edge_id) mod 5)`
- **decay:** `d_next = d + edge_cost`
- **survival:** `keep iff X_next/Q >= 1/2 and d_next < 16`
- **per_particle_state:** `(vertex, X, accumulated_decay)`
- **per_particle_update:** `Each particle branches along all outgoing graph edges; no cross-particle interaction is applied in this implementation.`

## 3. Key structural observation

In the reproduced implementation, a particle's next state depends only on its own current state and public graph rules. There is no interaction where one particle changes another particle's future. Therefore, for two initial particles s1 and s2, the final population satisfies:

```text
F({s1,s2}) = F1(s1) multiset-union F1(s2)
```

For additive compact observations g, this becomes:

```text
f({s1,s2}) = g(s1) + g(s2)
```

This exposes an exact meet-in-the-middle any-preimage attack. Precompute the per-particle outputs for the M possible single-particle inputs. For a target pair output, scan candidate first components and look up the required complementary second component. For full-population output, subtract the candidate descendant multiset from the target and look up the remainder.

## 4. Independent decomposition validation

- Pair-vs-union checks: 36
- Exact matches: True

## 5. Attack results

Each graph used a precomputed one-particle table and 32 sampled target observations at the larger configuration. An additional exhaustive N=4, p=3, T=4 audit tested every ordered two-particle input and every distinct output. A successful candidate was re-evaluated by the forward model.

| Graph | Output | Successful any-preimage attacks | Mean first components scanned | Mean ordered decompositions | Mean query time (s) | Mean random-guess success | Verified |
|---|---|---:|---:|---:|---:|---:|---|
| mobius | full | 32/32 | 6168 | 39207.22 | 0.028891 | 0.00103057 | True |
| mobius | all_stats | 32/32 | 6168 | 39207.22 | 0.012443 | 0.00103057 | True |
| mobius | count | 32/32 | 6168 | 461144.56 | 0.006139 | 0.0121213 | True |
| simple_cycle | full | 32/32 | 6168 | 928364.75 | 0.013773 | 0.0244023 | True |
| simple_cycle | all_stats | 32/32 | 6168 | 928364.75 | 0.011821 | 0.0244023 | True |
| simple_cycle | count | 32/32 | 6168 | 2538746.81 | 0.005196 | 0.0667315 | True |
| circulant3 | full | 32/32 | 6168 | 9.62 | 0.028595 | 2.52995e-07 | True |
| circulant3 | all_stats | 32/32 | 6168 | 9.62 | 0.013217 | 2.52995e-07 | True |
| circulant3 | count | 32/32 | 6168 | 535391.78 | 0.006364 | 0.0140729 | True |

## 6. Precomputation costs

| Graph | One-particle table entries | Precompute time incl. tracing (s) | Peak traced memory (MB) | Distinct single-particle full signatures |
|---|---:|---:|---:|---:|
| mobius | 6168 | 7.936 | 19.73 | 5143 |
| simple_cycle | 6168 | 1.478 | 5.32 | 2058 |
| circulant3 | 6168 | 7.037 | 18.48 | 5404 |

## 7. Exhaustive small-domain verification

For N=4, p=3, T=4, every one of the 5,184 ordered two-particle inputs was enumerated. For every distinct target output, the meet-in-the-middle attack was run and its computed preimage count was compared with the exhaustive count.

| Graph | Output | Ordered inputs | Distinct outputs | Max preimages | Outputs attacked successfully | Exact preimage counts matched |
|---|---|---:|---:|---:|---:|---:|
| mobius | full | 5184 | 1003 | 144 | 1003/1003 | 1003/1003 |
| mobius | all_stats | 5184 | 1000 | 144 | 1000/1000 | 1000/1000 |
| mobius | count | 5184 | 19 | 630 | 19/19 | 19/19 |
| simple_cycle | full | 5184 | 271 | 900 | 271/271 | 271/271 |
| simple_cycle | all_stats | 5184 | 221 | 900 | 221/221 | 221/221 |
| simple_cycle | count | 5184 | 9 | 1500 | 9/9 | 9/9 |
| circulant3 | full | 5184 | 1409 | 24 | 1409/1409 | 1409/1409 |
| circulant3 | all_stats | 5184 | 1406 | 24 | 1406/1406 | 1406/1406 |
| circulant3 | count | 5184 | 15 | 718 | 15/15 | 15/15 |

## 8. Complexity interpretation

Let M=2N(Q+1) denote the single-particle input domain. The two-particle ordered input space has M² elements (or M(M+1)/2 unordered two-particle multisets, since the dynamics ignore initial ordering). The meet-in-the-middle attack has O(M) table entries and O(M) candidate-complement checks per target after precomputation, ignoring the cost of computing and storing each single-particle descendant signature. This is a square-root reduction relative to enumerating all M² pairs.

However, if M=2^s, then O(M)=O(2^s), which is exponential in the s-bit one-particle input length. Therefore this is not a polynomial-time attack in the security parameter. It is a structural generic attack that reduces the two-component search to one-component scale.

## 9. Logistic predecessor notes

For the real-valued r=4 logistic map, y=4x(1-x) has at most two real preimages in [0,1]: x=(1±sqrt(1-y))/2. The fixed-point integer implementation is a different finite map; its exact indegrees are reported in the JSON. Neither fact alone settles inversion of the full branching process.

## 10. Limitations and applicability

- The independent prototype is a clean-room reproduction of the documented v2 model, not the user's Windows code.
- The experiment uses two initial particles and small/moderate parameters; no cryptographic security conclusion follows.
- The model's per-particle update has no cross-particle interaction. This is the precondition for the meet-in-the-middle factorization.
- The O(M) meet-in-the-middle query cost is exponential in log2(M), not polynomial in input bit length.
- A full-output signature can itself be large; the compact-vector attacks use fixed-dimensional additive statistics.
- The logistic fixed-point map and graph transition rules are public; no hidden randomness or secret parameters are assumed.

## 11. Classification

- **Selective logistic pruning:** demonstrated in the previous independent prototype.
- **Independent-particle separability:** verified for this reconstructed model.
- **Any-preimage attack at tested parameters:** successful via exact meet-in-the-middle lookup.
- **Asymptotic polynomial-time inversion:** not established; O(M) remains exponential in the one-particle input bit length.
- **Cryptographic hardness:** no evidence.
- **Quantum resistance:** not established.

## 12. Required check against the project implementation

Before applying this result to the user's Stage 9I code, inspect whether each particle evolves independently. If the implementation includes genuine pairwise collisions/interactions that alter future states, test whether the final output still decomposes as a multiset union of one-particle descendant outputs. If not, this particular meet-in-the-middle factorization does not directly apply.
