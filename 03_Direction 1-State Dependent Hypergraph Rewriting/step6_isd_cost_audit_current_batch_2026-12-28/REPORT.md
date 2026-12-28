# 61. Target-Scale ISD / Low-Weight-Basis Cost Audit (2026-12-28)

## 61.1 Purpose

Section 60 eliminated ordinary quadratic-support elimination as a plausible target-scale shortcut. The next attack path is the low-weight-codeword route:

low-weight codeword discovery -> independent low-rank basis recovery -> specialized MinRank/MQ attack.

This section performs a target-parameter audit of generic information-set decoding (ISD) families against the random-code model used elsewhere in the project.

The target screen is:

- code length N = 640;
- code dimension K = 320;
- parity-check rank R = 320;
- target low weight W = 75;
- expected number of weight-75 row-space codewords under a random [640,320] code:
  E[A_75] = C(640,75) / 2^320 = 600.5817;
  log2 E[A_75] = 9.23021675.

The zero-syndrome setting matters. We are not solving a fixed nonzero-syndrome decoding instance. We are searching for any nonzero weight-75 codeword. The standard ISD formulas can still be used as a search screen by treating each weight-75 codeword as a potential target and multiplying the fixed-support success probability by the expected multiplicity. This is a random-code/Poisson-style heuristic, not a proof.

## 61.2 Literature basis

The optimized formulas used here are the concrete versions of Prange, Stern, MMT and BJMM presented in the survey by Biasse et al. The survey gives:

- Prange expected trials C(N,W)/C(N-K,W);
- windowed Stern with parameters p and ell;
- MMT and BJMM representation-based list constructions;
- quantum Grover / quantum-walk versions of Stern and BJMM.

The survey also explicitly cautions that the known ISD improvements are primarily asymptotic in the dense-error regime and that for sparse errors the improvements can disappear asymptotically. Our W/N = 75/640 ~= 0.1172 setting therefore requires concrete optimization rather than importing dense-regime exponents.

The zero-syndrome low-weight-codeword reduction is standard: syndrome decoding with zero syndrome is a low-weight-codeword search, excluding the all-zero vector.

## 61.3 Prange baseline

For a fixed weight-W codeword, the Prange success probability per information-set choice is

P_P = C(N-K,W) / C(N,W).

For N=640, K=320, W=75:

log2(1/P_P) = 82.10015356.

Under the random-code multiplicity model, the expected number of weight-75 words is 2^9.23021675. If occurrences are treated as approximately independent/Poisson at the information-set level, the expected first-order multiplicity gain is 9.2302 bits:

fixed-support classical screen: 2^82.1002
any-word classical screen:       2^72.8699

The corresponding Grover search over information sets gives the square-root screen:

fixed-support quantum screen: 2^41.0501
any-word quantum screen:       2^36.4350

These are not security levels. They are first-order generic-code attack screens.

The random n x n information-set invertibility probability tends to about 0.288788, costing another 1.7919 classical bits if singular draws are counted explicitly, or about 0.89596 bits in the corresponding Grover-style square-root screen.

Including that constant-factor correction:

- Prange classical any-word screen: about 2^74.66;
- Prange quantum any-word screen: about 2^37.33.

## 61.4 Optimized Stern audit

The concrete windowed Stern formula used is

T_Stern =
  [ C(N,W) /
    ( C(K+ell,p) C(N-K-ell,W-p) ) ]
  *
  max( L, L^2 / 2^ell ),

where

L = C((K+ell)/2,p/2).

This is the same concrete family described in the cited ISD survey, with the usual even-p restriction.

A complete integer search over feasible ell and p found the best random-code first-order multiplicity-adjusted point at

ell = 25,
p = 8.

At this point:

- fixed-support classical cost: 2^78.4959;
- multiplicity-adjusted any-word classical screen: 2^69.2657;
- fixed-support quantum Stern screen from the survey's quantum-walk expression: 2^43.3915;
- multiplicity-adjusted quantum screen: 2^38.7764.

Including the information-set invertibility constant:

- classical: about 2^71.06;
- quantum: about 2^39.67.

The important correction to earlier work is that the Section 55 value around 2^69.675 was only a fixed-support probability/list-size proxy. It was not a complete Stern total-cost estimate. The present calculation includes the expected outer-loop probability and the collision-processing term.

Stern therefore does not beat the Prange quantum screen in this concrete sparse setting, although it improves the classical first-order screen.

## 61.5 MMT audit

The two-level MMT formula used was

P_MMT =
  C((K+ell)/2,p/2)^2
  C(N-K-ell,W-p) / C(N,W),

with list cost

max(
  L,
  L^2 / 2^floor(log2 R),
  L^4 / 2^(ell + 2 floor(log2 R))
),

where

L = C((K+ell)/2,p/2),
R = C(p,p/2).

The optimizer was searched over the full feasible ell range and even p.

