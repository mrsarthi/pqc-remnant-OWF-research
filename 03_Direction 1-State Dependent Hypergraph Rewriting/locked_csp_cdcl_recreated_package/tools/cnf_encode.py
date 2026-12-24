#!/usr/bin/env python3
"""
Encode exact-6-of-12 using the direct cardinality CNF:
  at-most 6: every 7-subset cannot be all 1
  at-least 6: every 7-subset cannot be all 0
This is deliberately simple and solver-independent.
For each 12-variable constraint it adds 2*C(12,7)=1584 clauses.
"""
import argparse, json, itertools

def emit(inst, out):
    n=inst["n"]
    clauses=[]
    for e in inst["factors"]:
        # at-most 6
        for S in itertools.combinations(e,7):
            clauses.append(tuple(-(i+1) for i in S))
        # at-least 6
        for S in itertools.combinations(e,7):
            clauses.append(tuple(i+1 for i in S))
    with open(out,"w") as f:
        f.write(f"p cnf {n} {len(clauses)}\n")
        for c in clauses:
            f.write(" ".join(map(str,c))+" 0\n")
    print(f"{out}: vars={n} clauses={len(clauses)}")

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("instance")
    ap.add_argument("out")
    a=ap.parse_args()
    emit(json.load(open(a.instance)),a.out)
