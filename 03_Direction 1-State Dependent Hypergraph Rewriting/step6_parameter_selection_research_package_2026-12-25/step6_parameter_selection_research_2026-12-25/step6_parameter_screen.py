#!/usr/bin/env python3
"""Reproduce the Step 6 asymptotic parameter screen (standard library only)."""
import csv, math, argparse

def H2(x):
    if x <= 0 or x >= 1: return 0.0
    return -x*math.log2(x)-(1-x)*math.log2(1-x)

def gv_delta(ell):
    target=1.0/ell
    lo,hi=1e-15,0.5-1e-15
    for _ in range(200):
        mid=(lo+hi)/2
        if H2(mid)<target: lo=mid
        else: hi=mid
    return (lo+hi)/2

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--lambda-list', default='128,192,256')
    ap.add_argument('--ell-list', default='2,4,8')
    ap.add_argument('--isd-exponent', type=float, default=0.058326,
                    help='Published asymptotic quantum full-distance ISD exponent per code bit; only screened for ell=2.')
    args=ap.parse_args()
    for lam in map(int,args.lambda_list.split(',')):
      k=2*lam
      for ell in map(int,args.ell_list.split(',')):
        if k%ell: continue
        n=k//ell; delta=gv_delta(ell)
        q=1<<ell
        isd=(args.isd_exponent*k if ell==2 else None)
        print(f'lambda_floor={lam:3d} ell={ell:2d} q={q:<8d} n={n:<5d} k={k:<5d} '
              f'A_bytes={k*k//8:<9d} adds/round={n*k:<10d} GV_wt={k*delta:8.2f} '
              f'ISD_bits={isd if isd is not None else "not-estimated":>15}')
    for target in (128,192,256):
      k=math.ceil(target/args.isd_exponent)
      if k%2: k+=1
      print(f'ISD_target={target} bits -> ell=2: n={k//2}, k={k}, '
            f'A_bytes={k*k//8}, estimated_exponent={args.isd_exponent*k:.3f}')
if __name__=='__main__': main()
