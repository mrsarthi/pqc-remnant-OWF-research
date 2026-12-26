#!/usr/bin/env python3
"""Sample degree-2 specialization certificates near gamma=0.17.

n=m=30, fix 25 variables, leave 5 (gamma=1/6 ~= 0.1667), which is the
nearest convenient integer ratio to the gamma=0.17 optimum in Faugere et al.
For each family, sample 20,000 prefixes and test whether 1 lies in the span
of the specialized quadratic equations (degree-2 Boolean Macaulay check).
A failed degree-2 certificate is counted conservatively as 'not certified at
predicted degree': it may be a genuine root or require a higher witness degree.
This is only finite diagnostic evidence; it does NOT establish strong
semi-regularity or justify the 0.462n algorithm for the structured family.
"""
import csv, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from multi_target_mq_audit import (
    random_full_rank_matrix, kernel_basis, direct_output, vec_to_bits,
    target_polynomials, particular_solution,
)

OUT=Path(__file__).resolve().parent
N=30; K=60; FIX=25; FREE=5; SAMPLES=20000; SEED=20261228


def specialize_row(poly, prefix):
    row=0
    fixedmask=(1<<FIX)-1
    for monomial, coeff in poly.items():
        fixed=monomial & fixedmask
        if (prefix & fixed) == fixed:
            row ^= 1 << (monomial >> FIX)
    return row


def constant_in_span(rows):
    basis=[0]*(1<<FREE)
    for row in rows:
        x=row
        while x:
            p=x.bit_length()-1
            if basis[p]: x ^= basis[p]
            else:
                basis[p]=x; break
    x=1
    while x:
        p=x.bit_length()-1
        if basis[p]: x ^= basis[p]
        else: return False
    return True


def multiply_boolean(poly, multiplier):
    out=0
    x=poly
    while x:
        bit=x & -x
        monomial=bit.bit_length()-1
        out ^= 1 << (monomial | multiplier)
        x ^= bit
    return out


def witness_degree3_certificate(rows):
    expanded=list(rows)
    for multiplier in [1<<i for i in range(FREE)]:
        expanded.extend(multiply_boolean(row,multiplier) for row in rows)
    return constant_in_span(expanded)


def root_count_from_rows(rows):
    # Truth-table masks: bit z is set exactly when a monomial evaluates to 1.
    monomial_truth=[]
    for monomial in range(1<<FREE):
        truth=0
        for z in range(1<<FREE):
            if (z & monomial)==monomial:
                truth |= 1<<z
        monomial_truth.append(truth)
    nonzero_union=0
    for row in rows:
        truth=0
        x=row
        while x:
            bit=x & -x
            monomial=bit.bit_length()-1
            truth ^= monomial_truth[monomial]
            x ^= bit
        nonzero_union |= truth
    return (1<<FREE)-nonzero_union.bit_count()


def random_control(rng):
    zstar=rng.getrandbits(N)
    polys=[]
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


def sample_family(label, polys, planted_prefix, rng):
    prefixes=[rng.getrandbits(FIX) for _ in range(SAMPLES)]
    prefixes[0]=planted_prefix
    fail=0; fail_roots=0; fail_no_roots_d3=0; total_roots=0
    for prefix in prefixes:
        rows=[specialize_row(p,prefix) for p in polys]
        roots=root_count_from_rows(rows)
        total_roots += roots
        if not constant_in_span(rows):
            fail += 1
            if roots:
                fail_roots += 1
            elif witness_degree3_certificate(rows):
                fail_no_roots_d3 += 1
    return {
        'family':label,'n':N,'m':N,'fixed_variables':FIX,'free_variables':FREE,
        'gamma':FREE/N,'sampled_prefixes':SAMPLES,
        'degree2_certificate_count':SAMPLES-fail,
        'no_degree2_certificate_count':fail,
        'no_degree2_certificate_fraction':fail/SAMPLES,
        'no_degree2_certificate_prefixes_with_roots':fail_roots,
        'no_degree2_certificate_prefixes_inconsistent_degree3':fail_no_roots_d3,
        'sampled_root_count_total':total_roots,
        'planted_prefix_included':True,'rng_seed':SEED,
    }


def Mfunc(x):
    return -x + 0.5 + 0.5*math.sqrt(2*x*x-10*x-1+2*(x+2)*math.sqrt(x*(x+2)))


def main():
    rng=random.Random(SEED)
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
    # z coordinates are laid out over n=30 bits; first FIX bits are specialized.
    planted_prefix=zstar & ((1<<FIX)-1)
    cand=sample_family('structured_A0_A1_reduced',candidate,planted_prefix,rng)

    control,z_control=random_control(rng)
    ctrl=sample_family('uniform_random_planted_MQ_control',control,z_control & ((1<<FIX)-1),rng)
    rows=[cand,ctrl]
    with (OUT/'strong_semireg_near_optimal_sample.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)

    gamma=FREE/N; alpha=1.0; D=Mfunc(alpha/gamma)
    F=-gamma*math.log2(D**D*(1-D)**(1-D))
    exponent=1-2*gamma+2*F
    bound=2**(exponent*N)
    with (OUT/'strong_semireg_near_optimal_bound.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['n','gamma','D','F_alpha_gamma','bad_prefix_bound_exponent','bad_prefix_bound_count_at_epsilon0','prefix_domain_size']);w.writeheader()
        w.writerow({'n':N,'gamma':gamma,'D':D,'F_alpha_gamma':F,'bad_prefix_bound_exponent':exponent,'bad_prefix_bound_count_at_epsilon0':bound,'prefix_domain_size':2**FIX})
    print(rows)
    print({'gamma':gamma,'D':D,'F':F,'bound_exp':exponent,'bound_count':bound,'domain':2**FIX})

if __name__=='__main__':main()
