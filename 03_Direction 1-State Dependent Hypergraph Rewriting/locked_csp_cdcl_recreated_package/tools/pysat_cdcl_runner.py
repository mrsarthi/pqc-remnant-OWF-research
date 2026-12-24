#!/usr/bin/env python3
"""
Production CDCL runner using PySAT.

Install on the attack machine:
  python -m pip install python-sat

The default solver is CaDiCaL if available through the PySAT build; otherwise
change --solver to a solver listed by your PySAT installation.

This script accepts ANY satisfying assignment. It independently validates
the returned model against the original integer 6-in-12 constraints.
"""
import argparse, json, time, importlib.util, sys
from pathlib import Path

def load_cnf(path):
    clauses=[]
    n=0
    for line in open(path):
        if not line.strip() or line.startswith("c"): continue
        if line.startswith("p"):
            _,_,n,m=line.split()
            n=int(n)
        else:
            a=[int(x) for x in line.split() if x!="0"]
            clauses.append(a)
    return n, clauses

def validate(inst,x):
    return len(x)==inst["n"] and all(sum(x[i] for i in e)==6 for e in inst["factors"])

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("instance")
    ap.add_argument("--solver",default="cadical153")
    ap.add_argument("--timeout",type=float,default=60)
    a=ap.parse_args()
    try:
        from pysat.solvers import Solver
    except Exception as e:
        print("PySAT unavailable:",e)
        print("Install with: python -m pip install python-sat")
        return 2

    cnf_path=Path(a.instance).with_suffix(".cnf")
    if not cnf_path.exists():
        print("Missing CNF; run cnf_encode.py first.")
        return 2
    n,clauses=load_cnf(cnf_path)
    inst=json.load(open(a.instance))
    t=time.perf_counter()
    with Solver(name=a.solver, bootstrap_with=clauses) as s:
        sat=s.solve_limited(expect_interrupt=True)
        elapsed=time.perf_counter()-t
        stats={}
        try: stats=s.accum_stats()
        except Exception: pass
        if sat:
            model=s.get_model()
            x=[1 if model[i]>0 else 0 for i in range(n)]
            ok=validate(inst,x)
            print(json.dumps({"status":"SAT","valid_integer_solution":ok,
                              "seconds":elapsed,"stats":stats}))
            return 0 if ok else 1
        print(json.dumps({"status":"UNKNOWN_OR_UNSAT","seconds":elapsed,"stats":stats}))
        return 0

if __name__=="__main__":
    raise SystemExit(main())
