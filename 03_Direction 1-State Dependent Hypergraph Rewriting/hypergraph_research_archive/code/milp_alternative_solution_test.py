#!/usr/bin/env python3
"""Test whether a planted balanced K-in-2K hypergraph has any solution
other than its planted assignment and complement.

The planted assignment is used ONLY to add two no-good constraints; this is a
uniqueness audit, not an inversion attack. A feasible result proves an
alternative solution exists. An optimal infeasibility result certifies that
none exists for that finite instance.
"""
from __future__ import annotations
import argparse,csv,time
from pathlib import Path
import numpy as np
from scipy.optimize import Bounds,LinearConstraint,milp
from scipy.sparse import coo_matrix,vstack
from planted_balanced_k2k import generate_instance


def audit(n,K,degree,seed,switches,time_limit):
    edges,planted,succ,rej=generate_instance(n,K,degree,seed,switches)
    R=K//2
    rr=[];cc=[];dd=[]
    for i,e in enumerate(edges):
        for v in e: rr.append(i);cc.append(v);dd.append(1.0)
    A=coo_matrix((dd,(rr,cc)),shape=(len(edges),n)).tocsr()
    S=sorted(planted); C=sorted(set(range(n))-planted)
    no_good_rows=[]; no_good_cols=[]
    for v in S: no_good_rows.append(0);no_good_cols.append(v)
    for v in C: no_good_rows.append(1);no_good_cols.append(v)
    NG=coo_matrix((np.ones(len(no_good_cols)),(no_good_rows,no_good_cols)),shape=(2,n)).tocsr()
    M=vstack([A,NG],format='csr')
    lo=np.concatenate([np.full(len(edges),R),np.full(2,-np.inf)])
    hi=np.concatenate([np.full(len(edges),R),np.array([len(S)-1,len(C)-1],dtype=float)])
    t0=time.perf_counter()
    res=milp(c=np.zeros(n),integrality=np.ones(n,dtype=np.int8),bounds=Bounds(np.zeros(n),np.ones(n)),
             constraints=LinearConstraint(M,lo,hi),options={'time_limit':float(time_limit),'mip_rel_gap':0.0})
    elapsed=time.perf_counter()-t0
    alt=False;alt_hamming=None
    if res.x is not None:
        z=np.rint(res.x).astype(int)
        alt=all(int(sum(z[v] for v in e))==R for e in edges)
        alt_hamming=int(sum(z[v] != (1 if v in planted else 0) for v in range(n)))
    return {'n':n,'K':K,'degree':degree,'m_edges':len(edges),'seed':seed,'switches':switches,
            'successful_switches':succ,'status':int(res.status),'message':str(res.message),
            'alternative_solution_found':bool(alt),'alternative_hamming_distance_to_planted':alt_hamming,
            'elapsed_seconds':round(elapsed,6),'mip_node_count':None if getattr(res,'mip_node_count',None) is None else int(res.mip_node_count)}


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',default='data/5in10_uniqueness_audit.csv')
    p.add_argument('--sizes',default='40,60,80,100');p.add_argument('--time-limit',type=float,default=10.0)
    p.add_argument('--switch-multiplier',type=int,default=1000);a=p.parse_args();rows=[]
    for n in map(int,a.sizes.split(',')):
        row=audit(n,10,5,50000+n,(n//2)*a.switch_multiplier,a.time_limit);rows.append(row)
        print(row,flush=True)
        path=Path(a.output);path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)

if __name__=='__main__':main()
