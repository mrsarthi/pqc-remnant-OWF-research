#!/usr/bin/env python3
"""Quantum branching + measurement-feedback pruning + collective coupling pilot.

This is a finite-dimensional, exact state-vector/quantum-instrument simulator.
It does not claim cryptographic security or simulate a physical quantum device.
"""
from __future__ import annotations
import csv, json, math, os, time, hashlib, platform
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
PLOTS = ROOT / "plots"
REPORTS = ROOT / "reports"
for p in (OUT, PLOTS, REPORTS): p.mkdir(parents=True, exist_ok=True)

K_BUCKETS = 4
QLOG = (1 << 20) - 1
SEED = 20261218
EPS = 1e-13


def splitmix64(x: int) -> int:
    x = (x + 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF
    z = x
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & 0xFFFFFFFFFFFFFFFF
    return z ^ (z >> 31)


def logistic_score(seed: int, t: int, idx: int, iterations: int = 5) -> int:
    """Public fixed-point logistic-map score; finite-precision and non-cryptographic."""
    z = splitmix64(seed ^ ((t + 1) * 0xD6E8FEB86659FD93) ^ (idx * 0xA0761D6478BD642F)) % (QLOG + 1)
    for _ in range(iterations):
        z = (4 * z * (QLOG - z)) // QLOG
    return int(z)


def balanced_rank_buckets(scores: np.ndarray, k: int) -> np.ndarray:
    """Assign equal-size buckets by score rank; ties broken by public index."""
    n = len(scores)
    order = np.lexsort((np.arange(n), scores))
    labels = np.empty(n, dtype=np.int16)
    for bucket, ids in enumerate(np.array_split(order, k)):
        labels[ids] = bucket
    return labels


def bucket_labels(dim: int, t: int, mode: str, seed: int = SEED, k: int = K_BUCKETS,
                  local_dim: int | None = None) -> np.ndarray:
    """Public, balanced mask labels. random is a seeded shuffled balanced control."""
    if mode == "fixed":
        if local_dim is None:
            # Static position-only cut for a single coined walker.
            return np.array([((i // 2) % k) for i in range(dim)], dtype=np.int16)
        # Static collective cut based on the sum of the two walker positions.
        out = np.empty(dim, dtype=np.int16)
        for i in range(dim):
            a, b = divmod(i, local_dim)
            out[i] = ((a // 2) + (b // 2)) % k
        return out
    if mode == "random":
        base = np.arange(dim, dtype=np.int64) % k
        rng = np.random.default_rng(seed + 1009*t + dim)
        return base[rng.permutation(dim)].astype(np.int16)
    if mode in ("chaotic", "joint"):
        scores = np.array([logistic_score(seed, t, i) for i in range(dim)], dtype=np.int64)
        return balanced_rank_buckets(scores, k)
    if mode == "separable":
        assert local_dim is not None
        local_a = bucket_labels(local_dim, t, "chaotic", seed ^ 0x1111, k)
        local_b = bucket_labels(local_dim, t, "chaotic", seed ^ 0x2222, k)
        out = np.empty(dim, dtype=np.int16)
        for i in range(dim):
            a, b = divmod(i, local_dim)
            out[i] = (int(local_a[a]) + int(local_b[b])) % k
        return out
    raise ValueError(mode)


def coin_hadamard() -> np.ndarray:
    return np.array([[1, 1], [1, -1]], dtype=np.complex128) / math.sqrt(2.0)


def coin_rotation(theta: float) -> np.ndarray:
    c, s = math.cos(theta/2), math.sin(theta/2)
    return np.array([[c, -s], [s, c]], dtype=np.complex128)


def single_walk_unitary(L: int, coin: np.ndarray | None = None) -> np.ndarray:
    """Coin first, then conditional shift on a cycle; basis index=2*x+c."""
    C = coin if coin is not None else coin_hadamard()
    d = 2*L
    U = np.zeros((d, d), dtype=np.complex128)
    for x in range(L):
        for c0 in range(2):
            col = 2*x + c0
            for c1 in range(2):
                xp = (x + (1 if c1 == 0 else -1)) % L
                U[2*xp + c1, col] += C[c1, c0]
    return U


def coin_only_unitary(L: int, theta: float) -> np.ndarray:
    R = coin_rotation(theta)
    V = np.zeros((2*L, 2*L), dtype=np.complex128)
    for x in range(L): V[2*x:2*x+2, 2*x:2*x+2] = R
    return V


def apply_single(U: np.ndarray, v: np.ndarray) -> np.ndarray:
    return U @ v


def pair_interaction_phase(L: int, chi: float) -> np.ndarray:
    d = 2*L
    phase = np.ones(d*d, dtype=np.complex128)
    if abs(chi) < 1e-15: return phase
    for a in range(d):
        xa = a // 2
        for b in range(d):
            xb = b // 2
            if xa == xb:
                phase[a*d+b] = np.exp(1j*chi)
    return phase


def apply_pair(U: np.ndarray, phase: np.ndarray, v: np.ndarray, d: int) -> np.ndarray:
    X = v.reshape(d, d)
    Y = U @ X @ U.T
    return (Y.reshape(-1) * phase)


def apply_feedback_single(v: np.ndarray, L: int, theta: float) -> np.ndarray:
    V = coin_only_unitary(L, theta)
    return V @ v


def apply_feedback_pair(v: np.ndarray, L: int, theta: float) -> np.ndarray:
    d = 2*L
    V1 = coin_only_unitary(L, theta)
    V2 = coin_only_unitary(L, -theta)
    X = v.reshape(d, d)
    return (V1 @ X @ V2.T).reshape(-1)


def measurement_probabilities(labels: np.ndarray, k: int, epsilon: float) -> np.ndarray:
    """Diagonal POVM: K_j=diag(sqrt(p(j|basis state))); sum_j K_j^†K_j=I."""
    if not (0.0 <= epsilon <= 1.0): raise ValueError(epsilon)
    P = np.full((k, labels.size), epsilon / (k-1), dtype=np.float64)
    P[labels, np.arange(labels.size)] = 1.0 - epsilon
    # For epsilon=1, selected bucket has zero probability and other buckets are uniform.
    return P


@dataclass
class Branch:
    state: np.ndarray  # unnormalized pure state; squared norm is branch probability
    record: tuple[int, ...]


@dataclass
class RunResult:
    success_mass: float
    failure_mass: float
    final_probs: np.ndarray
    surviving_branches: int
    branch_counts: list[int]
    record_entropy: float
    max_bond_rank: int
    mean_branch_entanglement: float
    mass_error: float


def schmidt_metrics(v: np.ndarray, d: int) -> tuple[int, float]:
    X = v.reshape(d, d)
    s = np.linalg.svd(X, compute_uv=False)
    p = s*s
    total = p.sum()
    if total <= EPS: return 0, 0.0
    p = p[p > 1e-12*total] / total
    rank = int(p.size)
    entropy = float(-np.sum(p*np.log2(p)))
    return rank, entropy


def run_instrument(v0: np.ndarray, *, L: int, steps: int, pair: bool,
                   score_mode: str = "chaotic", epsilon: float = 0.0,
                   keep_buckets: int = 3, feedback: bool = True,
                   chi: float = 0.0, seed: int = SEED,
                   feedback_angles: tuple[float, ...] = (0.0, math.pi/7, 2*math.pi/7, 3*math.pi/7)) -> RunResult:
    """Repeated unitary walk + K-outcome measurement instrument + feed-forward.

    Outcomes j < keep_buckets continue; other outcomes enter a terminal failure sink.
    All outcome probability mass is accounted for, so the full instrument is trace preserving.
    The reported survivor process is postselected (trace-decreasing).
    """
    K = K_BUCKETS
    d = 2*L
    D = d*d if pair else d
    U = single_walk_unitary(L)
    phase = pair_interaction_phase(L, chi) if pair else None
    branches = [Branch(v0.astype(np.complex128).copy(), tuple())]
    failure_mass = 0.0
    failure_count = 0
    branch_counts = [1]

    for t in range(steps):
        labels = bucket_labels(D, t, score_mode, seed, K, local_dim=d if pair else None)
        P = measurement_probabilities(labels, K, epsilon)
        sqrts = np.sqrt(P)
        new_branches: list[Branch] = []
        for br in branches:
            evolved = apply_pair(U, phase, br.state, d) if pair else apply_single(U, br.state)
            for j in range(K):
                vv = evolved * sqrts[j]
                mass = float(np.vdot(vv, vv).real)
                if mass <= 1e-25: continue
                if j < keep_buckets:
                    if feedback:
                        theta = feedback_angles[j]
                        vv = apply_feedback_pair(vv, L, theta) if pair else apply_feedback_single(vv, L, theta)
                    new_branches.append(Branch(vv, br.record + (j,)))
                else:
                    failure_mass += mass
                    failure_count += 1
        branches = new_branches
        branch_counts.append(len(branches))
        if not branches: break

    final_probs = np.zeros(D, dtype=np.float64)
    masses = []
    max_rank = 0
    ent_sum = ent_weight = 0.0
    for br in branches:
        probs = np.abs(br.state)**2
        final_probs += probs
        m = float(probs.sum())
        if m > EPS:
            masses.append(m)
            if pair:
                rank, ent = schmidt_metrics(br.state, d)
                max_rank = max(max_rank, rank)
                ent_sum += m*ent
                ent_weight += m
    success_mass = float(final_probs.sum())
    if masses and success_mass > EPS:
        q = np.array(masses, dtype=float) / success_mass
        record_entropy = float(-np.sum(q*np.log2(q)))
    else:
        record_entropy = 0.0
    total_mass = success_mass + failure_mass
    return RunResult(success_mass, failure_mass, final_probs, len(branches), branch_counts,
                     record_entropy, max_rank, ent_sum/ent_weight if ent_weight else 0.0,
                     abs(total_mass - 1.0))


def run_coherent(v0: np.ndarray, *, L: int, steps: int, pair: bool, chi: float = 0.0) -> np.ndarray:
    U = single_walk_unitary(L)
    d = 2*L
    if pair:
        phase = pair_interaction_phase(L, chi)
        v = v0.copy()
        for _ in range(steps): v = apply_pair(U, phase, v, d)
        return v
    v = v0.copy()
    for _ in range(steps): v = apply_single(U, v)
    return v


def path_sum_single(L: int, steps: int, x0: int, c0: int) -> tuple[np.ndarray, np.ndarray, int]:
    """Enumerate all 2^T coin histories, returning coherent amplitudes and incoherent path probabilities."""
    H = coin_hadamard()
    amps: dict[tuple[int, int], complex] = {}
    incoh: dict[tuple[int, int], float] = {}
    histories = [(x0, c0, 1.0+0j)]
    for _ in range(steps):
        nxt = []
        for x, c, a in histories:
            for c1 in range(2):
                ap = a * H[c1, c]
                xp = (x + (1 if c1 == 0 else -1)) % L
                nxt.append((xp, c1, ap))
        histories = nxt
    d = 2*L
    coherent = np.zeros(d, dtype=np.complex128)
    incoherent_p = np.zeros(d, dtype=np.float64)
    for x,c,a in histories:
        idx=2*x+c
        coherent[idx] += a
        incoherent_p[idx] += abs(a)**2
    return coherent, incoherent_p, len(histories)


def entropy_bits(p: np.ndarray) -> float:
    p = p[p > 1e-15]
    if p.size == 0: return 0.0
    return float(-np.sum(p*np.log2(p)))


def summarize_config(*, L: int, steps: int, pair: bool, score_mode: str,
                     epsilon: float, keep_buckets: int, feedback: bool, chi: float,
                     seed: int = SEED) -> tuple[dict, np.ndarray, np.ndarray, list[RunResult]]:
    d = 2*L
    D = d*d if pair else d
    probs_cond = np.zeros((D, D), dtype=np.float64)  # [input basis, output basis]
    probs_joint = np.zeros((D, D), dtype=np.float64)
    surv=[]; branches=[]; record_ent=[]; ranks=[]; ent=[]; masserr=[]; out_support=[]
    run_results=[]
    for x in range(D):
        v0 = np.zeros(D, dtype=np.complex128); v0[x]=1.0
        rr=run_instrument(v0,L=L,steps=steps,pair=pair,score_mode=score_mode,
                          epsilon=epsilon,keep_buckets=keep_buckets,feedback=feedback,
                          chi=chi,seed=seed)
        run_results.append(rr)
        s=rr.success_mass
        surv.append(s); branches.append(rr.surviving_branches); record_ent.append(rr.record_entropy)
        ranks.append(rr.max_bond_rank); ent.append(rr.mean_branch_entanglement); masserr.append(rr.mass_error)
        probs_joint[x,:]=rr.final_probs
        if s>EPS: probs_cond[x,:]=rr.final_probs/s
        out_support.append(int(np.count_nonzero(probs_cond[x,:] > 1e-10)))
    preimages = np.count_nonzero(probs_cond > 1e-10, axis=0)
    active=preimages[preimages>0]
    row={
        "L":L,"steps":steps,"pair":pair,"score_mode":score_mode,"epsilon":epsilon,
        "keep_buckets":keep_buckets,"feedback":feedback,"chi_rad":chi,
        "input_basis_states":D,
        "mean_success_probability":float(np.mean(surv)),
        "min_success_probability":float(np.min(surv)),
        "max_success_probability":float(np.max(surv)),
        "expected_repetitions_mean_input":float(np.mean([1/s for s in surv if s>EPS])) if any(s>EPS for s in surv) else None,
        "mean_surviving_record_branches":float(np.mean(branches)),
        "max_surviving_record_branches":int(np.max(branches)),
        "mean_record_entropy_bits":float(np.mean(record_ent)),
        "mean_final_output_support":float(np.mean(out_support)),
        "mean_output_entropy_bits":float(np.mean([entropy_bits(p) for p in probs_cond])),
        "mean_any_preimage_count_per_reachable_output":float(np.mean(active)) if active.size else 0.0,
        "max_any_preimage_count":int(np.max(active)) if active.size else 0,
        "min_nonzero_any_preimage_count":int(np.min(active)) if active.size else 0,
        "reachable_output_basis_states":int(active.size),
        "mean_schmidt_rank":float(np.mean(ranks)) if pair else None,
        "max_schmidt_rank":int(np.max(ranks)) if pair else None,
        "mean_branch_entanglement_bits":float(np.mean(ent)) if pair else None,
        "max_probability_mass_conservation_error":float(np.max(masserr)),
        "enumeration_attack_input_candidates":D,
        "survival_mean_over_all_inputs":float(np.mean(surv)),
    }
    return row, probs_cond, probs_joint, run_results


def run_path_sum_validation() -> dict:
    checks=[]
    L=8
    for T in range(1,10):
        for x0,c0 in ((0,0),(2,1),(5,0)):
            v0=np.zeros(2*L,dtype=np.complex128); v0[2*x0+c0]=1
            direct=run_coherent(v0,L=L,steps=T,pair=False)
            paths, incoh, n=path_sum_single(L,T,x0,c0)
            err=float(np.max(np.abs(direct-paths)))
            tv=float(0.5*np.sum(np.abs(np.abs(direct)**2-incoh)))
            checks.append({"steps":T,"start":[x0,c0],"histories":n,"max_amplitude_error":err,"coherent_vs_tagged_TV":tv})
    return {"tests":len(checks),"max_amplitude_error":max(x["max_amplitude_error"] for x in checks),
            "max_coherent_vs_tagged_TV":max(x["coherent_vs_tagged_TV"] for x in checks),"details":checks}


def run_unitarity_validation() -> dict:
    rng=np.random.default_rng(44)
    rows=[]
    for L in (4,6,8):
        U=single_walk_unitary(L)
        err=float(np.linalg.norm(U.conj().T@U-np.eye(2*L),ord=2))
        x=rng.normal(size=2*L)+1j*rng.normal(size=2*L); x/=np.linalg.norm(x)
        y=np.linalg.matrix_power(U,13)@x
        xr=np.linalg.matrix_power(U.conj().T,13)@y
        fid=float(abs(np.vdot(x,xr))**2)
        rows.append({"L":L,"unitarity_spectral_error":err,"13_step_reverse_fidelity":fid})
    return {"details":rows,"max_unitarity_error":max(r['unitarity_spectral_error'] for r in rows),
            "min_reverse_fidelity":min(r['13_step_reverse_fidelity'] for r in rows)}



def run_pair_unitary_reverse_validation() -> dict:
    rng=np.random.default_rng(20261218)
    rows=[]
    for L in (3,4,5,6):
        d=2*L; U=single_walk_unitary(L); phase=pair_interaction_phase(L,math.pi/4)
        x=rng.normal(size=d*d)+1j*rng.normal(size=d*d); x/=np.linalg.norm(x)
        y=x.copy()
        for _ in range(9): y=apply_pair(U,phase,y,d)
        for _ in range(9):
            y=phase.conj()*y
            X=y.reshape(d,d)
            y=(U.conj().T@X@U.conj()).reshape(-1)
        fidelity=float(abs(np.vdot(x,y))**2)
        rows.append({"L":L,"nine_step_reverse_fidelity":fidelity,"state_norm_error":float(abs(np.linalg.norm(y)-1))})
    return {"details":rows,"min_reverse_fidelity":min(r['nine_step_reverse_fidelity'] for r in rows),
            "max_norm_error":max(r['state_norm_error'] for r in rows)}


def run_measurement_completeness_validation() -> dict:
    max_err=0.0; samples=0
    for mode in ("fixed","random","chaotic"):
        for D in (8,16,64,144):
            for t in (0,1,5):
                labels=bucket_labels(D,t,mode,SEED,K_BUCKETS,local_dim=int(math.sqrt(D)) if (mode=="fixed" and int(math.sqrt(D))**2==D and D>=64) else None)
                for epsilon in (0.0,0.2,0.4,0.8):
                    P=measurement_probabilities(labels,K_BUCKETS,epsilon)
                    max_err=max(max_err,float(np.max(np.abs(P.sum(axis=0)-1.0))))
                    samples += D
    for D in (64,144):
        for t in (0,1,5):
            labels=bucket_labels(D,t,"separable",SEED,K_BUCKETS,local_dim=int(math.sqrt(D)))
            for epsilon in (0.0,0.2,0.4,0.8):
                P=measurement_probabilities(labels,K_BUCKETS,epsilon)
                max_err=max(max_err,float(np.max(np.abs(P.sum(axis=0)-1.0))))
                samples += D
    return {"cases_basis_state_samples":samples,"max_completeness_error":max_err,
            "criterion":"For every basis state i, sum_j p(j|i)=1; hence sum_j K_j^†K_j=I."}


def run_pair_time_entanglement_sweep() -> list[dict]:
    rows=[]; L=4; d=2*L; D=d*d
    for T in (2,3,4,5,6,8):
        for chi in (math.pi/8, math.pi/4, math.pi/2):
            ranks=[]; ents=[]
            for x in range(D):
                v0=np.zeros(D,dtype=np.complex128); v0[x]=1
                vf=run_coherent(v0,L=L,steps=T,pair=True,chi=chi)
                r,e=schmidt_metrics(vf,d); ranks.append(r); ents.append(e)
            rows.append({"L":L,"steps":T,"chi_rad":chi,"mean_schmidt_rank":float(np.mean(ranks)),
                         "max_schmidt_rank":int(np.max(ranks)),"mean_entanglement_entropy_bits":float(np.mean(ents)),
                         "max_entanglement_entropy_bits":float(np.max(ents))})
    return rows


def score_bucket_histograms() -> dict:
    out={}
    for mode in ("fixed","random","chaotic"):
        labels=bucket_labels(64,2,mode,SEED,K_BUCKETS)
        counts=np.bincount(labels,minlength=K_BUCKETS)
        out[mode]=counts.tolist()
    return out

def run_coherent_pair_entanglement(L: int = 4, steps: int = 6) -> list[dict]:
    d=2*L; D=d*d
    rows=[]
    for chi in (0.0, math.pi/8, math.pi/4, math.pi/2, math.pi):
        ranks=[]; ents=[]
        for x in range(D):
            v0=np.zeros(D,dtype=np.complex128); v0[x]=1
            vf=run_coherent(v0,L=L,steps=steps,pair=True,chi=chi)
            r,e=schmidt_metrics(vf,d)
            ranks.append(r); ents.append(e)
        rows.append({"L":L,"steps":steps,"chi_rad":chi,"mean_schmidt_rank":float(np.mean(ranks)),
                     "max_schmidt_rank":int(np.max(ranks)),"mean_entanglement_entropy_bits":float(np.mean(ents)),
                     "max_entanglement_entropy_bits":float(np.max(ents))})
    return rows



def summarize_final_only(*, L: int, steps: int, pair: bool, score_mode: str,
                         keep_buckets: int = 2, epsilon: float = 0.0,
                         chi: float = 0.0, seed: int = SEED) -> tuple[dict, np.ndarray]:
    """Apply one selection measurement only after all unitary evolution."""
    d=2*L; D=d*d if pair else d
    probs_cond=np.zeros((D,D),dtype=float); surv=[]; supports=[]
    U=single_walk_unitary(L)
    phase=pair_interaction_phase(L,chi) if pair else None
    labels=bucket_labels(D,steps-1,score_mode,seed,K_BUCKETS,local_dim=d if pair else None)
    P=measurement_probabilities(labels,K_BUCKETS,epsilon)
    for x in range(D):
        v=np.zeros(D,dtype=np.complex128); v[x]=1
        for _ in range(steps): v=apply_pair(U,phase,v,d) if pair else apply_single(U,v)
        final=np.zeros(D,dtype=float)
        for j in range(keep_buckets): final += np.abs(v)**2 * P[j]
        mass=float(final.sum()); surv.append(mass)
        if mass>EPS: probs_cond[x]=final/mass
        supports.append(int(np.count_nonzero(probs_cond[x]>1e-10)))
    pre=np.count_nonzero(probs_cond>1e-10,axis=0); active=pre[pre>0]
    row={"L":L,"steps":steps,"pair":pair,"score_mode":score_mode,"epsilon":epsilon,
         "keep_buckets":keep_buckets,"feedback":False,"chi_rad":chi,"family":"final_only_control",
         "mean_success_probability":float(np.mean(surv)),"mean_final_output_support":float(np.mean(supports)),
         "mean_any_preimage_count_per_reachable_output":float(np.mean(active)) if active.size else 0.0,
         "max_any_preimage_count":int(np.max(active)) if active.size else 0,
         "reachable_output_basis_states":int(active.size),"enumeration_attack_input_candidates":D}
    return row,probs_cond


def summarize_classical_path_tagged(*, L: int, steps: int, score_mode: str="chaotic",
                                    keep_buckets: int=2, seed: int=SEED) -> tuple[dict,np.ndarray]:
    """Classical/decohered history tree: every coin choice is recorded, no interference."""
    d=2*L; K=K_BUCKETS
    out=np.zeros((d,d),dtype=float); surv=[]; counts=[]
    for x0 in range(d):
        x,c=divmod(x0,2)
        branches=[(x,c,1.0,tuple())]
        labels_by_t=[bucket_labels(d,t,score_mode,seed,K) for t in range(steps)]
        for t in range(steps):
            nxt=[]
            for x,c,mass,record in branches:
                for c1 in range(2):
                    xp=(x+(1 if c1==0 else -1))%L
                    idx=2*xp+c1
                    pm=mass*0.5
                    bucket=int(labels_by_t[t][idx])
                    if bucket<keep_buckets:
                        nxt.append((xp,c1,pm,record+(c1,)))
            branches=nxt
        mass=sum(b[2] for b in branches); surv.append(mass); counts.append(len(branches))
        if mass>EPS:
            for x,c,m,rec in branches: out[x0,2*x+c]+=m/mass
    pre=np.count_nonzero(out>1e-10,axis=0); active=pre[pre>0]
    row={"L":L,"steps":steps,"pair":False,"score_mode":score_mode,"epsilon":0.0,
         "keep_buckets":keep_buckets,"feedback":False,"chi_rad":0.0,"family":"classical_path_tagged_control",
         "mean_success_probability":float(np.mean(surv)),"mean_surviving_record_branches":float(np.mean(counts)),
         "mean_final_output_support":float(np.mean(np.count_nonzero(out>1e-10,axis=1))),
         "mean_any_preimage_count_per_reachable_output":float(np.mean(active)) if active.size else 0.0,
         "max_any_preimage_count":int(np.max(active)) if active.size else 0,
         "reachable_output_basis_states":int(active.size),"enumeration_attack_input_candidates":d}
    return row,out


def average_tv(A: np.ndarray, B: np.ndarray) -> float:
    return float(np.mean(0.5*np.sum(np.abs(A-B),axis=1)))


def run_history_register_mps_validation(L: int = 8, Ts=(4,6,8,10,12,14,16)) -> list[dict]:
    """Explicit path-record state + exact Schmidt ranks across temporal cuts.

    The history register stores each coin outcome in an orthogonal qubit. The resulting
    state is written as a tensor with T history bits and a final walker index.
    Schmidt ranks across cuts are exact MPS bond-dimension diagnostics for this ordering.
    """
    H=coin_hadamard(); d=2*L; rows=[]; x0=0; c0=0
    for T in Ts:
        tensor=np.zeros((2,)*T+(d,),dtype=np.complex128)
        for mask in range(1<<T):
            bits=tuple((mask>>(T-1-j))&1 for j in range(T))
            amp=1.0+0j; cprev=c0; pos=x0
            for c in bits:
                amp *= H[c,cprev]
                pos=(pos+(1 if c==0 else -1))%L
                cprev=c
            tensor[bits+(2*pos+cprev,)]=amp
        norm=float(np.linalg.norm(tensor))
        maxrank=0; ranks=[]
        for cut in range(1,T+1):
            mat=tensor.reshape(1<<cut,-1)
            singular=np.linalg.svd(mat,compute_uv=False)
            rank=int(np.count_nonzero(singular>1e-10))
            ranks.append(rank); maxrank=max(maxrank,rank)
        histories=1<<T
        # Rough count of complex parameters in an MPS with uniform max bond dimension.
        mps_parameter_upper=int(2*T*maxrank*maxrank + d*maxrank)
        dense_amplitudes=histories*d
        rows.append({"L":L,"steps":T,"orthogonal_history_records":histories,
                     "dense_complex_amplitudes":dense_amplitudes,"state_norm":norm,
                     "max_exact_mps_bond_rank":maxrank,"ranks_by_cut":ranks,
                     "rough_mps_parameter_upper_bound":mps_parameter_upper,
                     "dense_to_mps_parameter_ratio":float(dense_amplitudes/max(1,mps_parameter_upper))})
    return rows

def run_experiment_matrix() -> tuple[list[dict], dict[str, tuple[np.ndarray,np.ndarray]]]:
    rows=[]
    matrices={}
    # Single-walker sweeps: measurement type, mask type, survival fraction, feedback.
    for mode in ("fixed","random","chaotic"):
        for eps in (0.0,0.2,0.4):
            for keep in (1,2,3):
                for fb in (False,True):
                    row,pc,pj,rr=summarize_config(L=4,steps=5,pair=False,score_mode=mode,
                        epsilon=eps,keep_buckets=keep,feedback=fb,chi=0.0)
                    row["family"]="single_walk_measurement_sweep"
                    rows.append(row)
                    if mode=="chaotic" and eps==0.2 and keep==2 and fb:
                        matrices["single_chaotic_feedback"]=(pc,pj)
    # Pair-walker controlled ablations around a common baseline.
    pair_specs=[]
    for label,mode,eps,keep,fb,chi in [
        ("pair_all_measurement_outcomes_retained","chaotic",0.0,4,False,math.pi/4),
        ("pair_all_outcomes_with_feedback","chaotic",0.0,4,True,math.pi/4),
        ("pair_keep1_feedback_interaction_pi4","chaotic",0.0,1,True,math.pi/4),
        ("pair_keep3_feedback_interaction_pi4","chaotic",0.0,3,True,math.pi/4),
        ("pair_chaotic_no_feedback_no_interaction","chaotic",0.0,2,False,0.0),
        ("pair_chaotic_feedback_no_interaction","chaotic",0.0,2,True,0.0),
        ("pair_chaotic_feedback_interaction_pi8","chaotic",0.0,2,True,math.pi/8),
        ("pair_chaotic_feedback_interaction_pi4","chaotic",0.0,2,True,math.pi/4),
        ("pair_chaotic_feedback_interaction_pi2","chaotic",0.0,2,True,math.pi/2),
        ("pair_fixed_feedback_interaction_pi4","fixed",0.0,2,True,math.pi/4),
        ("pair_random_feedback_interaction_pi4","random",0.0,2,True,math.pi/4),
        ("pair_weak_20_feedback_interaction_pi4","chaotic",0.2,2,True,math.pi/4),
        ("pair_weak_40_feedback_interaction_pi4","chaotic",0.4,2,True,math.pi/4),
        ("pair_chaotic_no_feedback_interaction_pi4","chaotic",0.0,2,False,math.pi/4),
    ]:
        pair_specs.append((label,mode,eps,keep,fb,chi,"joint"))
    # Same interaction, but selection score derives additively from local particle scores.
    pair_specs.append(("pair_separable_score_feedback_interaction_pi4","separable",0.0,2,True,math.pi/4,"separable"))
    for label,mode,eps,keep,fb,chi,score in pair_specs:
        row,pc,pj,rr=summarize_config(L=4,steps=4,pair=True,score_mode=mode if score != "separable" else "separable",
            epsilon=eps,keep_buckets=keep,feedback=fb,chi=chi)
        row["family"]="two_walker_ablation"
        row["label"]=label
        rows.append(row)
        matrices[label]=(pc,pj)
    return rows,matrices


def save_csv(rows: list[dict], path: Path):
    keys=[]
    for r in rows:
        for k in r:
            if k not in keys: keys.append(k)
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=keys); w.writeheader(); w.writerows(rows)


def make_plots(rows: list[dict], path_validation: dict, pair_ent: list[dict]):
    # Single-walker survival vs expected measurement outcome count for chaotic mask.
    srows=[r for r in rows if r.get("family")=="single_walk_measurement_sweep" and r["score_mode"]=="chaotic"]
    fig,ax=plt.subplots(figsize=(8,5))
    for eps in (0.0,0.2,0.4):
        for fb in (False,True):
            rr=[r for r in srows if r["epsilon"]==eps and r["feedback"]==fb]
            rr=sorted(rr,key=lambda r:r["keep_buckets"])
            ax.plot([r["keep_buckets"] for r in rr],[r["mean_success_probability"] for r in rr],marker='o',label=f'ε={eps}, feedback={fb}')
    ax.set_xlabel('Number of measurement outcomes retained (of 4)')
    ax.set_ylabel('Mean probability of surviving all 5 stages')
    ax.set_title('Selective survival: retention, measurement strength and feedback')
    ax.grid(True,alpha=.3); ax.legend(fontsize=8); fig.tight_layout()
    fig.savefig(PLOTS/'survival_sweep.png',dpi=160); plt.close(fig)

    # Pair coupling effect.
    fig,ax=plt.subplots(figsize=(8,5))
    labs=[r for r in rows if r.get('label','').startswith('pair_chaotic_') and 'pi' in r.get('label','')]
    labs=sorted(labs,key=lambda r:r['chi_rad'])
    names=[r['label'].replace('pair_chaotic_','').replace('_interaction_','\nχ=') for r in labs]
    x=np.arange(len(labs))
    ax.bar(x,[r['mean_branch_entanglement_bits'] or 0 for r in labs],label='Mean branch entanglement')
    ax.set_xticks(x); ax.set_xticklabels(names,rotation=20,ha='right',fontsize=8)
    ax.set_ylabel('Mean branch entanglement entropy (bits)')
    ax.set_title('Collective interaction and measurement-feedback ablations')
    ax.grid(axis='y',alpha=.3); fig.tight_layout()
    fig.savefig(PLOTS/'pair_entanglement_ablation.png',dpi=160); plt.close(fig)

    # History count versus distinct endpoints for path sum example.
    Ts=list(range(1,41))
    hist=[2**T for T in Ts]
    # The endpoint count is calculated from support of coherent state for same setup.
    end=[]
    L=8
    for T in Ts:
        v0=np.zeros(2*L,dtype=np.complex128); v0[0]=1
        vf=run_coherent(v0,L=L,steps=T,pair=False)
        end.append(int(np.count_nonzero(np.abs(vf)**2>1e-14)))
    fig,ax=plt.subplots(figsize=(8,5))
    ax.semilogy(Ts,hist,marker='o',label='Distinct path histories')
    ax.semilogy(Ts,end,marker='s',label='Reachable final basis states')
    ax.set_xlabel('Walk steps'); ax.set_ylabel('Count (log scale)')
    ax.set_title('Exponential histories can collapse to a small endpoint state space')
    ax.grid(True,which='both',alpha=.3); ax.legend(); fig.tight_layout()
    fig.savefig(PLOTS/'histories_vs_endpoints.png',dpi=160); plt.close(fig)

    # Output support / preimage multiplicities for main pair model.
    pc,pj=None,None
    # Use matrices stored later in main.



def run_long_walk_demo(L: int = 8, steps: int = 40) -> dict:
    U=single_walk_unitary(L)
    v=np.zeros(2*L,dtype=np.complex128); v[0]=1
    for _ in range(steps): v=U@v
    p=np.abs(v)**2
    return {"L":L,"steps":steps,"possible_coin_histories":2**steps,
            "state_vector_dimension":int(2*L),"nonzero_final_basis_states":int(np.count_nonzero(p>1e-14)),
            "final_state_norm":float(np.linalg.norm(v)),"final_distribution_entropy_bits":entropy_bits(p)}

def main():
    t0=time.time()
    path_validation=run_path_sum_validation()
    unitary=run_unitarity_validation()
    pair_ent=run_coherent_pair_entanglement()
    pair_reverse=run_pair_unitary_reverse_validation()
    measurement_complete=run_measurement_completeness_validation()
    pair_time_ent=run_pair_time_entanglement_sweep()
    bucket_hist=score_bucket_histograms()
    history_mps=run_history_register_mps_validation()
    long_walk=run_long_walk_demo()
    rows,matrices=run_experiment_matrix()
    # Classical path-tagged tree and final-only filter are explicit controls.
    row_classical, classical_matrix = summarize_classical_path_tagged(L=4,steps=5,score_mode="chaotic",keep_buckets=2)
    rows.append(row_classical)
    row_final, final_matrix = summarize_final_only(L=4,steps=4,pair=True,score_mode="chaotic",keep_buckets=2,epsilon=0.0,chi=math.pi/4)
    rows.append(row_final)
    # Small size sweep: exact exhaustive basis-input attack remains feasible.
    scaling=[]
    for Lscale in (3,4,5,6):
        rscale,_,_,_=summarize_config(L=Lscale,steps=3,pair=True,score_mode="chaotic",epsilon=0.0,
            keep_buckets=2,feedback=True,chi=math.pi/4)
        rscale["family"]="toy_size_scaling"
        scaling.append(rscale); rows.append(rscale)
    # Stage-count sweep at fixed small dimension.
    stage_scaling=[]
    for Tscale in (1,2,3,4,5,6):
        rscale,_,_,_=summarize_config(L=4,steps=Tscale,pair=True,score_mode="chaotic",epsilon=0.0,
            keep_buckets=2,feedback=True,chi=math.pi/4)
        rscale["family"]="toy_stage_scaling"
        stage_scaling.append(rscale); rows.append(rscale)
    # Paired ablation output-distribution differences; these are descriptive, not security metrics.
    tv_comparisons={}
    for name,base in [
        ("feedback_vs_no_feedback",("pair_chaotic_feedback_interaction_pi4","pair_chaotic_no_feedback_interaction_pi4")),
        ("interaction_vs_no_interaction",("pair_chaotic_feedback_interaction_pi4","pair_chaotic_feedback_no_interaction")),
        ("joint_vs_separable_score",("pair_chaotic_feedback_interaction_pi4","pair_separable_score_feedback_interaction_pi4")),
        ("chaotic_vs_fixed_mask",("pair_chaotic_feedback_interaction_pi4","pair_fixed_feedback_interaction_pi4")),
        ("chaotic_vs_random_mask",("pair_chaotic_feedback_interaction_pi4","pair_random_feedback_interaction_pi4")),
        ("one_shot_vs_repeated_selection",("pair_chaotic_feedback_interaction_pi4","FINAL_ONLY")),
    ]:
        a,b=base
        B=final_matrix if b=="FINAL_ONLY" else matrices[b][0]
        tv_comparisons[name]=average_tv(matrices[a][0],B)
    # derive feedback/coupling comparisons and any-valid-preimage plot data
    # Pair heatmap for the core coupled case.
    key='pair_chaotic_feedback_interaction_pi4'
    pc,pj=matrices[key]
    preimages=np.count_nonzero(pc>1e-10,axis=0)
    fig,ax=plt.subplots(figsize=(7,6))
    im=ax.imshow(pc,aspect='auto',interpolation='nearest',cmap='viridis')
    ax.set_xlabel('Observed final basis state'); ax.set_ylabel('Candidate initial basis state')
    ax.set_title('Conditional output probabilities: coupled two-walker model')
    fig.colorbar(im,ax=ax,label='P(output | input, survived)')
    fig.tight_layout(); fig.savefig(PLOTS/'coupled_model_input_output_matrix.png',dpi=160); plt.close(fig)
    fig,ax=plt.subplots(figsize=(7,4))
    ax.hist(preimages,bins=np.arange(0,preimages.max()+2)-0.5)
    ax.set_xlabel('Number of initial basis states that can produce this output')
    ax.set_ylabel('Number of reachable outputs')
    ax.set_title('Toy any-valid-preimage multiplicity')
    ax.grid(axis='y',alpha=.3); fig.tight_layout(); fig.savefig(PLOTS/'preimage_multiplicity.png',dpi=160); plt.close(fig)

    make_plots(rows,path_validation,pair_ent)
    # History-record tensor-network diagnostic plot.
    fig,ax=plt.subplots(figsize=(8,5))
    ax.semilogy([x["steps"] for x in history_mps],[x["orthogonal_history_records"] for x in history_mps],marker='o',label='Explicit history records')
    ax.semilogy([x["steps"] for x in history_mps],[x["max_exact_mps_bond_rank"] for x in history_mps],marker='s',label='Exact MPS bond rank')
    ax.set_xlabel('Steps'); ax.set_ylabel('Count / rank (log scale)')
    ax.set_title('History register: exponential record count vs temporal MPS bond rank')
    ax.grid(True,which='both',alpha=.3); ax.legend(); fig.tight_layout()
    fig.savefig(PLOTS/'history_register_mps_rank.png',dpi=160); plt.close(fig)
    # Pair entanglement trajectory plot.
    fig,ax=plt.subplots(figsize=(8,5))
    for chi in (math.pi/8,math.pi/4,math.pi/2):
        rs=[x for x in pair_time_ent if abs(x['chi_rad']-chi)<1e-9]
        ax.plot([x['steps'] for x in rs],[x['mean_entanglement_entropy_bits'] for x in rs],marker='o',label=f'χ={chi/math.pi:.3g}π')
    ax.set_xlabel('Walk steps'); ax.set_ylabel('Mean walker-to-walker entanglement (bits)')
    ax.set_title('Contact-phase coupling: entanglement growth and revivals')
    ax.grid(True,alpha=.3); ax.legend(); fig.tight_layout()
    fig.savefig(PLOTS/'pair_entanglement_over_time.png',dpi=160); plt.close(fig)
    payload={
        "metadata":{"date":"2026-12-18","python":platform.python_version(),"numpy":np.__version__,
                    "platform":platform.platform(),"runtime_seconds":time.time()-t0,
                    "seed":SEED,"warning":"Finite toy-model diagnostics; not a security proof."},
        "path_sum_validation":path_validation,
        "unitarity_validation":unitary,
        "pair_unitary_reverse_validation":pair_reverse,
        "measurement_completeness_validation":measurement_complete,
        "score_bucket_histograms":bucket_hist,
        "history_register_mps_validation":history_mps,
        "long_walk_demo":long_walk,
        "coherent_pair_entanglement_sweep":pair_ent,
        "coherent_pair_time_entanglement_sweep":pair_time_ent,
        "experiment_matrix":rows,
        "toy_size_scaling":scaling,
        "toy_stage_scaling":stage_scaling,
        "output_distribution_ablation_TV":tv_comparisons,
        "classical_path_tagged_matrix":classical_matrix.tolist(),
        "final_only_pair_matrix":final_matrix.tolist(),
        "core_pair_preimage_counts":preimages.tolist(),
        "core_pair_input_output_probabilities":pc.tolist(),
    }
    with (OUT/'results.json').open('w',encoding='utf-8') as f: json.dump(payload,f,indent=2)
    save_csv(rows,OUT/'experiment_matrix.csv')
    save_csv(scaling,OUT/'toy_size_scaling.csv')
    save_csv(stage_scaling,OUT/'toy_stage_scaling.csv')
    with (OUT/'path_sum_validation.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(path_validation['details'][0])); w.writeheader(); w.writerows(path_validation['details'])
    with (OUT/'pair_entanglement_sweep.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(pair_ent[0])); w.writeheader(); w.writerows(pair_ent)
    print(json.dumps({
        'runtime_seconds':payload['metadata']['runtime_seconds'],
        'path_sum_max_error':path_validation['max_amplitude_error'],
        'unitarity_error':unitary['max_unitarity_error'],
        'unitary_reverse_fidelity':unitary['min_reverse_fidelity'],
        'pair_unitary_reverse_fidelity':pair_reverse['min_reverse_fidelity'],
        'measurement_completeness_error':measurement_complete['max_completeness_error'],
        'history_mps':[{"steps":x['steps'],"records":x['orthogonal_history_records'],"max_bond":x['max_exact_mps_bond_rank'],"mps_params_upper":x['rough_mps_parameter_upper_bound']} for x in history_mps],
        'long_walk_demo':long_walk,
        'configurations':len(rows),
        'core_pair_any_preimage_mean':float(np.mean(preimages)),
        'core_pair_any_preimage_max':int(np.max(preimages)),
        'core_pair_output_count':int(np.count_nonzero(preimages)),
        'core_pair_survival':next(r['mean_success_probability'] for r in rows if r.get('label')==key),
        'core_pair_preimage_mean':float(np.mean(preimages)),
        'core_pair_preimage_max':int(np.max(preimages)),
        'ablation_TV':tv_comparisons,
        'size_scaling':[{"L":r['L'],"D":r['input_basis_states'],"survival":r['mean_success_probability'],"max_preimages":r['max_any_preimage_count']} for r in scaling],
    },indent=2))

if __name__=='__main__': main()
