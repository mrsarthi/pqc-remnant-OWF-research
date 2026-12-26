#!/usr/bin/env python3
"""Replicated near-optimal-gamma finite MQ semi-regularity diagnostic.

For ten independent n=m=30 candidate-derived systems and ten planted random-MQ
controls, sample 10,000 variable-specialization prefixes per system. Fix 25
variables and leave 5: gamma=1/6 ~= 0.1667, close to the 0.17 parameter used
by the 2017 QuantumBooleanSolve analysis.

For each sampled prefix, test whether 1 is in the degree-2 Boolean Macaulay
row span; for failures, count roots directly and, if inconsistent, test a
degree-3 certificate. This is evidence about sampled finite instances only.
It is not a proof of 0.17-strong semi-regularity, and no 0.462n attack cost is
assigned to F_A until the asymptotic condition is established.
"""
import csv, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from multi_target_mq_audit import (
    random_full_rank_matrix, kernel_basis, direct_output, vec_to_bits,
    target_polynomials, particular_solution,
)

OUT=Path(__file__).resolve().parent
N=30; K=60; FIX=25; FREE=5; SAMPLES=10000
SEEDS=[20261230,20261231]
MON_TRUTH=[]
for mon in range(1<<FREE):
    t=0
    for z in range(1<<FREE):
        if (z&mon)==mon: t |= 1<<z
    MON_TRUTH.append(t)


def specialize_row(poly,prefix):
    row=0; mask=(1<<FIX)-1
    for mon,c in poly.items():
        fixed=mon&mask
        if (prefix&fixed)==fixed:
            row ^= 1 << (mon>>FIX)
    return row


def in_span_one(rows):
    basis=[0]*(1<<FREE)
    for row in rows:
        x=row
        while x:
            p=x.bit_length()-1
            if basis[p]: x ^= basis[p]
            else: basis[p]=x; break
    x=1
    while x:
        p=x.bit_length()-1
        if basis[p]: x ^= basis[p]
        else: return False
    return True


def multiply_bool(poly,t):
    out=0; x=poly
    while x:
        bit=x&-x; mon=bit.bit_length()-1
        out ^= 1 << (mon|t); x ^= bit
    return out


def d3_certificate(rows):
    return in_span_one(rows + [multiply_bool(r,1<<j) for r in rows for j in range(FREE)])


def root_count(rows):
    bad=0
    for row in rows:
        truth=0; x=row
        while x:
            bit=x&-x; m=bit.bit_length()-1
            truth ^= MON_TRUTH[m]; x ^= bit
        bad |= truth
    return (1<<FREE)-bad.bit_count()


def random_control(rng):
    zstar=rng.getrandbits(N); polys=[]
    for _ in range(N):
        p={}
        for a in range(N):
            if rng.getrandbits(1): p[1<<a]=1
        for a in range(N):
            for b in range(a+1,N):
                if rng.getrandbits(1): p[(1<<a)|(1<<b)]=1
        val=0
        for mon,c in p.items():
            if (zstar&mon)==mon: val ^= c
        if val: p[0]=1
        polys.append(p)
    return polys,zstar


def evaluate_family(label,polys,planted_prefix,rng,seed):
    prefixes=[rng.getrandbits(FIX) for _ in range(SAMPLES)]
    prefixes[0]=planted_prefix
    no_d2=roots=bad_d3=bad_gt3=0
    root_sum=0
    for prefix in prefixes:
        rows=[specialize_row(p,prefix) for p in polys]
        if not in_span_one(rows):
            no_d2 += 1
            nr=root_count(rows); root_sum += nr
            if nr:
                roots += 1
            elif d3_certificate(rows):
                bad_d3 += 1
            else:
                bad_gt3 += 1
    return {
        'family':label,'seed':seed,'n':N,'m':N,'fixed_variables':FIX,
        'free_variables':FREE,'gamma':FREE/N,'sampled_prefixes':SAMPLES,
        'no_degree2_certificate_prefixes':no_d2,
        'no_degree2_certificate_fraction':no_d2/SAMPLES,
        'no_certificate_prefixes_with_roots':roots,
        'inconsistent_prefixes_needing_degree3':bad_d3,
        'inconsistent_prefixes_needing_degree4plus_or_unresolved':bad_gt3,
        'sampled_roots_counted':root_sum,
        'planted_prefix_included':True,
    }


def main():
    rows=[]
    for seed in SEEDS:
        rng=random.Random(seed)
        A0,rr,piv,transform=random_full_rank_matrix(rng,N,K)
        A1=[rng.getrandbits(K) for _ in range(N)]
        V=kernel_basis(rr,piv,K)
        bstar=rng.getrandbits(K)
        target=direct_output(A0,A1,bstar,N,K)
        y0,y1=vec_to_bits(target)
        _,candidate=target_polynomials(A0,A1,rr,piv,transform,V,y0,y1,N,K)
        b0=particular_solution(rr,piv,transform,y0)
        diff=bstar^b0
        free_cols=[j for j in range(K) if j not in set(piv)]
        zstar=sum(1<<a for a,col in enumerate(free_cols) if (diff>>col)&1)
        cand=evaluate_family('structured_A0_A1_reduced',candidate,zstar&((1<<FIX)-1),rng,seed)
        control,z_control=random_control(rng)
        ctrl=evaluate_family('uniform_random_planted_MQ_control',control,z_control&((1<<FIX)-1),rng,seed)
        rows.extend([cand,ctrl])
        print(cand,flush=True); print(ctrl,flush=True)
    out=OUT/'strong_semireg_near_optimal_replicates.csv'
    with out.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)

    # Aggregate candidate and control sample counts.
    aggregate=[]
    for fam in ['structured_A0_A1_reduced','uniform_random_planted_MQ_control']:
        group=[r for r in rows if r['family']==fam]
        total=sum(r['sampled_prefixes'] for r in group)
        failures=sum(r['no_degree2_certificate_prefixes'] for r in group)
        aggregate.append({'family':fam,'independent_systems':len(group),'sampled_prefixes_total':total,
                          'no_degree2_certificate_total':failures,
                          'no_degree2_certificate_fraction':failures/total,
                          'prefixes_with_roots':sum(r['no_certificate_prefixes_with_roots'] for r in group),
                          'inconsistent_degree3':sum(r['inconsistent_prefixes_needing_degree3'] for r in group),
                          'inconsistent_degree4plus_or_unresolved':sum(r['inconsistent_prefixes_needing_degree4plus_or_unresolved'] for r in group)})
    with (OUT/'strong_semireg_near_optimal_replicates_summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(aggregate[0].keys()));w.writeheader();w.writerows(aggregate)
    print('AGGREGATE',aggregate)

if __name__=='__main__': main()
