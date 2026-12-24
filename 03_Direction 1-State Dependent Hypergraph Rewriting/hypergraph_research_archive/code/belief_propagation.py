#!/usr/bin/env python3
"""Belief-propagation attack on balanced R-in-K planted regular CSPs.

Messages are Bernoulli probabilities on variable-to-factor and
factor-to-variable directed incidences. This is an exploratory attack harness,
not a proof-quality solver. No planted assignment is used by the BP algorithm;
it is used only after the run to score correlation and validity.
"""
from __future__ import annotations
import argparse, csv, json, math, random, time
from pathlib import Path
import numpy as np
from planted_regular_k_in_2k import generate_instance


def _poly_coeffs(probs: np.ndarray, upto: int) -> np.ndarray:
    """Return probabilities for sums 0..upto of independent Bernoulli vars."""
    dp = np.zeros(upto + 1, dtype=float)
    dp[0] = 1.0
    used = 0
    for p in probs:
        nxt = np.zeros_like(dp)
        nxt += dp * (1.0 - p)
        if used + 1 <= upto:
            nxt[1:] += dp[:-1] * p
        dp = nxt
        used += 1
    return dp


def run_bp(n: int, K: int, degree: int, seed: int, *,
           max_iter: int = 1000, damping: float = 0.5,
           init_noise: float = 0.03, tolerance: float = 1e-10):
    edges, planted, meta = generate_instance(n, K, degree, seed)
    R = K // 2
    # Directed incidences are indexed by edge position in the flattened arrays.
    edge_of = []
    var_of = []
    var_inc = [[] for _ in range(n)]
    edge_inc = []
    for a, edge in enumerate(edges):
        ids = []
        for v in edge:
            idx = len(var_of)
            var_of.append(v); edge_of.append(a); ids.append(idx)
            var_inc[v].append(idx)
        edge_inc.append(ids)
    var_of = np.asarray(var_of, dtype=np.int32)
    E = len(var_of)
    rng = np.random.default_rng(seed ^ 0xB17B17)
    v2f = np.clip(0.5 + rng.uniform(-init_noise, init_noise, size=E), 1e-9, 1-1e-9)
    f2v = np.full(E, 0.5, dtype=float)
    converged = False
    max_delta = float('inf')
    t0 = time.perf_counter()
    for it in range(1, max_iter + 1):
        new_f2v = np.empty(E, dtype=float)
        for ids in edge_inc:
            vals = v2f[ids]
            for pos, idx in enumerate(ids):
                other = np.delete(vals, pos)
                dp = _poly_coeffs(other, R)
                p_sum_R_minus_1 = dp[R-1] if R-1 < len(dp) else 0.0
                p_sum_R = dp[R] if R < len(dp) else 0.0
                # Given x_i=1, others must sum R-1; given x_i=0, sum R.
                w1, w0 = p_sum_R_minus_1, p_sum_R
                den = w0 + w1
                new_f2v[idx] = 0.5 if den <= 1e-300 else w1 / den
        # Damping factor messages in probability coordinates.
        f2v = damping * f2v + (1.0 - damping) * new_f2v
        # Variable-to-factor cavity messages, calculated in log-odds.
        logits = np.log(np.clip(f2v, 1e-12, 1-1e-12) / np.clip(1-f2v, 1e-12, 1))
        new_v2f = np.empty(E, dtype=float)
        for v, ids in enumerate(var_inc):
            total = float(np.sum(logits[ids]))
            for idx in ids:
                z = total - logits[idx]
                if z >= 0:
                    p = 1.0 / (1.0 + math.exp(-min(z, 700)))
                else:
                    ez = math.exp(max(z, -700))
                    p = ez / (1.0 + ez)
                new_v2f[idx] = p
        max_delta = float(np.max(np.abs(new_v2f - v2f)))
        v2f = damping * v2f + (1.0 - damping) * new_v2f
        if max_delta < tolerance:
            converged = True
            break
    elapsed = time.perf_counter() - t0
    # Full variable marginals from all factor-to-variable messages.
    marg = np.empty(n, dtype=float)
    for v, ids in enumerate(var_inc):
        z = float(np.sum(np.log(np.clip(f2v[ids],1e-12,1-1e-12) / np.clip(1-f2v[ids],1e-12,1))))
        if z >= 0:
            marg[v] = 1.0/(1.0+math.exp(-min(z,700)))
        else:
            ez=math.exp(max(z,-700));marg[v]=ez/(1+ez)
    rounded = (marg >= 0.5).astype(np.int8)
    valid = all(int(np.sum(rounded[list(e)])) == R for e in edges)
    plant_vec = np.zeros(n,dtype=np.int8); plant_vec[list(planted)] = 1
    ham = int(np.sum(rounded != plant_vec))
    ham_comp = n-ham
    corr = max(ham,ham_comp)
    correlation = 1.0 - corr/n
    return {
        **meta, 'max_iter':max_iter, 'iterations':it, 'converged':converged,
        'max_delta':max_delta, 'damping':damping, 'init_noise':init_noise,
        'elapsed_seconds':round(elapsed,6), 'assignment_valid':bool(valid),
        'rounded_weight':int(np.sum(rounded)), 'hamming_to_plant':ham,
        'hamming_to_complement':ham_comp,
        'complement_invariant_overlap':round(float(correlation),6),
        'mean_abs_marginal_bias':round(float(np.mean(np.abs(marg-0.5))),8),
        'max_abs_marginal_bias':round(float(np.max(np.abs(marg-0.5))),8),
    }


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--K',type=int,default=12)
    p.add_argument('--degree',type=int,default=5)
    p.add_argument('--sizes',default='48,72,96')
    p.add_argument('--trials',type=int,default=3)
    p.add_argument('--seed-base',type=int,default=2026123000)
    p.add_argument('--max-iter',type=int,default=1000)
    p.add_argument('--damping',type=float,default=0.5)
    p.add_argument('--init-noise',type=float,default=0.03)
    p.add_argument('--output',default='data/bp_L5_6in12.csv')
    a=p.parse_args(); rows=[]
    for n in map(int,a.sizes.split(',')):
        for trial in range(a.trials):
            seed=a.seed_base+n*100+trial
            print(f'BP n={n} L={a.degree} seed={seed}',flush=True)
            row=run_bp(n,a.K,a.degree,seed,max_iter=a.max_iter,damping=a.damping,init_noise=a.init_noise)
            rows.append(row)
            print({k:row[k] for k in ('n','degree','seed','iterations','converged','assignment_valid','complement_invariant_overlap','mean_abs_marginal_bias','elapsed_seconds')},flush=True)
            path=Path(a.output);path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('w',newline='',encoding='utf-8') as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)
    Path(a.output).with_suffix('.summary.json').write_text(json.dumps({
      'algorithm':'sum-product belief propagation on factor graph',
      'uses_planted_assignment_during_attack':False,
      'warning':'BP is one attack baseline. Failure of BP is not proof of hardness.',
      'rows':len(rows)},indent=2),encoding='utf-8')

if __name__=='__main__': main()
