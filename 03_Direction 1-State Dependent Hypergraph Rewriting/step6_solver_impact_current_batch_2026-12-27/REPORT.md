# Section 58 — Recovered Low-Rank Basis / MQ Solver-Impact Audit (2026-12-27)

## Question

The previous experiment established that repeated Stern search can recover many independent low-weight codewords at toy scale. The critical next question is whether exposing that low-rank structure actually makes the quadratic inversion system easier to solve.

A weak test would simply say that low-rank equations exist. This audit instead measures a concrete downstream solver proxy: Gröbner basis computation over GF(2), with equations supplied either in original order or reordered so the lowest-polar-rank equations are presented first.

This is intentionally conservative. Reordering equations is weaker than giving a solver a complete specialized low-rank decomposition, so a negative result does not prove that every possible low-rank attack fails.

## 58.1 Construction

Instances use the existing first-stage ANF construction for the candidate with ell=2, so the first-stage Boolean variables have dimension d=n.

For each instance: construct a random full-rank A0 and random mod-4 lift; generate a random target; derive first-stage quadratic equations; compute each equation's polar rank; then run SymPy's GF(2) F5B Gröbner computation twice: original equation order, and increasing polar-rank order. At n=6 a 5-second cutoff was used. Five independent instances were tested for each n=4,5,6.

## 58.2 Observed solver times

| n | median original | median low-rank ordered | ratio |
|---:|---:|---:|---:|
| 4 | 0.00489 s | 0.00400 s | 0.82x |
| 5 | 0.01443 s | 0.01583 s | 1.10x |
| 6* | 0.01944 s | 0.02037 s | 1.05x |

*One of the five n=6 instances timed out in both orderings at the 5-second cutoff and is excluded from the medians.

The individual n=6 non-timeout runs were mixed: 0.236 s -> 0.111 s; 0.00866 -> 0.00806 s; 0.01137 -> 0.03213 s; 0.01944 -> 0.02037 s.

The Gröbner bases had the same number of basis polynomials and the same maximum degree for each paired run. Equation ordering changed runtime in some instances but did not produce a structural reduction in the computed basis.

## 58.3 Interpretation

Finding 1 — low-rank discovery has not yet translated into a solver break. At these dimensions, simply feeding the lowest-rank equations first does not produce a reproducible Gröbner advantage.

Finding 2 — the previous structural weakness remains real. This negative result does not undo the rank-spectrum result or the Stern basis-recovery result. It only breaks the implication low-rank spectrum -> immediate Gröbner speedup.

Finding 3 — equation ordering is only a weak proxy. A stronger attacker could use the recovered codeword basis to explicitly construct a low-rank pencil, perform linear changes of variables, combine equations, or run a dedicated MinRank/rank-decomposition algorithm. None of those stronger attacks has been demonstrated here.

Therefore this experiment is a falsification screen, not a proof of safety.

## 58.4 Current attack chain

The evidence now separates the attack chain into three experimentally distinct links:

1. Low-weight structure exists: established for the random-code model and directly observed in toy instances.
2. Low-weight words can be recovered and accumulated into an independent basis: demonstrated at toy scale by actual Stern searches.
3. Recovered basis materially simplifies MQ inversion: not demonstrated. The first downstream Gröbner proxy is mixed/negative.

The third link is now the bottleneck.

## 58.5 Security consequence

The candidate should not be called broken on the basis of the low-rank weakness alone.

Conversely, it would be premature to call the low-rank weakness harmless. The attacker has a demonstrated method for extracting substantial structured information; the remaining question is whether that information can be converted into a solver-level advantage by a purpose-built rank/MinRank attack rather than naive equation ordering.

No 128-bit security claim is established.

## 58.6 Next action

The next experiment should move away from generic Gröbner ordering and test the stronger algebraic object directly: construct the recovered low-rank quadratic pencil; enumerate its low-rank coefficient combinations; test dedicated rank-decomposition / MinRank recovery; compare against random symmetric quadratic pencils with matched dimensions and rank spectra; and measure whether the recovered pencil permits a coordinate restriction or variable elimination that reduces the number of remaining Boolean degrees of freedom.

Only a reproducible reduction in actual solving work should be promoted to an attack claim.

**Step 6 remains IN PROGRESS. The candidate (n,ell,k,q)=(320,2,640,4) remains unfrozen.**
