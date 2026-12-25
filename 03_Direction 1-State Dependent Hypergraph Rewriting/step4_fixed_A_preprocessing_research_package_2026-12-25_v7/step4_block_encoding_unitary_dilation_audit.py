#!/usr/bin/env python3
"""Tiny exact/numerical checks for deterministic-map block encoding identities.

For f:[N]->[N], define P[y,x]=1 iff y=f(x). The script verifies:
  P P^T = diag(fiber counts),
  nonzero singular values are sqrt(fiber counts),
  <+| on retained input after reversible evaluation yields P/sqrt(N).
This is an identity checker, not a proposed efficient block encoding: the
simple construction has normalization sqrt(N), which is exponentially bad
in k=log2(N).
"""
from __future__ import annotations
import argparse, csv, random
import numpy as np

def make_candidate(n,ell,A):
 k=n*ell;N=1<<k;mask=(1<<ell)-1;xs=np.arange(N,dtype=np.uint64);out=np.zeros(N,dtype=np.uint64)
 for r in range(n):
  acc=np.zeros(N,dtype=np.int64)
  for j,a in enumerate(A[r]):
   if a: acc-=(((xs>>j)&1).astype(np.int64)*a)
  out|=(acc&mask).astype(np.uint64)<<(r*ell)
 return out.astype(np.int64)

def test_map(f,label):
 N=len(f);P=np.zeros((N,N),dtype=np.float64)
 P[f,np.arange(N)]=1.0
 counts=np.bincount(f,minlength=N)
 lhs=P@P.T
 rhs=np.diag(counts.astype(float))
 pp_err=float(np.max(np.abs(lhs-rhs)))
 sv=np.linalg.svd(P,compute_uv=False)
 expected=np.sqrt(np.sort(counts[counts>0])[::-1])
 sv_nonzero=sv[sv>1e-9]
 sv_err=float(np.max(np.abs(np.sort(sv_nonzero)[::-1]-expected)))
 # Verify the projected forward evaluator identity on a random vector.
 rng=np.random.default_rng(42);psi=rng.normal(size=N)+1j*rng.normal(size=N)
 psi=psi/np.linalg.norm(psi)
 via_matrix=P@psi/np.sqrt(N)
 via_eval=np.zeros(N,dtype=np.complex128)
 for x in range(N): via_eval[f[x]] += psi[x]/np.sqrt(N)
 proj_err=float(np.max(np.abs(via_matrix-via_eval)))
 return dict(map_type=label,N=N,k=int(np.log2(N)),rank=int(np.count_nonzero(counts)),
             max_fiber=int(counts.max()),operator_norm=float(np.sqrt(counts.max())),
             min_nonzero_singular=float(sv_nonzero.min()),
             ppT_identity_max_error=pp_err,svd_fiber_formula_max_error=sv_err,
             uniform_projection_identity_max_error=proj_err,
             naive_block_encoding_alpha=float(np.sqrt(N)),basis_state_success_prob=1/N)

def main():
 rows=[]
 # Hand-check several arbitrary finite maps, including collisions and a permutation.
 tests=[('constant',np.zeros(16,dtype=np.int64)),
        ('identity',np.arange(16,dtype=np.int64)),
        ('cycle',np.roll(np.arange(16,dtype=np.int64),1)),
        ('random_fixed_zero',None)]
 rng=np.random.default_rng(20261225);g=rng.integers(0,16,size=16,dtype=np.int64);g[0]=0;tests[-1]=('random_fixed_zero',g)
 for label,f in tests: rows.append(test_map(f,label))
 # A small genuine candidate map.
 A=[[3,7,2,5,1,6,4,3],[5,2,7,1,6,3,4,2]]
 fc=make_candidate(2,2,A)
 rows.append(test_map(fc,'candidate_n2_ell2'))
 out='/mnt/data/step4_block_encoding_unitary_dilation_checks.csv'
 with open(out,'w',newline='') as h:
  w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 for r in rows:
  print(r['map_type'],'rank',r['rank'],'/',r['N'],'max_fiber',r['max_fiber'],'errors',r['ppT_identity_max_error'],r['svd_fiber_formula_max_error'],r['uniform_projection_identity_max_error'])
 print('wrote',out)
if __name__=='__main__':main()
