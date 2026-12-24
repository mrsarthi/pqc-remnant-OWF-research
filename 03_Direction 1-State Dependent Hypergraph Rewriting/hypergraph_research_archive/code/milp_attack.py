#!/usr/bin/env python3
"""Off-the-shelf MILP attack on planted regular 2-in-4 hypergraph CSPs.

Variables z_i are binary. Each hyperedge e imposes sum_{i in e} z_i = 2.
The solver is not given the planted assignment.  We record whether HiGHS
returns any satisfying assignment, runtime, node count, and MIP gap.

This measures one concrete attack on one concrete planted distribution; it is
not a complexity lower bound and does not establish cryptographic security.
"""
from __future__ import annotations
import argparse, csv, json, sys, time
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
from planted_2in4 import generate_instance


def solve_instance(n: int, degree: int, seed: int, time_limit: float) -> dict:
    edges, planted = generate_instance(n, degree, seed)
    rows=[]; cols=[]; vals=[]
    for ei, edge in enumerate(edges):
        for v in edge:
            rows.append(ei); cols.append(v); vals.append(1.0)
    A = coo_matrix((vals, (rows, cols)), shape=(len(edges), n)).tocsr()
    constraints = LinearConstraint(A, np.full(len(edges), 2.0), np.full(len(edges), 2.0))
    t0 = time.perf_counter()
    result = milp(
        c=np.zeros(n),
        integrality=np.ones(n, dtype=np.int8),
        bounds=Bounds(np.zeros(n), np.ones(n)),
        constraints=constraints,
        options={"time_limit": float(time_limit), "mip_rel_gap": 0.0},
    )
    elapsed = time.perf_counter() - t0
    valid = False
    solution = None
    if result.x is not None:
        rounded = np.rint(result.x).astype(int)
        valid = bool(np.all((rounded == 0) | (rounded == 1)) and all(sum(rounded[v] for v in e) == 2 for e in edges))
        if valid:
            solution = ",".join(map(str, np.flatnonzero(rounded).tolist()))
    planted_sorted = sorted(planted)
    planted_complement = sorted(set(range(n)) - planted)
    is_pair_member = valid and solution is not None and (
        sorted(np.flatnonzero(np.rint(result.x).astype(int)).tolist()) in (planted_sorted, planted_complement)
    )
    return {
        "n": n, "degree": degree, "m_edges": len(edges), "seed": seed,
        "time_limit_seconds": time_limit, "solver_status": int(result.status),
        "solver_message": str(result.message), "success_flag": bool(result.success),
        "valid_solution_returned": valid, "solution_is_planted_or_complement": bool(is_pair_member),
        "elapsed_seconds": round(elapsed, 6),
        "mip_node_count": None if getattr(result, "mip_node_count", None) is None else int(result.mip_node_count),
        "mip_gap": None if getattr(result, "mip_gap", None) is None else float(result.mip_gap),
        "mip_dual_bound": None if getattr(result, "mip_dual_bound", None) is None else float(result.mip_dual_bound),
        "solution_vertices": solution,
        "planted_vertices": ",".join(map(str, planted_sorted)),
        "edges": ";".join(",".join(map(str, e)) for e in edges),
    }


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--output', default='data/milp_attack_results.csv')
    p.add_argument('--cases', default='80:3:8001,128:3:12801,160:3:16001,192:3:19201,224:3:22401,256:3:25601,128:4:12804')
    p.add_argument('--time-limit', type=float, default=20.0)
    a=p.parse_args()
    specs=[]
    for part in a.cases.split(','):
        n,d,s=(int(x) for x in part.split(':'))
        specs.append((n,d,s))
    rows=[]
    path=Path(a.output); path.parent.mkdir(parents=True,exist_ok=True)
    fieldnames=None
    for n,d,s in specs:
        print(f"Running n={n} degree={d} seed={s} limit={a.time_limit}s", flush=True)
        row=solve_instance(n,d,s,a.time_limit)
        rows.append(row)
        if fieldnames is None: fieldnames=list(row.keys())
        with path.open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=fieldnames); w.writeheader(); w.writerows(rows)
        print({k:row[k] for k in ('n','degree','solver_status','valid_solution_returned','elapsed_seconds','mip_node_count','mip_gap','solver_message')}, flush=True)
    summary={
        'solver':'SciPy scipy.optimize.milp using HiGHS',
        'model':'binary z_i; for every hyperedge e, sum(z_i for i in e)=2',
        'time_limit_seconds_per_case':a.time_limit,
        'cases':[{k:r[k] for k in ('n','degree','seed','solver_status','valid_solution_returned','elapsed_seconds','mip_node_count','mip_gap','solver_message')} for r in rows],
        'warning':'Small finite experiments only; one solver and limited instances. No complexity lower bound.'
    }
    path.with_suffix('.summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')

if __name__=='__main__': main()
