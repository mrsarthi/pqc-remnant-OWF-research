#!/usr/bin/env python3
r"""Generate planted 2-in-4 hypergraphs through local topology rewrites.

A planted assignment partitions V into S and V\S. Each hyperedge consists of
one pair from S and one pair from V\S, hence every edge has exactly 2 vertices
from S. A local rewrite chooses two hyperedges and swaps endpoints within one
planted class:
  {(a,b) union Q1, (c,d) union Q2}
      -> {(a,d) union Q1, (c,b) union Q2}.
This preserves every vertex degree and preserves the planted 2-in-4 property.

The purpose is to test whether a switch-chain rewrite sampler creates a
materially different inversion distribution from direct random regular
planting. It is not proposed as a new OWF.
"""
from __future__ import annotations
import argparse, csv, random, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from planted_2in4 import dpll_count, generate_instance


def structured_regular_pairs(N: int, degree: int):
    if degree == 3:
        if N % 2: raise ValueError('degree 3 construction requires even N')
        return [tuple(sorted((i, (i+1)%N))) for i in range(N)] + [tuple(sorted((i, i+N//2))) for i in range(N//2)]
    if degree == 4:
        if N <= 4: raise ValueError('N must exceed 4')
        return ([tuple(sorted((i,(i+1)%N))) for i in range(N)] +
                [tuple(sorted((i,(i+2)%N))) for i in range(N)])
    raise ValueError('only degrees 3 and 4 are implemented')


def switch_pairing(pairs, rng):
    m=len(pairs)
    pairset=set(pairs)
    for _ in range(100):
        i,j=rng.sample(range(m),2)
        a,b=pairs[i]; c,d=pairs[j]
        if len({a,b,c,d}) < 4: continue
        options=[((min(a,d),max(a,d)),(min(c,b),max(c,b))),
                 ((min(a,c),max(a,c)),(min(b,d),max(b,d)))]
        rng.shuffle(options)
        for p,q in options:
            if p==q or p in pairset or q in pairset: continue
            pairset.remove(pairs[i]); pairset.remove(pairs[j])
            pairs[i]=p; pairs[j]=q
            pairset.add(p); pairset.add(q)
            return True
    return False


def generate_by_rewriting(n, degree, seed, switch_steps):
    if n%4: raise ValueError('n must be divisible by 4')
    N=n//2
    rng=random.Random(seed)
    S_pairs=structured_regular_pairs(N,degree)
    T_pairs=structured_regular_pairs(N,degree)
    # Independent random ordering avoids index-alignment artefacts.
    rng.shuffle(S_pairs); rng.shuffle(T_pairs)
    successful=0; rejected=0
    for _ in range(switch_steps):
        side=S_pairs if rng.randrange(2)==0 else T_pairs
        if switch_pairing(side,rng): successful += 1
        else: rejected += 1
    # Randomly relabel all vertices so S is not an obvious contiguous block.
    permutation=list(range(n)); rng.shuffle(permutation)
    planted={permutation[i] for i in range(N)}
    edges=[]
    for p,q in zip(S_pairs,T_pairs):
        edges.append(tuple(sorted((permutation[p[0]],permutation[p[1]],
                                   permutation[q[0]+N],permutation[q[1]+N]))))
    if len(set(edges)) != len(edges): raise AssertionError('duplicate hyperedge')
    deg=[0]*n
    for e in edges:
        assert len(e)==4 and sum(v in planted for v in e)==2
        for v in e: deg[v]+=1
    assert all(d==degree for d in deg)
    return edges,planted,successful,rejected


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--output',default='data/rewriting_2in4_results.csv')
    p.add_argument('--sizes',default='64,80')
    p.add_argument('--trials',type=int,default=2)
    p.add_argument('--multipliers',default='0,1,10,100')
    a=p.parse_args()
    rows=[]
    for n in map(int,a.sizes.split(',')):
        for trial in range(a.trials):
            seed=20261221+n*100+trial
            m=n*3//4
            for mult in map(int,a.multipliers.split(',')):
                steps=mult*m
                t0=time.perf_counter()
                edges,planted,succ,rej=generate_by_rewriting(n,3,seed,steps)
                gen_time=time.perf_counter()-t0
                t0=time.perf_counter(); dpll=dpll_count(n,edges,cap=3,node_limit=500000); attack_time=time.perf_counter()-t0
                rows.append({
                    'n':n,'degree':3,'m_edges':m,'trial':trial,'seed':seed,
                    'switch_multiplier':mult,'requested_switches':steps,'successful_switches':succ,'rejected_proposals':rej,
                    'generation_seconds':round(gen_time,6),'dpll_nodes':dpll['nodes'],
                    'dpll_solutions_capped':dpll['solutions_capped'],'dpll_hit_node_limit':dpll['hit_node_limit'],
                    'dpll_seconds':round(attack_time,6),
                    'planted':','.join(map(str,sorted(planted))),
                    'edges':';'.join(','.join(map(str,e)) for e in edges),
                })
                print({k:rows[-1][k] for k in ('n','trial','switch_multiplier','successful_switches','dpll_nodes','dpll_solutions_capped','dpll_seconds')},flush=True)
                path=Path(a.output); path.parent.mkdir(parents=True,exist_ok=True)
                with path.open('w',newline='',encoding='utf-8') as f:
                    w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)

if __name__=='__main__': main()