The global minimum occurs at p=0, which is the Prange degeneration:

multiplicity-adjusted classical: 2^72.8699.

The best non-degenerate p>0 point in this simplified MMT screen was approximately

ell = 14,
p = 2,

with multiplicity-adjusted classical work about

2^80.68.

Thus this MMT parameterization does not beat the simpler Prange/Stern screens for W=75.

This is not evidence that no more sophisticated MMT implementation can do better; it is evidence that the concrete two-level formula does not produce an advantage at these parameters.

## 61.6 BJMM audit

A two-level BJMM representation screen was also optimized using the published representation parameter epsilon:

R_BJMM = C(p,p/2) C(K+ell-epsilon, epsilon),

L_1,1 = C((K+ell)/2, p/4 + epsilon),

and the corresponding three-way list-cost maximum.

The best non-degenerate point in this simplified screen was approximately

ell = 0,
p = 4,
epsilon = 1,

with multiplicity-adjusted classical work about

2^86.15.

This is worse than Prange and Stern for the present sparse parameters.

This result should not be overinterpreted. BJMM has multiple tree depths, nearest-neighbor variants, representation choices and concrete implementation trade-offs. The literature itself warns that sparse-error concrete costs are not captured safely by dense-regime asymptotic exponents.

The practical conclusion is narrower: the standard two-level BJMM screen does not expose an immediate target-scale break.

## 61.7 Cross-check against the sparse-error literature warning

The result is consistent with the qualitative warning in the ISD literature: the asymptotic gains from Stern/MMT/BJMM are strongest for dense errors. For W=75 and N=640, the optimized classical screen is already driven toward the simple low-weight search regime.

This is important because it prevents a common mistake: taking a headline BJMM exponent and applying it directly to the candidate.

## 61.8 The real unresolved quantity: independent-basis recovery

The multiplicity correction answers only:

"How hard is it to find one of the approximately 600 expected weight-75 words?"

That is not the attack we ultimately need.

The actual attack needs enough independent words to expose the row-space structure:

find low-weight words
-> accumulate their rank
-> reconstruct useful low-rank polar forms
-> solve the resulting specialized MQ/MinRank instance.

Section 57 showed at toy dimensions that repeated Stern search can accumulate full rank when the search schedule covers the successive-minima range. It did not establish target-scale rank accumulation.

A useful sanity model is to pretend that every newly discovered low-weight word is an independent uniformly random vector in a 320-dimensional space. Under that deliberately optimistic model, the expected number of discovered vectors needed to reach full rank is approximately

sum_{j=0}^{319} 1/(1 - 2^(j-320)) ~= 321.6.

That is only about 8.33 bits above the cost of one successful discovery if every search returned exactly one fresh vector. This is NOT a target attack estimate because:

- low-weight words are not known to be uniformly distributed in the row space;
- discoveries can be dependent;
- a single Stern round can return many candidates;
- an attacker can search directly for vectors outside the accumulated span;
- the cost of rank testing and candidate handling is not included;
- the actual target-scale successive-minima profile is unknown.

The correct next target is therefore not another one-word exponent. It is a rank-accumulation estimator that measures the cost to obtain 1, 2, 4, 8, ..., 320 independent low-weight words under the actual optimized ISD variants.

## 61.9 What this changes

The low-weight route is now more sharply bounded:

1. The old 2^41.05 figure is not a direct low-weight-codeword security estimate.
2. A corrected target-scale Prange screen is about 2^72.87 classical before explicit invertibility overhead, after the first-order multiplicity adjustment.
3. Optimized Stern gives about 2^69.27 classical in the same first-order model.
4. The corresponding quantum screens are roughly 2^36.44 for Prange and 2^38.78 for Stern before the constant invertibility correction.
5. The simple two-level MMT/BJMM screens do not beat these points.
6. None of these numbers is a security level.
7. None establishes a target-scale attack because the random-code multiplicity model and rank-accumulation assumption have not been validated for the actual structured code.
8. The structural weakness remains real and deserves the next specialized MinRank/rank-decomposition attack.

## 61.10 Next attack

The next experiment should stop optimizing generic ISD formulas in isolation and combine them with the actual recovered low-rank pencil:

1. use an ISD variant to generate candidate low-weight row-space words;
2. maintain an incremental basis and reject dependent candidates;
3. record cost to rank 1,2,4,8,...;
4. for each recovered rank-r basis, construct the corresponding polar pencil;
5. solve the coefficient-space MinRank problem for low-rank combinations;
6. compare against a random symmetric pencil with matched rank statistics;
7. test whether recovered coefficients expose a coordinate restriction or normal form;
8. only if a solver-level reduction appears, propagate it to one-step inversion.

**Step 6 remains IN PROGRESS. Candidate (320,2,640,4) remains UNFROZEN. No 128-bit claim is established.**
