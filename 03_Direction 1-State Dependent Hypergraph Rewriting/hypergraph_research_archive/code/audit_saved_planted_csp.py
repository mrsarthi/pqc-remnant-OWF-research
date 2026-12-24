#!/usr/bin/env python3
"""Audit a saved planted K-in-2K hypergraph for alternatives to plant/complement."""
import argparse, json, time
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix, vstack

p=argparse.ArgumentParser()
p.add_argument('instance')
p.add_argument('--time-limit', type=float, default=60)
a=p.parse_args()
d=json.load(open(a.instance, encoding='utf-8'))
n,K,R,L=d['n'],d['K'],d['R'],d['degree']
edges=[list(e) for e in d['edges']]
plant=set(d['planted']); comp=set(range(n))-plant
rr=[]; cc=[]; dd=[]
for j,e in enumerate(edges):
    for v in e: rr.append(j); cc.append(v); dd.append(1.0)
A=coo_matrix((dd,(rr,cc)),shape=(len(edges),n)).tocsr()
# Exclude exactly planted and exactly complement.
ng_rows=[]; ng_cols=[]
for v in plant: ng_rows.append(0); ng_cols.append(v)
for v in comp: ng_rows.append(1); ng_cols.append(v)
NG=coo_matrix((np.ones(len(ng_cols)),(ng_rows,ng_cols)),shape=(2,n)).tocsr()
M=vstack([A,NG],format='csr')
lo=np.r_[np.full(len(edges),R),[-np.inf,-np.inf]]
hi=np.r_[np.full(len(edges),R),[len(plant)-1,len(comp)-1]]
start=time.perf_counter()
res=milp(c=np.zeros(n),integrality=np.ones(n,dtype=np.int8),bounds=Bounds(np.zeros(n),np.ones(n)),
         constraints=LinearConstraint(M,lo,hi),options={'time_limit':a.time_limit,'mip_rel_gap':0.0})
elapsed=time.perf_counter()-start
out={'instance':a.instance,'n':n,'K':K,'R':R,'degree':L,'m_edges':len(edges),'status':int(res.status),
     'message':str(res.message),'elapsed_seconds':round(elapsed,6),
     'alternative_found':False,'alternative_hamming_to_planted':None,
     'mip_node_count':None if getattr(res,'mip_node_count',None) is None else int(res.mip_node_count)}
if res.x is not None:
    z=np.rint(res.x).astype(int)
    valid=all(int(sum(z[v] for v in e))==R for e in edges)
    dist=sum(int(z[v]) != (1 if v in plant else 0) for v in range(n))
    out.update({'valid_solution':bool(valid),'alternative_found':bool(valid),'alternative_hamming_to_planted':int(dist),
                'solution_ones':int(z.sum())})
print(json.dumps(out,indent=2))
