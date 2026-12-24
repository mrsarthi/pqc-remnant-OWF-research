#!/usr/bin/env python3
import json, sys

def check(inst, x):
    n=inst["n"]
    if len(x)!=n or any(b not in (0,1) for b in x):
        return False
    return all(sum(x[i] for i in e)==inst["R"] for e in inst["factors"])

if __name__=="__main__":
    if len(sys.argv)!=3:
        print("usage: validate.py INSTANCE.json ASSIGNMENT.txt")
        raise SystemExit(2)
    inst=json.load(open(sys.argv[1]))
    vals=[int(x) for x in open(sys.argv[2]).read().split()]
    ok=check(inst,vals)
    print("SATISFYING" if ok else "INVALID")
    raise SystemExit(0 if ok else 1)
