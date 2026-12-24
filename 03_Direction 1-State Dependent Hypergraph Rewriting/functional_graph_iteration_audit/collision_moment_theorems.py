#!/usr/bin/env python3
"""Exact mean/variance of C2 and exact mean of C4 for the binary subset-sum map.

F_A(b) = -A b mod q, with b in {0,1}^k, q=2^ell, N=q^n=2^k,
A uniform in (Z/qZ)^(n x k), and k=n*ell.
"""
from __future__ import annotations
import argparse, json, math
from fractions import Fraction
from pathlib import Path


def exact_parameters(n: int, ell: int):
    k=n*ell; q=1<<ell; N=1<<k
    # Weighted signed-kernel sums used by Var(C2).
    S1=sum(math.comb(k,w)*(2**(w-1))*(2**(2*(k-w))) for w in range(1,k+1))
    S2=sum(math.comb(k,w)*math.comb(2**(w-1),2)*(2**(2*(k-w))) for w in range(1,k+1))
    mean_c2=Fraction(N-1,2)
    var_c2=Fraction(N-1,N**2)*S1 + Fraction(2*(2**n-1),N**2)*S2
    var_c2_random=Fraction(math.comb(N,2),1)*(Fraction(1,N)-Fraction(1,N**2))

    total_affine_planes=Fraction(N*(N-1)*(N-2),24)
    p1=Fraction(N*(3**k-2**(k+1)+1),8)
    p2=total_affine_planes-p1
    c4=Fraction(math.comb(N,4)-int(total_affine_planes),N**3) + p1/Fraction(N**2,1) + p2*Fraction(2**n,N**3)
    c4_random=Fraction(math.comb(N,4),N**3)
    return {
        'n':n,'ell':ell,'k':k,'q':q,'N':N,
        'mean_C2_exact':str(mean_c2),'mean_C2':float(mean_c2),
        'Var_C2_exact':str(var_c2),'Var_C2':float(var_c2),'SD_C2':math.sqrt(float(var_c2)),
        'random_mapping_Var_C2_exact':str(var_c2_random),'random_mapping_Var_C2':float(var_c2_random),
        'random_mapping_SD_C2':math.sqrt(float(var_c2_random)),
        'SD_ratio_to_random':math.sqrt(float(var_c2/var_c2_random)),
        'sum_wd2_exact':str(S1),'sum_same_support_pair_products_exact':str(S2),
        'affine_plane_count_exact':str(total_affine_planes),
        'type_I_integer_parallelogram_count_exact':str(p1),
        'type_II_2adic_rank3_count_exact':str(p2),
        'EC4_exact':str(c4),'EC4':float(c4),
        'random_mapping_EC4_exact':str(c4_random),'random_mapping_EC4':float(c4_random),
        'EC4_ratio_to_random':float(c4/c4_random),
    }


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--settings',default='1,3;2,2;2,4;3,4;4,4;2,8;4,5;2,10;2,11')
    ap.add_argument('--out',default='collision_moment_theory_results.json')
    args=ap.parse_args()
    rows=[]
    for item in args.settings.split(';'):
        n,ell=map(int,item.split(','))
        if n*ell<2 or ell<1: raise ValueError(item)
        row=exact_parameters(n,ell); rows.append(row)
        print(json.dumps({k:v for k,v in row.items() if 'exact' not in k and 'sum_' not in k},indent=2))
    result={'metadata':{'map':'F_A(b)=-A b mod 2^ell','domain':'b in {0,1}^k','A_distribution':'uniform independent entries','formula_status':'exact algebraic derivations for C2 and C4'},'results':rows}
    Path(args.out).write_text(json.dumps(result,indent=2))
    print('wrote',args.out)

if __name__=='__main__': main()
