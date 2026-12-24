#!/usr/bin/env python3
"""Generate a uniform simple regular planted instance and exhaust its GF(2) affine space."""
from __future__ import annotations
import argparse, json, shutil, subprocess, time
from pathlib import Path
from gf2_attack import gf2_affine_basis
from planted_regular_k_in_2k import generate_instance

ROOT=Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--n',type=int,default=24)
    p.add_argument('--K',type=int,default=12)
    p.add_argument('--degree',type=int,default=5)
    p.add_argument('--seed',type=int,default=2026122424)
    p.add_argument('--output',default='data/uniform_regular_6in12_L5_exact_count.json')
    a=p.parse_args()
    edges,planted,meta=generate_instance(a.n,a.K,a.degree,a.seed)
    rank,offset,basis=gf2_affine_basis(a.n,edges,parity=(a.K//2)%2)
    inst=ROOT/'data'/f'uniform_regular_L{a.degree}_n{a.n}_instance.txt'
    masks=[sum(1<<v for v in e) for e in edges]
    with inst.open('w') as f:
        f.write(f'{a.n} {len(edges)} {len(basis)} {a.K//2}\n')
        f.write(' '.join(map(str,basis))+'\n')
        f.write(' '.join(map(str,masks))+'\n')
    source=ROOT/'code'/'exact_gf2_count_cpp.cpp'
    if not shutil.which('g++'):
        raise RuntimeError('g++ is needed for this exact count')
    binary=ROOT/'code'/'exact_gf2_count_cpp'
    subprocess.run(['g++','-O3','-march=native','-std=c++20',str(source),'-o',str(binary)],check=True)
    t0=time.perf_counter()
    proc=subprocess.run([str(binary),str(inst)],check=True,capture_output=True,text=True)
    elapsed=time.perf_counter()-t0
    sol=[int(x.split('=',1)[1]) for x in proc.stdout.splitlines() if x.startswith('solution_mask=')]
    plantmask=sum(1<<v for v in planted)
    count=int(proc.stdout.split('exact_solutions=')[1].splitlines()[0])
    compmask=((1<<a.n)-1)^plantmask
    planted_valid=all(sum(v in planted for v in e)==a.K//2 for e in edges)
    complement_valid=all(sum(v not in planted for v in e)==a.K//2 for e in edges)
    result={**meta,'gf2_rank':rank,'gf2_nullity':len(basis),'candidates_enumerated':1<<len(basis),
            'exact_solution_count':count,'planted_and_complement_valid_by_direct_constraint_check':planted_valid and complement_valid,
            'elapsed_seconds':round(elapsed,6),'instance_file':inst.name,'stdout':proc.stdout,
            'warning':'Exact for this finite instance only; not an asymptotic hardness result.'}
    out=ROOT/a.output
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
if __name__=='__main__': main()
