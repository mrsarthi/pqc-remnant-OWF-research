#!/usr/bin/env python3
"""Direction-1 CSP + single-survivor remnant sandbox pilot.

This is a transparent toy model reconstructed from high-level notes, NOT the
user's historical remnant implementation and NOT a cryptographic primitive.
It tests whether target-binding removes alternative CSP solutions, and whether
an explicit meet-in-the-middle inversion attack defeats this particular map.
"""
from __future__ import annotations
import csv, json, random, time, hashlib, math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "pilot_output"
OUT.mkdir(exist_ok=True)
L = 5
Q = (1 << 24) - 1
MOD = 65521  # prime
MATS = ((1,1,0,1), (1,0,1,1), (2,1,1,1))  # determinant 1 matrices
CASES = [(24,20261223024),(24,20261223025),(36,20261223036),(36,20261223037)]


def sample_simple_regular_class(rng: random.Random, offset: int, nvars: int, m: int):
    """Stub-shuffle/reject sampler for a simple (L,6)-biregular class graph."""
    while True:
        stubs = [offset + v for v in range(nvars) for _ in range(L)]
        rng.shuffle(stubs)
        factors = [stubs[6*j:6*(j+1)] for j in range(m)]
        if all(len(set(scope)) == 6 for scope in factors):
            return factors


def sample_instance(n: int, seed: int):
    assert n % 12 == 0 and n >= 24
    rng = random.Random(seed)
    m = n * L // 12
    half = n // 2
    left = sample_simple_regular_class(rng, 0, half, m)
    right = sample_simple_regular_class(rng, half, half, m)
    edges = [left[j] + right[j] for j in range(m)]
    perm = list(range(n))
    rng.shuffle(perm)  # old vertex -> public label
    edges = [[perm[v] for v in e] for e in edges]
    rng.shuffle(edges)
    planted = [0] * n
    for old in range(half, n):
        planted[perm[old]] = 1
    return {"n":n,"seed":seed,"L":L,"m":m,"edges":edges,"planted":planted}


def gf2_nullspace(edges, n):
    rows = [sum(1 << v for v in e) for e in edges]
    pivots=[]; r=0
    for c in range(n):
        found=next((i for i in range(r,len(rows)) if (rows[i]>>c)&1),None)
        if found is None: continue
        rows[r],rows[found]=rows[found],rows[r]
        for i in range(len(rows)):
            if i!=r and ((rows[i]>>c)&1): rows[i]^=rows[r]
        pivots.append(c); r+=1
        if r==len(rows): break
    pivot_set=set(pivots)
    free=[c for c in range(n) if c not in pivot_set]
    basis=[]
    for f in free:
        v=1<<f
        for i,p in enumerate(pivots):
            if (rows[i]>>f)&1: v|=1<<p
        basis.append(v)
    return r,basis


def enumerate_exact_solutions(edges, n, basis):
    masks=[sum(1<<v for v in e) for e in edges]
    d=len(basis); total=1<<d; x=0; prev=0; sols=[]
    for i in range(total):
        gray=i^(i>>1)
        if i:
            changed=gray^prev
            x^=basis[changed.bit_length()-1]
        prev=gray
        if all((x&mask).bit_count()==6 for mask in masks):
            sols.append(x)
    return sols,total


def bits_from_list(values):
    x=0
    for i,b in enumerate(values): x |= int(b)<<i
    return x


def logistic_step(u):
    # Fixed-point logistic map x_(t+1)=4*x_t*(1-x_t).
    return (4*u*(Q-u))//Q


def remnant_one_survivor(bits: int, n: int):
    """Forward map: 3 route branches, public threshold keeps one survivor.

    State=(plane,x,y,logistic_u,accumulated_decay). One initial particle is
    used. At each generation it creates children for routes 0,1,2. The public
    threshold delta<=1 retains exactly one route; two decoys are pruned.
    """
    p,x,y,u,decay = 0,7,19,int(Q*0.237),0
    for i in range(n):
        z=(bits>>i)&1
        un=logistic_step(u)
        route=(-(un%3+p+z))%3
        delta=1+((un%3+p+z+route)%3)
        assert delta==1
        eff=(route+2*p)%3
        a,b,c,d=MATS[eff]
        xn=(a*x+b*y+(i+1)*z+p)%MOD
        yn=(c*x+d*y+(2*i+1)*z+route+p)%MOD
        pn=(p+1+2*route+z)%3
        p,x,y,u,decay=pn,xn,yn,un,decay+delta
    return (p,x,y,u,decay)


