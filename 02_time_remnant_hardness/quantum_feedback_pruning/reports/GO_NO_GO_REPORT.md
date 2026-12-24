# GO / NO-GO report

## Verdict

**NO-GO as a cryptographic hardness construction. GO as a dynamical-systems model worth preserving.**

The experiment successfully combined quantum-walk branching, interference, environment-record branches, valid measurement-based selection, measurement-conditioned feedback, and a two-walker interaction. These mechanisms changed the resulting distributions and created entanglement. However, the tested system did not create a difficult inverse problem. Small instances were exhaustively searchable, many initial states could produce the same final output, and the basic walk/interaction dynamics were exactly reversible when the full state was available.

## 1. What was implemented

The script ran **81 recorded configurations**, including mask/measurement/retention sweeps, feedback and coupling ablations, final-only selection, and toy size/stage sweeps.

### Single walker

A coined discrete-time quantum walk on a cycle with a Hadamard coin. The number of coin histories is \(2^T\), while the final walker state has dimension \(2L\).

### Two walkers

Two coined walks with a contact-phase unitary \(D_\chi\) applied when the walkers occupy the same position. This couples the walkers and can entangle them.

### Repeated selection and feedback

At each stage, the walkers evolve, a public four-outcome diagonal measurement instrument is applied, and selected outcomes continue. A surviving outcome selects a coin rotation for the next stage. Rejected outcomes are put in a terminal failure sink. The POVM is valid: the Kraus operators satisfy completeness, and total probability is conserved to numerical precision.

### Selection-mask controls

All masks were balanced to equal bucket cardinalities. The three main controls were a static position mask, a seeded shuffled-balanced mask, and a balanced ranking of finite-precision logistic-map scores. A separable two-walker score was also compared against a joint score.

## 2. Mathematical validation

| Check | Result |
|---|---:|
| Path enumeration vs direct state-vector amplitudes | Maximum error \(2.22\times10^{-16}\) across 27 tests |
| Single-walker unitarity spectral error | \(2.44\times10^{-16}\) maximum |
| Single-walker 13-step reverse fidelity | \(0.9999999999999942\) minimum |
| Two-walker 9-step reverse fidelity | \(0.9999999999999933\) minimum |
| Measurement completeness error | \(1.11\times10^{-16}\) maximum |
| Total probability-mass conservation error | \(2.67\times10^{-15}\) maximum |

These checks validate the implementation of the chosen finite models; they do not establish cryptographic security.

## 3. Exponentially many histories do not imply an expensive computation

For one walker, there are \(2^T\) direction/coin histories. At 40 steps this is

\[
2^{40}=1,099,511,627,776
\]

possible histories. Yet the walker's state vector still has only 16 complex amplitudes when \(L=8\), and the tested 40-step result had only 8 nonzero endpoint basis states.

The direct state-vector update aggregates amplitudes at each step. The attacker does not need to enumerate every history. In the saved 40-step run, the state vector had 16 complex entries, only 8 endpoint basis states were nonzero, and the norm remained 1 to floating-point precision.

The path-sum and state-vector calculations matched to floating-point precision. Once different histories reconverge on the same endpoint, their amplitudes interfere. In the path-tagged/decohered control, those history records remain orthogonal and probabilities are added instead; the resulting distribution differs from the coherent walk (maximum observed total-variation distance 0.46875 in the 1–9 step validation set).

## 4. History records and tensor-network compression

A separate explicit history-register state recorded every coin outcome. Its number of orthogonal history records grew exponentially:

| Steps | Orthogonal histories | Exact maximum temporal MPS bond rank |
|---:|---:|---:|
| 4 | 16 | 8 |
| 8 | 256 | 8 |
| 12 | 4,096 | 8 |
| 16 | 65,536 | 8 |

For 16 steps, the dense history-plus-walker tensor has 1,048,576 complex amplitudes. The measured temporal cut ranks still stayed at 8. A rough MPS parameter upper bound using that rank is 2,176 complex entries (about 482 times fewer parameters than the dense tensor count). This shows that this particular history-amplitude structure has a compact tensor-network representation despite its large path count.

This is a model-specific result, not a claim that all quantum branching networks are compressible.

## 5. Collective interaction really does create entanglement

For two walkers on a four-position cycle after six coherent steps:

| Contact phase \(\chi\) | Mean entanglement entropy | Maximum Schmidt rank |
|---:|---:|---:|
| 0 | 0 bits | 1 |
| \(\pi/8\) | 0.601 bits | 4 |
| \(\pi/4\) | 1.000 bits | 4 |
| \(\pi/2\) | 0 bits | 1 |
| \(\pi\) | 0 bits | 1 |

