#!/usr/bin/env python3
"""Section 64: target-scale low-weight-basis recovery cost audit."""
import math
N,K,W=640,320,75
def logC(n,k):
    if k<0 or k>n:return float("-inf")
    return math.log2(math.comb(n,k))
def best_stern():
    logA=logC(N,W)-K; best=None
    for ell in range(N-K+1):
        m=K+ell; r=N-K-ell
        for p in range(0,min(W,m)+1,2):
            if W-p>r: continue
            logP=logC(m,p)+logC(r,W-p)-logC(N,W)
            L=logC(m//2,p//2); logit=max(L,2*L-ell)
            c=logit-logP-logA
            q=.5*(-logP)+(2/3)*L-.5*logA
            row=(c,q,ell,p,logit,logP,L,logA)
            if best is None or row[0]<best[0]: best=row
    return best
def expected_independent_discoveries(t):
    return sum(1/(1-2**(r-K)) for r in range(t))
def span_failure_bound(m=600):
    return sum(2**(r-m) for r in range(K))
if __name__=="__main__":
    c,q,ell,p,logit,logP,L,logA=best_stern()
    inv=-math.log2(math.prod(1-2**(-i) for i in range(1,K+1)))
    print("expected exact weight-W words:",2**logA)
    print("log2 expected words:",logA)
    print("best Stern ell,p:",ell,p)
    print("classical any-word exponent:",c)
    print("quantum any-word screen exponent:",q)
    print("information-set rejection overhead:",inv)
    for t in (1,2,4,8,16,32,64,128,256,320):
        E=expected_independent_discoveries(t)
        print(t,E,math.log2(E),c+inv+math.log2(E),q+inv/2+math.log2(E))
    print("600-word random-span failure union bound:",span_failure_bound())