def reverse_one_step(state_next, z, i, u_prev):
    p2,x2,y2,u2,d2=state_next
    un=logistic_step(u_prev)
    if un!=u2: return None
    # The plane equation is invertible in p for a fixed input bit z.
    p1=(1+(un%3)-z-p2)%3
    route=(-(un%3+p1+z))%3
    eff=(route+2*p1)%3
    a,b,c,d=MATS[eff]
    X=(x2-(i+1)*z-p1)%MOD
    Y=(y2-(2*i+1)*z-route-p1)%MOD
    det=(a*d-b*c)%MOD
    if det!=1: raise AssertionError("route matrix must be unimodular")
    x1=(d*X-b*Y)%MOD
    y1=(-c*X+a*Y)%MOD
    return (p1,x1,y1,u_prev,d2-1)


def mitm_remnant_preimages(target, n):
    """Exact meet-in-the-middle inversion for this composable remnant map."""
    mid=n//2
    forward={}
    left_count=1<<mid
    for prefix in range(left_count):
        p,x,y,u,decay=0,7,19,int(Q*0.237),0
        for i in range(mid):
            z=(prefix>>i)&1; un=logistic_step(u)
            route=(-(un%3+p+z))%3
            eff=(route+2*p)%3; a,b,c,d=MATS[eff]
            xn=(a*x+b*y+(i+1)*z+p)%MOD
            yn=(c*x+d*y+(2*i+1)*z+route+p)%MOD
            pn=(p+1+2*route+z)%3
            p,x,y,u,decay=pn,xn,yn,un,decay+1
        forward.setdefault((p,x,y),[]).append(prefix)

    u_orbit=[int(Q*0.237)]
    for _ in range(n): u_orbit.append(logistic_step(u_orbit[-1]))
    right_count=1<<(n-mid)
    p2,x2,y2,u2,d2=target
    found=set()
    for suffix in range(right_count):
        state=(p2,x2,y2,u2,d2)
        ok=True
        for i in range(n-1,mid-1,-1):
            z=(suffix>>(i-mid))&1
            prev=reverse_one_step(state,z,i,u_orbit[i])
            if prev is None:
                ok=False; break
            state=prev
        if not ok: continue
        key=state[:3]
        for prefix in forward.get(key,()):
            full=prefix|(suffix<<mid)
            if remnant_one_survivor(full,n)==target:
                found.add(full)
    return sorted(found),left_count,right_count


def validate_instance(inst):
    n=inst['n']; edges=inst['edges']; planted=inst['planted']
    assert len(edges)==inst['m']
    degree=[0]*n
    for edge in edges:
        assert len(edge)==12 and len(set(edge))==12
        for v in edge: degree[v]+=1
        assert sum(planted[v] for v in edge)==6
    assert set(degree)=={5}
    assert sum(planted)==n//2
    return True


