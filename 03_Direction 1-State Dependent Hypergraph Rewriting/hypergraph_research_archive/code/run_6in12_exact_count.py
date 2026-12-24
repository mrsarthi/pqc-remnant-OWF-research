#!/usr/bin/env python3
"""Prepare and run a complete GF(2)-filtered exact solution count for 6-in-12."""
from __future__ import annotations
import json, subprocess, time, shutil, os
from pathlib import Path
from gf2_attack import gf2_affine_basis
from planted_balanced_k2k import generate_instance

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
CODE = ROOT / 'code'
n, K, degree, seed, switches = 48, 12, 6, 120048, 24000
edges, planted, succ, rejected = generate_instance(n, K, degree, seed, switches)
rank, offset, basis = gf2_affine_basis(n, edges, parity=0)
if offset != 0:
    raise RuntimeError('Expected homogeneous parity system for even R=6')
# Each exact 6-in-12 solution satisfies A z = 0 over GF(2).
instance_path = DATA / '6in12_n48_gf2_instance.txt'
with instance_path.open('w', encoding='utf-8') as f:
    f.write(f'{n} {len(edges)} {len(basis)} 6\n')
    f.write(' '.join(str(x) for x in basis) + '\n')
    masks = [sum(1 << v for v in e) for e in edges]
    f.write(' '.join(str(x) for x in masks) + '\n')

source = CODE / 'exact_gf2_count_cpp.cpp'
if shutil.which('g++'):
    binary = CODE / 'exact_gf2_count_cpp'
    compile_cmd = ['g++', '-O3', '-march=native', '-std=c++20', str(source), '-o', str(binary)]
    subprocess.run(compile_cmd, check=True)
    run_cmd = [str(binary), str(instance_path)]
elif shutil.which('clang++'):
    binary = CODE / 'exact_gf2_count_cpp'
    compile_cmd = ['clang++', '-O3', '-march=native', '-std=c++20', str(source), '-o', str(binary)]
    subprocess.run(compile_cmd, check=True)
    run_cmd = [str(binary), str(instance_path)]
elif shutil.which('cl'):
    binary = CODE / 'exact_gf2_count_cpp.exe'
    compile_cmd = ['cl', '/nologo', '/O2', '/std:c++20', str(source), f'/Fe:{binary}']
    subprocess.run(compile_cmd, check=True, cwd=CODE)
    run_cmd = [str(binary), str(instance_path)]
else:
    raise RuntimeError('Need a C++20 compiler: g++, clang++, or MSVC cl')
t0 = time.perf_counter()
proc = subprocess.run(run_cmd, check=True, capture_output=True, text=True)
elapsed = time.perf_counter() - t0
planted_mask = sum(1 << v for v in planted)
solutions = [int(line.split('=',1)[1]) for line in proc.stdout.splitlines() if line.startswith('solution_mask=')]
result = {
    'model': 'planted 6-in-12 exact cardinality CSP, regular degree 6, local-switch generator',
    'n': n, 'K': K, 'R': 6, 'degree': degree, 'm_edges': len(edges),
    'seed': seed, 'successful_switches': succ, 'rejected_switches': rejected,
    'gf2_rank': rank, 'gf2_nullity': len(basis), 'enumerated_candidates': 1 << len(basis),
    'exact_solution_count': int(proc.stdout.split('exact_solutions=')[1].splitlines()[0]),
    'planted_assignment_mask': planted_mask,
    'complement_mask': ((1 << n) - 1) ^ planted_mask,
    'planted_and_complement_in_solutions': planted_mask in solutions and (((1 << n)-1)^planted_mask) in solutions,
    'elapsed_seconds_including_process_start': round(elapsed, 6),
    'compiler': 'g++ -O3 -march=native -std=c++20',
    'stdout': proc.stdout,
    'stderr': proc.stderr,
    'warning': 'Exhaustive only within the GF(2) affine solution space; exact cardinality verified on all edges. Does not prove hardness for larger n.'
}
(DATA / '6in12_n48_exact_solution_count.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
print(json.dumps(result, indent=2))
