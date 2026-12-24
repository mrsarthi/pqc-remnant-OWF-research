"""Analytical collision-only inversion for Version 1."""
from __future__ import annotations
from time import perf_counter
from .model import Params, State
from .version1 import ObservationConfig, all_states

def collision_signature(state: State, N: int):
    (u1,v1),(u2,v2)=state; d=(u1-u2)%N
    def sides(t):
        return (v1*((-1)**((u1+t)//N)), v2*((-1)**((u2+2*t)//N)))
    return (d,) if sides(d)[0]==sides(d)[1] else (d+N,)

def analytical_preimage(signature, N: int) -> State:
    """Construct the proposed preimage from the first collision tau."""
    if not signature:
        raise ValueError('signature has no collision')
    tau = signature[0]
    d = tau % N
    return ((d, 1), (0, 1 if tau < N else -1))

def analytical_preimage_with_reduction(signature, N: int) -> State:
    return analytical_preimage(signature, N)

def exhaustive_test(N_min=2, N_max=100):
    rows=[]; failures=[]; total=0
    for N in range(N_min, N_max+1):
        p=Params(N,1,2); cfg=ObservationConfig(2*N); start=perf_counter()
        states=all_states(N); sig_groups={}; brute_seconds=0.0
        bstart=perf_counter(); brute_cache={}
        for s in states: brute_cache.setdefault(collision_signature(s,N),[]).append(s)
        brute_seconds=perf_counter()-bstart
        for state in states:
            total += 1
            sig=collision_signature(state,N)
            sig_groups.setdefault(sig,0); sig_groups[sig] += 1
            candidate=analytical_preimage(sig,N)
            if collision_signature(candidate,N) != sig:
                failures.append((N,state,sig,candidate,collision_signature(candidate,N)))
            brute=brute_cache[sig]
            if candidate not in brute:
                failures.append((N,state,sig,'not-in-bruteforce',brute))
        rows.append({'N':N,'states':len(states),'distinct_signatures':len(sig_groups),
                     'min_group':min(sig_groups.values()),'max_group':max(sig_groups.values()),
                     'analytical_runtime_seconds':perf_counter()-start,
                     'bruteforce_unique_signature_runtime_seconds':brute_seconds,
                     'bruteforce_queries':len(brute_cache)})
    return {'N_range':[N_min,N_max], 'states_tested':total, 'failures':failures,
            'all_passed':not failures, 'rows':rows}

def phase_analysis(N):
    return {'signature_formula':'tau = (u1-u2) mod N, with side parity selecting tau or tau+N',
            'signature_values':'tau in {0,...,2N-1}',
            'period':'collision indicator is a phase-shifted 2N-periodic sequence',
            'distinct_phases':2*N,
            'states_per_phase':2*N}
