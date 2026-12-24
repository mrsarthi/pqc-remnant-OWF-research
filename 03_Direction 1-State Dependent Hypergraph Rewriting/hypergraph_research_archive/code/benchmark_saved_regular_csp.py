#!/usr/bin/env python3
"""Run public-only inversion and optional exact GF(2)-filtered counting on a saved instance.

The MILP inversion receives only the hypergraph constraints; it is NOT given
whether its output equals the planted assignment. Planted data is used only
in post-hoc reporting. The exact enumerator is complete for the finite
instance when its nullity is within the configured enumeration limit.
"""
from __future__ import annotations
import argparse, json, subprocess, time
from pathlib import Path
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix
from gf2_attack import gf2_affine_basis

ROOT=Path(__file__).resolve().parents[1]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('instance')
    ap.add_argument('--time-limit',type=float,default=30.0)
    ap.add_argument('--max-nullity-enumerate',type=int,default=25)
    ap.add_argument('--output',default=None)
    args=ap.parse_args()
    p=Path(args.instance)
    d=json.loads(p.read_text())
    n,K,R,L=d['n'],d['K'],d['R'],d['degree']
    edges=[list(map(int,e)) for e in d['edges']]
    rr=[];cc=[];vv=[]
    for j,e in enumerate(edges):
        for v in e: rr.append(j);cc.append(v);vv.append(1.0)
    A=coo_matrix((vv,(rr,cc)),shape=(len(edges),n)).tocsr()
    t0=time.perf_counter()
    res=milp(c=np.zeros(n),integrality=np.ones(n,dtype=np.int8),
        bounds=Bounds(np.zeros(n),np.ones(n)),
        constraints=LinearConstraint(A,np.full(len(edges),R),np.full(len(edges),R)),
        options={'time_limit':args.time_limit,'mip_rel_gap':0.0})
    milp_elapsed=time.perf_counter()-t0
    sol_valid=False; sol_weight=None; sol_dist=None
    if res.x is not None:
        z=np.rint(res.x).astype(np.int8)
        sol_valid=bool(np.all((z==0)|(z==1)) and all(int(z[e].sum())==R for e in edges))
        if sol_valid:
            sol_weight=int(z.sum())
            plant=set(d['planted'])
            sol_dist=int(sum(int(z[i]) != (1 if i in plant else 0) for i in range(n)))
    rank,offset,basis=gf2_affine_basis(n,[tuple(e) for e in edges],parity=R%2)
    exact=None; enum_elapsed=None; count_stdout=None; instance_txt=None
    if len(basis)<=args.max_nullity_enumerate and n<=63:
        masks=[sum(1<<v for v in e) for e in edges]
        instance_txt=p.with_suffix('.gf2.txt')
        with instance_txt.open('w') as f:
            f.write(f'{n} {len(edges)} {len(basis)} {R}\n')
            f.write(' '.join(map(str,basis))+'\n')
            f.write(' '.join(map(str,masks))+'\n')
        binary=ROOT/'code'/'exact_gf2_count_cpp'
        t0=time.perf_counter()
        proc=subprocess.run([str(binary),str(instance_txt)],check=True,capture_output=True,text=True)
        enum_elapsed=time.perf_counter()-t0
        count_stdout=proc.stdout
        exact=int(proc.stdout.split('exact_solutions=')[1].splitlines()[0])
    out={
        'instance':p.name,'n':n,'K':K,'R':R,'degree':L,'m_edges':len(edges),
        'seed':d.get('seed'),'sampler_attempts_left':d.get('attempts_left'),
        'sampler_attempts_right':d.get('attempts_right'),
        'milp_solver':'SciPy milp / HiGHS','milp_time_limit_seconds':args.time_limit,
        'milp_status':int(res.status),'milp_message':str(res.message),
        'milp_elapsed_seconds':round(milp_elapsed,6),
        'public_only_valid_preimage_found':sol_valid,
        'returned_solution_weight':sol_weight,
        'returned_solution_hamming_distance_from_planted_posthoc':sol_dist,
        'milp_node_count':None if getattr(res,'mip_node_count',None) is None else int(res.mip_node_count),
        'gf2_rank':rank,'gf2_nullity':len(basis),'gf2_candidate_count':str(1<<len(basis)),
        'exact_solution_count':exact,'exact_enumeration_seconds':None if enum_elapsed is None else round(enum_elapsed,6),
        'exact_enumeration_stdout':count_stdout,
        'gf2_input_file':None if instance_txt is None else instance_txt.name,
        'exact_count_skipped_reason': ('n>63: current C++ checker uses a 64-bit mask' if len(basis)<=args.max_nullity_enumerate and n>63 else ('nullity exceeds configured enumeration limit' if len(basis)>args.max_nullity_enumerate else None)),
        'interpretation':'Finite-instance attack/count only; not a lower bound or an asymptotic result.'}
    op=Path(args.output) if args.output else p.with_suffix('.benchmark.json')
    op.write_text(json.dumps(out,indent=2))
    print(json.dumps(out,indent=2))
if __name__=='__main__': main()