def run_case(n,seed):
    t0=time.perf_counter()
    inst=sample_instance(n,seed)
    validate_instance(inst)
    planted=bits_from_list(inst['planted'])

    t=time.perf_counter(); rank,basis=gf2_nullspace(inst['edges'],n); gf2_sec=time.perf_counter()-t
    t=time.perf_counter(); solutions,kernel_size=enumerate_exact_solutions(inst['edges'],n,basis); enum_sec=time.perf_counter()-t
    assert planted in solutions

    target=remnant_one_survivor(planted,n)
    t=time.perf_counter(); outputs=[remnant_one_survivor(x,n) for x in solutions]; remnant_eval_sec=time.perf_counter()-t
    target_solutions=[x for x,y in zip(solutions,outputs) if y==target]
    distinct_outputs=len(set(outputs))

    t=time.perf_counter(); mitm,left,right=mitm_remnant_preimages(target,n); mitm_sec=time.perf_counter()-t
    csp_intersection=sorted(set(mitm)&set(solutions))
    assert planted in mitm
    assert all(remnant_one_survivor(x,n)==target for x in mitm)

    complement=((1<<n)-1)^planted
    public={"n":n,"L":5,"constraints":inst['edges'],"m":inst['m']}
    challenge={"target_output":target,"initial_state":[0,7,19,int(Q*0.237),0],
               "Q":Q,"coordinate_modulus":MOD,"public_matrices":MATS}
    witness={"instance_seed_for_reproduction":seed,"planted_assignment_bits_lsb_first":inst['planted'],"planted_assignment_integer":planted,
             "complement_integer":complement}
    (OUT/f"public_instance_n{n}_seed{seed}.json").write_text(json.dumps(public,indent=2))
    (OUT/f"public_challenge_n{n}_seed{seed}.json").write_text(json.dumps(challenge,indent=2))
    (OUT/f"hidden_witness_n{n}_seed{seed}.json").write_text(json.dumps(witness,indent=2))

    return {
      "n":n,"instance_seed":seed,"m":inst['m'],
      "integrity":{"12_distinct_variables_per_constraint":True,"every_variable_degree_5":True,
                   "balanced_planted_assignment":True,"planted_assignment_satisfies_every_exact6_constraint":True,
                   "public_vertex_relabeling_applied":True},
      "gf2":{"rank":rank,"nullity":len(basis),"parity_kernel_size":kernel_size,
             "expected_nullity_7n_over_12":7*n//12,"matches_7n_over_12":len(basis)==7*n//12},
      "A_hypergraph_only":{"exact6_satisfying_assignments":len(solutions),
                            "other_than_planted_or_complement":sum(x not in (planted,complement) for x in solutions)},
      "B_remnant_only":{"exact_mitm_prefix_candidates":left,"exact_mitm_suffix_candidates":right,
                        "meet_in_middle_work_sum":left+right,"mitm_wall_seconds":mitm_sec,
                        "all_remnant_preimages_found":len(mitm),"preimages":mitm,
                        "planted_assignment_recovered":planted in mitm},
      "C_coupled_without_target":{"candidate_count_remains_hypergraph_solution_count":len(solutions),
                                   "forward_output_evaluated_for_each_candidate":True,
                                   "meaning":"without a fixed target, the remnant is only a deterministic annotation and removes no CSP solutions"},
      "D_coupled_with_fixed_target":{"distinct_remnant_outputs_over_csp_solutions":distinct_outputs,
                                     "target_preimages_among_csp_solutions":len(target_solutions),
                                     "target_conditioned_assignments":target_solutions,
                                     "mitm_preimages_also_satisfying_hypergraph":len(csp_intersection),
                                     "mitm_csp_intersection":csp_intersection},
      "timing_seconds":{"gf2":gf2_sec,"exact_kernel_enumeration":enum_sec,
                         "forward_remnant_evaluation_over_csp_solutions":remnant_eval_sec,
                         "mitm_attack":mitm_sec,"total":time.perf_counter()-t0}
    }


def main():
    results=[]
    for n,seed in CASES:
        print(f"[start] n={n} seed={seed}",flush=True)
        r=run_case(n,seed)
        results.append(r)
        (OUT/"results_checkpoint.json").write_text(json.dumps({"results":results},indent=2))
        print(f"[done] n={n} seed={seed}: CSP={r['A_hypergraph_only']['exact6_satisfying_assignments']}, "
              f"target_preimages={r['D_coupled_with_fixed_target']['target_preimages_among_csp_solutions']}, "
              f"MITM_preimages={r['B_remnant_only']['all_remnant_preimages_found']}, "
              f"MITM={r['timing_seconds']['mitm_attack']:.3f}s",flush=True)
    (OUT/"results.json").write_text(json.dumps({"model":"single-survivor toy remnant","results":results},indent=2))
    with (OUT/"summary.csv").open('w',newline='') as f:
        w=csv.writer(f); w.writerow(["n","instance_seed","GF2_rank","GF2_nullity","CSP_solutions","target_CSP_preimages","remnant_only_MITM_preimages","MITM_work_left_plus_right","MITM_seconds","MITM_preimages_also_CSP_valid"])
        for r in results:
            w.writerow([r['n'],r['instance_seed'],r['gf2']['rank'],r['gf2']['nullity'],
                        r['A_hypergraph_only']['exact6_satisfying_assignments'],
                        r['D_coupled_with_fixed_target']['target_preimages_among_csp_solutions'],
                        r['B_remnant_only']['all_remnant_preimages_found'],
                        r['B_remnant_only']['exact_mitm_prefix_candidates']+r['B_remnant_only']['exact_mitm_suffix_candidates'],
                        f"{r['timing_seconds']['mitm_attack']:.4f}",
                        r['D_coupled_with_fixed_target']['mitm_preimages_also_satisfying_hypergraph']])
    print(f"Saved results under {OUT}",flush=True)

if __name__=='__main__': main()