The zero values at some phases/step counts are special finite-system revivals/cancellations, not a general theorem. A time/phase sweep shows that entanglement depends strongly on both.

This confirms that the contact interaction is not merely a label: it changes the joint quantum state. But entanglement is not the same as inversion hardness.

## 6. Core repeated-feedback experiment

Core setup: two walkers, \(L=4\), joint Hilbert dimension 64, four stages, four balanced measurement outcomes, two retained outcomes, projective measurement (\(\epsilon=0\)), logistic-ranked public labels, feedback enabled, contact phase \(\chi=\pi/4\).

| Metric | Result |
|---|---:|
| Mean probability of surviving all four stages | 0.0773 |
| Minimum / maximum survival over basis inputs | 0 / 0.2333 |
| Mean expected repeat count among inputs with nonzero survival | 19.57 |
| Mean surviving environment-record branches | 5.66 |
| Maximum surviving record branches | 14 |
| Mean final basis-output support per input | 10.44 |
| Reachable final basis outputs | 49 of 64 |
| Mean valid basis-state preimages per reachable output | 13.63 |
| Maximum valid basis-state preimages for one output | 16 |
| Mean branch Schmidt rank | 1.94 |
| Maximum branch Schmidt rank | 3 |
| Mean branch entanglement entropy | 0.388 bits |

For this exploratory preimage test, an input basis state counts as a valid source of output \(y\) when its conditional output probability exceeds \(10^{-10}\). The attacker only has to enumerate 64 candidate initial basis states. On average, about 13.6 of those candidates can produce a reachable output. This is a clear failure as a toy one-way construction.

The minimum survival probability is zero for some initial basis states. Therefore some starts cannot produce an accepted output under this exact setting. Increasing the number of stages also imposes a postselection/retry cost.

## 7. Ablation results

Output-distribution total-variation distances are averaged over the 64 basis inputs. They tell us whether a mechanism changes the dynamics, not whether it adds security.

| Comparison | Mean total-variation distance |
|---|---:|
| Feedback on vs off | 0.156 |
| Contact interaction \(\chi=\pi/4\) vs no interaction | 0.023 |
| Joint score vs separable score | 0.619 |
| Logistic-ranked mask vs fixed mask | 0.505 |
| Logistic-ranked mask vs shuffled-balanced mask | 0.649 |
| Repeated per-stage selection vs one-shot final selection | 0.691 |

Interpretation:

- Feedback changes the output distribution in a noticeable way.
- The contact interaction makes the state entangled, but its additional effect on the measured final distribution in this particular postselected setup is small (TV 0.023).
- A joint state-dependent selection rule behaves very differently from the separable control.
- Mask arrangement strongly affects which outcomes survive. This is a dynamical effect, not a computational-hardness result.
- Repeated selection is markedly different from selecting only once at the end, but it sharply lowers success probability.

## 8. Fixed / random / logistic masks and weak measurement

For the two-walker, four-step, \(\chi=\pi/4\), feedback-enabled configuration:

| Mask / measurement | Mean survival | Mean surviving records | Mean valid preimages per reachable output |
|---|---:|---:|---:|
| Logistic-ranked, projective | 0.0773 | 5.66 | 13.63 |
| Fixed balanced, projective | 0.0518 | 0.38 | 6.67 |
| Shuffled-balanced, projective | 0.0538 | 5.25 | 13.50 |
| Logistic-ranked, weak \(\epsilon=0.2\) | 0.0698 | 16.00 | 16.00 |
| Logistic-ranked, weak \(\epsilon=0.4\) | 0.0652 | 16.00 | 16.00 |

The fixed mask is a deliberately static position-based selection rule; in this exact setup it is particularly restrictive. Weak measurement produces more recorded outcome branches and makes every tested output basis state reachable from every initial basis state in this finite domain. That increases ambiguity/support, not hardness.

When all four outcomes are retained, success probability is 1 by construction; the measurement record still branches (about 88.94 surviving records on average in the four-stage paired control). Turning feedback on in the all-outcomes case also preserves all probability but changes the conditional branch dynamics.

The logistic score is publicly determined by a fixed-point recurrence and is not a cryptographic primitive. The observed mask differences do not justify saying “chaos provides security.”

## 9. Repeated selection versus final-only selection

For the same two-walker dimensions and interaction settings:

