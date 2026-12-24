#!/usr/bin/env python3
"""Bounded comparison of balanced locked predicates 5-in-10 and 6-in-12.

For each family, the variable degree is set to R=K/2, as in the integer-degree
point just above the satisfiability threshold reported by Zdeborova-Krzakala.
The cyclic start is randomized by solution-preserving local hyperedge swaps.
We run DPLL cardinality propagation and a HiGHS MILP feasibility attack.
"""
from __future__ import annotations
import argparse,csv,time
from pathlib import Path
import numpy as np
from scipy.optimize import Bounds,LinearConstraint,milp
from scipy.sparse import coo_matrix
from planted_balanced_k2k import generate_instance,dpll_count_k
from gf2_attack import gf2_affine_basis


def solve_milp(n,edges,R,limit):
    rr=[];cc=[];dd=[]
    for i,e in enumerate(edges):
        for v in e:rr.append(i);cc.append(v);dd.append(1.0)
    A=coo_matrix((dd,(rr,cc)),shape=(len(edges),n)).tocsr()
    t=time.perf_counter()
    res=milp(c=np.zeros(n),integrality=np.ones(n,dtype=np.int8),bounds=Bounds(np.zeros(n),np.ones(n)),
             constraints=LinearConstraint(A,np.full(len(edges),R),np.full(len(edges),R)),
             options={'time_limit':limit,'mip_rel_gap':0.0})
    elapsed=time.perf_counter()-t
    valid=False
    if res.x is not None:
        z=np.rint(res.x).astype(int);valid=all(sum(z[v] for v in e)==R for e in edges)
    return {'milp_status':int(res.status),'milp_valid_solution':bool(valid),'milp_seconds':round(elapsed,6),
            'milp_nodes':None if getattr(res,'mip_node_count',None) is None else int(res.mip_node_count),
            'milp_message':str(res.message)}


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',default='data/locked_predicate_comparison.csv')
    p.add_argument('--milp-limit',type=float,default=10);p.add_argument('--dpll-limit',type=int,default=500000)
    a=p.parse_args();cases=[(10,40),(10,60),(10,80),(12,48),(12,60),(12,72)];rows=[]
    for K,n in cases:
        R=K//2;degree=R;m=n//2;seed=910000+K*1000+n;sw=m*1000
        print(f'K={K}, n={n}, degree={degree}',flush=True)
        edges,planted,succ,rej=generate_instance(n,K,degree,seed,sw)
        t=time.perf_counter();dpll=dpll_count_k(n,edges,R,cap=3,node_limit=a.dpll_limit);dsec=time.perf_counter()-t
        rank,part,basis=gf2_affine_basis(n,edges,parity=R%2)
        mip=solve_milp(n,edges,R,a.milp_limit)
        row={'K':K,'R':R,'n':n,'degree':degree,'m_edges':len(edges),'seed':seed,'switches_requested':sw,
             'switches_succeeded':succ,'dpll_nodes':dpll['nodes'],'dpll_solutions_capped':dpll['solutions_capped'],
             'dpll_hit_limit':dpll['hit_node_limit'],'dpll_seconds':round(dsec,6),
             'gf2_rank':rank,'gf2_nullity':len(basis),'gf2_affine_candidates':1<<len(basis),**mip,
             'planted':','.join(map(str,sorted(planted))),
             'edges':';'.join(','.join(map(str,e)) for e in edges)}
        rows.append(row);print({k:row[k] for k in ('K','n','dpll_nodes','dpll_solutions_capped','dpll_hit_limit','gf2_nullity','milp_status','milp_valid_solution','milp_seconds','milp_nodes')},flush=True)
        path=Path(a.output);path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)

if __name__=='__main__':main()
