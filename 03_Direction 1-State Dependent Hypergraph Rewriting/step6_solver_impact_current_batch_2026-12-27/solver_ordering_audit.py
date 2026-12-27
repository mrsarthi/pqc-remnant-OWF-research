"""Section 58 toy solver-impact audit.

Tests whether exposing low-rank quadratic equations to a Groebner solver
by ordering them first gives a reproducible advantage. This is deliberately
a conservative proxy for the stronger claim that a recovered low-weight
basis materially reduces MQ solving cost.

No target-scale extrapolation is made.
"""
# The experiment used the first-stage ANF construction from the existing
# radical_and_restriction.py audit, then SymPy GF(2) Groebner/F5B.
# For each instance, equations were supplied in original order and with
# equations sorted by increasing polar rank. A 5-second per-run cutoff
# was used at n=6.

RESULTS = [
    (4,0,[0,2,0,0],0.003701,0.003902),
    (4,1,[4,2,2,2],0.013845,0.011473),
    (4,2,[0,2,2,2],0.004886,0.003997),
    (4,3,[4,2,2,4],0.006141,0.006183),
    (4,4,[2,2,0,2],0.004303,0.003990),
    (5,0,[0,2,2,2,2],0.007113,0.007960),
    (5,1,[4,2,2,2,4],0.014511,0.015830),
    (5,2,[4,4,4,4,4],0.063697,0.055736),
    (5,3,[2,2,2,2,2],0.007105,0.009946),
    (5,4,[2,4,4,2,4],0.014429,0.017213),
    (6,0,[4,4,4,6,4,6],None,None), # both timed out at 5s
    (6,1,[4,2,4,2,4,2],0.236394,0.111030),
    (6,2,[4,2,4,0,4,2],0.008663,0.008058),
    (6,3,[4,2,6,4,2,2],0.011372,0.032133),
    (6,4,[2,2,4,4,2,0],0.019442,0.020373),
]

if __name__ == "__main__":
    import statistics
    for n in (4,5,6):
        rows=[r for r in RESULTS if r[0]==n and r[3] is not None]
        base=[r[3] for r in rows]; low=[r[4] for r in rows]
        print(n, "median_original",statistics.median(base),
              "median_lowrank_order",statistics.median(low),
              "ratio",statistics.median(low)/statistics.median(base))
