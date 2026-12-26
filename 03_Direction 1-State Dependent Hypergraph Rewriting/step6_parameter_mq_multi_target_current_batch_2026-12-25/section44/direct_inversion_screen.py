#!/usr/bin/env python3
"""Parameter screen for the affine-subspace Grover inverse attack.

Given y in the image of F_A, solve A0 b = -y mod 2 first. If A0 has
full row rank n, this leaves an affine search domain of dimension k-n.
Grover then searches that domain using the full modular equation as predicate.
The 0.462*n quantum MQ estimate is listed only for ell=2 and is conditional
on the strong semi-regularity hypotheses in Faugere et al. (2017).
"""
import csv, math
from pathlib import Path
OUT=Path(__file__).resolve().parent


def ceildiv(a,b): return (a+b-1)//b


def main():
    rows=[]
    baseline={'ell':2,'n':128,'k':256,'label':'earlier k=256 baseline'}
    rows.append(baseline)
    prior={2:1133,3:890,4:797,6:712,8:670}
    for ell,n in prior.items():
        rows.append({'ell':ell,'n':n,'k':ell*n,'label':'previous 128-bit directional-ISD screen'})
    for r in rows:
        ell,n,k=r['ell'],r['n'],r['k']
        rem=k-n
        r.update({
            'residual_search_bits':rem,
            'grover_work_exponent_bits':rem/2,
            'quantum_MQ_0462_exponent_if_ell2_and_strong_semiregular':0.462*n if ell==2 else '',
            'matrix_A_bytes_explicit':(k*k+7)//8,
            'matrix_A_KiB_explicit':k*k/8192,
        })
    with (OUT/'direct_inversion_candidate_screen.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

    thresholds=[]
    for ell in [2,3,4,6,8]:
        n=ceildiv(256,ell-1)
        k=ell*n
        thresholds.append({
            'ell':ell,'minimum_n_for_128bit_Grover_screen':n,'k':k,
            'residual_bits':n*(ell-1),'Grover_exponent_bits':n*(ell-1)/2,
            'explicit_A_bytes':(k*k+7)//8,'explicit_A_KiB':(k*k+7)/8192,
        })
    with (OUT/'direct_inversion_128bit_thresholds.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(thresholds[0].keys()));w.writeheader();w.writerows(thresholds)

    mq_n=math.ceil(128/0.462)
    mq={'ell':2,'n_min_for_128bit_conditional_MQ_screen':mq_n,'k':2*mq_n,
        'MQ_exponent_bits':0.462*mq_n,'Grover_exponent_bits':mq_n/2,
        'explicit_A_bytes':((2*mq_n)**2+7)//8,'explicit_A_KiB':((2*mq_n)**2+7)/8192}
    with (OUT/'conditional_quantum_MQ_threshold.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(mq.keys()));w.writeheader();w.writerow(mq)

    # Birthday/union bound for repeated low-bit y0 among M independent uniform targets.
    coll=[]
    for n in [128,256,512,1024]:
        for Mlabel,M in [('n',n),('n^2',n*n),('2^20',1<<20)]:
            expected=M*(M-1)/(2**(n+1))
            coll.append({'n':n,'M_label':Mlabel,'M':M,
                         'expected_equal_y0_pairs':expected,
                         'union_bound_any_collision':min(1.0,expected)})
    with (OUT/'low_bit_target_collision_screen.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(coll[0].keys()));w.writeheader();w.writerows(coll)

    print('Candidate screen:')
    for r in rows: print(r)
    print('Grover thresholds:')
    for r in thresholds: print(r)
    print('Conditional MQ threshold:',mq)

if __name__=='__main__': main()