- Four repeated stages: mean survival 0.0773; mean output support 10.44; mean preimage multiplicity 13.63.
- One final selection only: mean survival 0.50; mean output support 1.30; mean preimage multiplicity 2.59.

The two output distributions differ substantially (mean TV 0.691). Repeated selection changes the dynamics, but the resulting inverse problem remains easy in the toy domain. The low success probability also means repeated trials are needed to obtain a surviving output.

## 10. Stage and size scaling

### Stage count at \(L=4\), pair dimension 64

| Stages | Mean survival | Mean surviving record branches | Mean any-preimage count / output | Maximum count |
|---:|---:|---:|---:|---:|
| 1 | 0.5000 | 1.25 | 5.82 | 12 |
| 2 | 0.2600 | 1.94 | 9.86 | 16 |
| 3 | 0.1438 | 3.09 | 12.17 | 16 |
| 4 | 0.0773 | 5.66 | 13.63 | 16 |
| 5 | 0.0426 | 10.44 | 14.04 | 16 |
| 6 | 0.0217 | 15.41 | 13.92 | 16 |

Increasing stages mainly causes postselection success to fall and the number of measurement records to grow. The preimage multiplicity does not keep falling; it levels off around 14 in this small domain.

### Cycle size at three stages

| Cycle positions \(L\) | Candidate initial basis states \((2L)^2\) | Mean survival | Mean any-preimage count / output | Maximum count |
|---:|---:|---:|---:|---:|
| 3 | 36 | 0.0995 | 14.57 | 32 |
| 4 | 64 | 0.1438 | 12.17 | 16 |
| 5 | 100 | 0.1205 | 17.72 | 36 |
| 6 | 144 | 0.1454 | 19.38 | 32 |

The toy preimage counts fluctuate rather than showing a reliable increasing attack-cost trend. The largest input domain tested has only 144 basis states. These sizes are far too small to infer an asymptotic scaling law.

## 11. Strongest attacks / shortcuts found

1. **Exact unitary reversal:** if the attacker receives the complete quantum state and knows the public walk circuit, apply the adjoint circuit. Tested reverse fidelity is essentially 1.
2. **State-vector aggregation:** all \(2^T\) histories are combined into a \(2L\)-dimensional state vector. At 40 steps there are about 1.1 trillion possible path histories, but the simulated walk still has only 16 amplitudes and 8 nonzero endpoints in the tested run.
3. **Tensor-network compression:** the explicit temporal path-record state has exact maximum MPS bond rank 8 through 16 steps.
4. **Exhaustive any-preimage search:** 64 candidate initial basis states are enough to build the complete input/output support table for the core paired construction. Outputs commonly have many valid sources.
5. **Postselection leakage/feasibility issue:** repeated filtering lowers the chance of obtaining an accepted output; it does not create evidence of a hard inverse.

## 12. What was genuinely demonstrated

- Quantum-walk branching from one initial state is mathematically well-defined.
- Distinct histories can be stored in orthogonal environment/path records.
- Path amplitudes interfere, including destructive cancellation.
- A contact-phase interaction can entangle two walkers.
- Valid measurement instruments can implement state-dependent selective survival.
- Classical feed-forward changes later evolution.
- Joint selection and repeated selection materially affect output distributions.
- The complete instrument conserves total probability when rejected outcomes are accounted for.

## 13. What was not demonstrated

- No computational hardness assumption was discovered.
- No asymptotic attack lower bound was shown.
- No one-way function, trapdoor, signature, or KEM was constructed.
- No post-quantum security claim was established.
- No physical quantum hardware was tested.
- The finite-precision logistic score is not a secure source of randomness.
- The test does not establish that all possible branching/measurement/coupling constructions are easy.

## 14. Final recommendation

Preserve this as a successful **dynamical model** of shared-origin paths, interference, records, selective measurement, and feedback.

Do not keep increasing particle counts, stages, feedback rules, or coupling angles in the hope that complexity turns into hardness. The tested model is already efficiently represented and exhaustively attacked at toy sizes.

A worthwhile next step requires a precise inverse problem with a credible mathematical hardness basis. The next theory step should be to formulate what the public output is, what exactly counts as any valid preimage, and which global relation forces the attacker to solve a known or genuinely new hard problem. Only then should this dynamics be considered as a wrapper or ingredient. An LWE/MLWE reduction can be investigated separately, but simply placing LWE inside this construction would not make the wrapper novel.

---

*All numbers in this report were generated by `src/run_experiment.py` in this package. Results are deterministic for the recorded seed. They are toy-model evidence only.*
