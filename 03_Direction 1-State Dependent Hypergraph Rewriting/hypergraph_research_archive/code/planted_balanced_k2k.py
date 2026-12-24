#!/usr/bin/env python3
r"""Planted regular balanced K-in-2K hypergraph CSP, using local rewrites.

For K=10, R=5: each constraint is a 10-uniform hyperedge and requires
exactly 5 selected vertices. The planted assignment S has size n/2 and every
hyperedge contains 5 vertices from S and 5 from V\S. The complement is also
always a solution.

Each color class is initially a cyclic regular (K/2)-uniform hypergraph; a
local rewrite exchanges one same-class vertex between two hyperedges. This
preserves every vertex degree and the exact R-in-K planted condition.

This is an implementation of a known planted locked-CSP ensemble family,
not a claim of a new construction. See research log and literature ledger.
"""
from __future__ import annotations
import argparse, csv, random, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from gf2_attack import gf2_nullspace_basis


def cyclic_regular_edges(N: int, q: int):
    if N % q:
        raise ValueError('class size must be divisible by q')
    if N <= q:
        raise ValueError('class size must exceed q')
    return [tuple((i+j) % N for j in range(q)) for i in range(N)]


def local_hyperedge_switch(edges, rng):
    m=len(edges); edge_set=set(edges)
    for _ in range(100):
        i,j=rng.sample(range(m),2)
        ei=list(edges[i]); ej=list(edges[j])
        a=rng.choice(ei); b=rng.choice(ej)
        if a==b or b in ei or a in ej: continue
        ni=tuple(sorted((set(ei)-{a})|{b}))
        nj=tuple(sorted((set(ej)-{b})|{a}))
        if ni==nj or ni in edge_set or nj in edge_set: continue
        edge_set.remove(edges[i]); edge_set.remove(edges[j])
        edges[i]=ni; edges[j]=nj
        edge_set.add(ni); edge_set.add(nj)
        return True
    return False


def generate_instance(n: int, K: int, degree: int, seed: int, switch_steps: int):
    if K%2: raise ValueError('K must be even')
    q=K//2; N=n//2
    if n%2 or N%q: raise ValueError('n must make n/2 divisible by K/2')
    # For this cyclic construction, degree q is required: N edges, q appearances per vertex.
    if degree != q:
        raise ValueError('cyclic implementation currently requires degree K/2')
    rng=random.Random(seed)
    left=cyclic_regular_edges(N,q)
    right=cyclic_regular_edges(N,q)
    rng.shuffle(left); rng.shuffle(right)
    success=0; rejected=0
    for _ in range(switch_steps):
        side=left if rng.randrange(2)==0 else right
        if local_hyperedge_switch(side,rng): success+=1
        else: rejected+=1
    perm=list(range(n)); rng.shuffle(perm)
    planted={perm[i] for i in range(N)}
    edges=[]
    for le,re in zip(left,right):
        edge=tuple(sorted([perm[v] for v in le]+[perm[N+v] for v in re]))
        edges.append(edge)
    if len(set(edges))!=len(edges): raise AssertionError('duplicate final hyperedge')
    deg=[0]*n
    for e in edges:
        if len(e)!=K or sum(v in planted for v in e)!=q:
            raise AssertionError('planted constraint violated')
        for v in e: deg[v]+=1
    if any(x!=degree for x in deg): raise AssertionError('regularity violated')
    return edges, planted, success, rejected


def dpll_count_k(n, edges, R, cap=3, node_limit=500000):
    nodes=0; solutions=0; hit=False
    def propagate(a):
        changed=True
        while changed:
            changed=False
            for e in edges:
                ones=sum(a[v]==1 for v in e)
                unknown=[v for v in e if a[v]==-1]
                if ones>R or ones+len(unknown)<R: return False
                forced=0 if ones==R else (1 if ones+len(unknown)==R else -1)
                if forced!=-1:
                    for v in unknown:
                        a[v]=forced; changed=True
        return True
    def recurse(a):
        nonlocal nodes,solutions,hit
        if solutions>=cap or hit: return
        nodes+=1
        if nodes>node_limit: hit=True; return
        if not propagate(a): return
        unassigned=[v for v in range(n) if a[v]==-1]
        if not unassigned:
            solutions+=1; return
        best=None; bestscore=-1
        for e in edges:
            unknown=[v for v in e if a[v]==-1]
            if not unknown: continue
            ones=sum(a[v]==1 for v in e)
            slack=len(unknown)-(R-ones)
            score=1.0/(1+max(0,slack))
            for v in unknown:
                if score>bestscore: bestscore=score; best=v
        for val in (0,1):
            b=a.copy(); b[best]=val; recurse(b)
            if solutions>=cap or hit: return
    recurse([-1]*n)
    return {'nodes':nodes,'solutions_capped':solutions,'hit_node_limit':hit}


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--output',default='data/planted_5in10_rewrite_results.csv')
    p.add_argument('--sizes',default='40,60,80')
    p.add_argument('--trials',type=int,default=2)
    p.add_argument('--multipliers',default='0,1,10,100')
    p.add_argument('--node-limit',type=int,default=500000)
    a=p.parse_args(); rows=[]
    for n in map(int,a.sizes.split(',')):
        K=10; R=5; degree=5; m=n//2
        for trial in range(a.trials):
            seed=20261221+n*100+trial
            for mult in map(int,a.multipliers.split(',')):
                steps=mult*m
                t0=time.perf_counter()
                edges,planted,succ,rej=generate_instance(n,K,degree,seed,steps)
                gen_time=time.perf_counter()-t0
                t0=time.perf_counter(); dpll=dpll_count_k(n,edges,R,cap=3,node_limit=a.node_limit); dtime=time.perf_counter()-t0
                rank,basis=gf2_nullspace_basis(n,edges)
                row={'n':n,'K':K,'R':R,'degree':degree,'m_edges':len(edges),'trial':trial,'seed':seed,
                     'switch_multiplier':mult,'requested_switches':steps,'successful_switches':succ,'rejected_proposals':rej,
                     'generation_seconds':round(gen_time,6),'dpll_nodes':dpll['nodes'],'dpll_solutions_capped':dpll['solutions_capped'],
                     'dpll_hit_node_limit':dpll['hit_node_limit'],'dpll_seconds':round(dtime,6),
                     'gf2_rank':rank,'gf2_nullity':len(basis),'gf2_candidates':1<<len(basis),
                     'planted':','.join(map(str,sorted(planted))),
                     'edges':';'.join(','.join(map(str,e)) for e in edges)}
                rows.append(row)
                print({k:row[k] for k in ('n','switch_multiplier','successful_switches','dpll_nodes','dpll_solutions_capped','dpll_hit_node_limit','gf2_nullity')},flush=True)
                path=Path(a.output);path.parent.mkdir(parents=True,exist_ok=True)
                with path.open('w',newline='',encoding='utf-8') as f:
                    w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)
    summary={'model':'regular planted 5-in-10 hypergraph CSP, degree 5; output only hypergraph; each edge has exactly five vertices from planted half and five from complement.',
             'rewrite':'swap one vertex between two hyperedges within one planted class; preserves per-vertex degree and every planted 5-in-10 constraint.',
             'rows':len(rows),'warning':'Finite test of one cyclic-start switch-chain ensemble, not a proof of mixing or hardness.'}
    Path(a.output).with_suffix('.summary.json').write_text(__import__('json').dumps(summary,indent=2),encoding='utf-8')

if __name__=='__main__': main()
