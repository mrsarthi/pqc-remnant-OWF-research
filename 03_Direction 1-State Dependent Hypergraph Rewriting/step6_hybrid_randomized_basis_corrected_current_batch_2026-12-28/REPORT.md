# 65. Randomized Low-Weight-Basis Hybrid Audit and Section 63 Correction (2026-12-28)

## 65.1 Correction

Section 63's algebraic observation remains valid, but its solver-impact implementation was incomplete: for the remaining equations it retained only the U-U quadratic block and did not fully substitute the eliminated radical variables. Therefore the Section 63 degree-4/5 solver-impact numbers are withdrawn as solver evidence.

This section uses a full adapted basis, actual affine substitution over F2, and degree-4/5 Macaulay linearization.

## 65.2 Non-cherry-picked basis

For each toy code, all nonzero codewords of weight <= max(4,floor(d/2)) are enumerated. The candidates are randomly permuted, and the first four independent words are selected. This avoids choosing the globally lowest-weight four words.

This is not a simulation of an optimized Stern discovery order.

## 65.3 Results

Independent toy instances:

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

## 65.4 Interpretation

[Certain] The Section 63 solver-impact numbers are superseded.

[Certain] With the corrected transformation and randomized low-weight basis, the structured systems still exhibit more radical elimination than the rank-matched controls at the tested dimensions.

[Likely] The corrected experiment therefore preserves a finite-size algebraic signal: actual substitution produces lower degree-4/5 Macaulay ranks in the structured cases.

[Likely] The signal weakens sharply with dimension. At d=18 the average D4 rank difference is only 84 rows and D5 difference about 817 rows, while the corresponding monomial spaces have 3770 and 11545 columns.

[Likely] This does not establish favorable asymptotic scaling. The eliminated-variable count is already small relative to d.

[Certain] A d=20 Macaulay-rank attempt timed out and is not used as evidence.

## 65.5 L1 consequence

The hybrid route remains a real finite-size structural signal, but it is weaker than Section 63 suggested and is not a demonstrated scalable inversion path.

Current chain:

low-weight discovery -> independent low-rank forms -> modest joint-radical elimination -> modest toy-scale Macaulay advantage -> unknown target-scale inversion.

Step 6 remains IN PROGRESS. Candidate (320,2,640,4) remains UNFROZEN. No 128-bit security claim is established.
