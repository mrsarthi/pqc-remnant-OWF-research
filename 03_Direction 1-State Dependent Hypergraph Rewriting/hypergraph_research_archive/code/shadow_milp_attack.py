from __future__ import annotations
import csv, itertools, time, random
from collections import defaultdict
import networkx as nx
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix

from shadow_decomposition_experiment import gen_linear_3hypergraph, shadow_graph

def milp_attack(G, time_limit=2.0):
    edges=[tuple(sorted(e)) for e in G.edges()]
    if len(edges)%3:
        return False, 0.0, 0, "divisibility"
    edge_idx={e:i for i,e in enumerate(edges)}
    triangles=[]
    for tri in nx.enumerate_all_cliques(G):
        if len(tri)>3: break
        if len(tri)==3:
            triangles.append(tuple(sorted(tuple(sorted(e)) for e in itertools.combinations(tri,2))))
    A=lil_matrix((len(edges),len(triangles)),dtype=float)
    for j,t in enumerate(triangles):
        for e in t: A[edge_idx[e],j]=1.0
    start=time.perf_counter()
    res=milp(
        np.zeros(len(triangles)),
        integrality=np.ones(len(triangles)),
        bounds=Bounds(0,1),
        constraints=LinearConstraint(A.tocsr(),np.ones(len(edges)),np.ones(len(edges))),
        options={"time_limit":time_limit,"presolve":True},
    )
    return bool(res.success), time.perf_counter()-start, len(triangles), res.message

def main():
    rows=[]
    for n,d,seed in [(40,9,51001),(50,9,51002),(40,12,52001),(50,12,52002)]:
        m=n*d//3
        hg,_=gen_linear_3hypergraph(n,m,seed)
        G=shadow_graph(n,hg)
        ok,t,tris,msg=milp_attack(G,2.0)
        rows.append({"n":n,"hypergraph_degree":d,"hyperedges":m,"shadow_edges":G.number_of_edges(),"triangles":tris,"milp_success":int(ok),"time_s":t,"message":msg})
        print(rows[-1])
    with open('/mnt/data/hypergraph_research_archive/data/shadow_milp_attack_results.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)

if __name__ == '__main__':
    main()
