#!/usr/bin/env python3
"""Role/provenance audit for the compact-population v2 time-remnant model.

This script reconstructs the transition rules documented in the conversation.
It does not have the user's original source file; see report for this limitation.
"""
from __future__ import annotations
import argparse, itertools, json, math, hashlib, zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

OFFSETS = (1, 3, 5)
EDGE_COSTS = (1, 2, 3)
ORIGINAL = 1
REMNANT = 2
MIXED = 3

@dataclass(frozen=True)
class Particle:
    state: tuple[int,int,int,int]  # u,s,z,d
    mask: int                     # 1=original-only, 2=remnant-only, 3=mixed
    parents: tuple[int,...]
    pid: int


def logistic(q: int, z: int) -> int:
    return (4*z*(q-z)) // q


def children_single(state: tuple[int,int,int,int], q: int, dmax: int):
    u,s,z,d = state
    b = min(2, (2*z)//(q+1))
    out=[]
    for j in range(b):
        up=(u+OFFSETS[j]) % N_ACTIVE
        zp=logistic(q, (z + 23*(j+1) + 5*(u+1)) % (q+1))
        sp=s
        dp=d+EDGE_COSTS[j]+(zp%2)
        if dp <= dmax:
            out.append((up,sp,zp,dp))
    return out


def children_pair(a, b, q: int, dmax: int):
    u1,s1,z1,d1=a
    u2,s2,z2,d2=b
    # Pairing occurs only among particles sharing u.
    assert u1 == u2
    ind1=1 if s1<0 else 0
    ind2=1 if s2<0 else 0
    m=(z1+5*z2+11*(u1+1)+7*ind1+13*ind2)%(q+1)
    z0=logistic(q,m)
    d0=max(d1,d2)+1
    bcount=min(2,(3*z0)//(q+1))
    out=[]
    for j in range(bcount):
        up=(u1+OFFSETS[j])%N_ACTIVE
        sp=-1 if (z0+j+u1)%2==1 else +1
        zp=logistic(q,(z0+19*(j+1)+7*(u1+1))%(q+1))
        dp=d0+(zp%3)
        if dp<=dmax:
            out.append((up,sp,zp,dp))
    return out

N_ACTIVE=2


def state_only_step(population: list[tuple[int,int,int,int]], q: int, n: int, dmax: int):
    """Reconstructed population step with exact state-only sorting.

    Per position: scan lexicographically sorted particles. Pair adjacent equal
    states; an unmatched carry is paired with the next distinct state; a final
    carry uses the single-particle rule.
    """
    global N_ACTIVE
    N_ACTIVE=n
    by_u=defaultdict(list)
    for st in population: by_u[st[0]].append(st)
    out=[]
    for u in sorted(by_u):
        seq=sorted(by_u[u])
        i=0
        carry=None
        while i < len(seq):
            cur=seq[i]
            if carry is not None:
                # By construction carry came from a different state.
                out.extend(children_pair(carry,cur,q,dmax))
                carry=None
                i+=1
            elif i+1<len(seq) and seq[i+1] == cur:
                out.extend(children_pair(cur,seq[i+1],q,dmax))
                i+=2
            else:
                carry=cur
                i+=1
        if carry is not None:
            out.extend(children_single(carry,q,dmax))
    return out


def tracked_step(population: list[Particle], q: int, n: int, dmax: int, next_id: int):
    """Same transitions; provenance is unioned across paired parents.

    Sorting key uses only the original state. Python stable sort preserves input
    order for identical states, so IDs/masks do not enter the dynamics.
    """
    global N_ACTIVE
    N_ACTIVE=n
    by_u=defaultdict(list)
    for p in population: by_u[p.state[0]].append(p)
    out=[]
    for u in sorted(by_u):
        seq=sorted(by_u[u], key=lambda p:p.state)  # no role/ID tie-break
        i=0; carry=None
        def add_single(parent):
            nonlocal next_id
            for st in children_single(parent.state,q,dmax):
                out.append(Particle(st,parent.mask,(parent.pid,),next_id)); next_id+=1
        def add_pair(p1,p2):
            nonlocal next_id
            combined=p1.mask | p2.mask
            for st in children_pair(p1.state,p2.state,q,dmax):
                out.append(Particle(st,combined,(p1.pid,p2.pid),next_id)); next_id+=1
        while i<len(seq):
            cur=seq[i]
            if carry is not None:
                add_pair(carry,cur); carry=None; i+=1
            elif i+1<len(seq) and seq[i+1].state == cur.state:
                add_pair(cur,seq[i+1]); i+=2
            else:
                carry=cur; i+=1
        if carry is not None: add_single(carry)
    return out,next_id


def all_states(n,q):
    return [(u,s,z,0) for u in range(n) for s in (-1,+1) for z in range(q+1)]


def simulate_roles(orig_state, rem_state, q,n,t,dmax, tie_mode='stable'):
    # Two distinct identities, even if the state tuples are identical.
    pop=[Particle(tuple(orig_state),ORIGINAL,(),0),Particle(tuple(rem_state),REMNANT,(),1)]
    if tie_mode=='reverse': pop.reverse()
    elif tie_mode=='remnant_first': pop.sort(key=lambda p: 0 if p.mask==REMNANT else 1)
    nextid=2
    gen_counts=[]
    for gen in range(1,t+1):
        before=len(pop)
        # Use same sorting/transition logic; branch lineage records generated here.
        pop,nextid=tracked_step(pop,q,n,dmax,nextid)
        counts=Counter(p.mask for p in pop)
        gen_counts.append({
            'generation':gen,'before':before,'after':len(pop),
            'original_only':counts[ORIGINAL], 'remnant_only':counts[REMNANT],
            'mixed':counts[MIXED],
        })
    c=Counter(p.mask for p in pop)
    # Strict success: original-derived clean path survives and no remnant-influenced
    # particle survives. Weak success: at least one original-descended particle
    # survives and no remnant-only particle remains.
    strict=(c[ORIGINAL]>=1 and c[REMNANT]==0 and c[MIXED]==0)
    weak=(c[ORIGINAL]+c[MIXED]>=1 and c[REMNANT]==0)
    # Original ancestry exists in any final particle (including mixed)
    original_present=(c[ORIGINAL]+c[MIXED])>0
    remnant_only_present=c[REMNANT]>0
    remnant_influence_present=(c[REMNANT]+c[MIXED])>0
    states=sorted(p.state for p in pop)
    return {
        'final_population_size':len(pop),
        'original_only':c[ORIGINAL], 'remnant_only':c[REMNANT], 'mixed':c[MIXED],
        'original_present':original_present,
        'remnant_only_present':remnant_only_present,
        'remnant_influence_present':remnant_influence_present,
        'strict_original_escapes_remnants_eliminated':strict,
        'weak_original_present_no_remnant_only':weak,
        'final_states':states,
        'generation_counts':gen_counts,
        'particles':[
            {'pid':p.pid,'state':list(p.state),'role':'original_only' if p.mask==1 else 'remnant_only' if p.mask==2 else 'mixed','parents':list(p.parents)}
            for p in pop
        ]
    }


def canonical_baseline(n,q,t,dmax):
    states=all_states(n,q)
    outputs=Counter(); size_counts=Counter(); rows=[]
    for i,a in enumerate(states):
        for b in states[i:]:
            pop=[a,b]
            for _ in range(t): pop=state_only_step(pop,q,n,dmax)
            key=tuple(sorted(pop))
            outputs[key]+=1
            size_counts[len(key)]+=1
            rows.append({'a':list(a),'b':list(b),'output_size':len(key),'output': [list(x) for x in key]})
    return {'input_count':len(rows),'distinct_outputs':len(outputs),'zero_outputs':outputs[()],
            'output_preimage_counts':sorted(outputs.values()),'final_population_size_counts':dict(sorted(size_counts.items())),'rows':rows}


def audit_config(n,q,t,dmax=12):
    states=all_states(n,q)
    summary=Counter()
    hist_by_case=Counter()
    per_input=[]
    total=0
    # Ordered role assignment: state a is original; state b is initial remnant.
    for a in states:
        for b in states:
            r=simulate_roles(a,b,q,n,t,dmax)
            total+=1
            key=(r['original_only'],r['remnant_only'],r['mixed'])
            hist_by_case[key]+=1
            summary['final_empty'] += (r['final_population_size']==0)
            summary['original_present'] += r['original_present']
            summary['remnant_only_present'] += r['remnant_only_present']
            summary['remnant_influence_present'] += r['remnant_influence_present']
            summary['strict_success'] += r['strict_original_escapes_remnants_eliminated']
            summary['weak_success'] += r['weak_original_present_no_remnant_only']
            summary['original_only_survives'] += (r['original_only']>0)
            summary['mixed_survives'] += (r['mixed']>0)
            summary['any_survivor'] += (r['final_population_size']>0)
            per_input.append({'original_initial':list(a),'remnant_initial':list(b),**{k:r[k] for k in [
                'final_population_size','original_only','remnant_only','mixed','strict_original_escapes_remnants_eliminated',
                'weak_original_present_no_remnant_only','generation_counts']}})
    # Exact-copy initial roots: same state, but separate original/remnant identities.
    exact_copy=Counter(); exact_copy_rows=[]
    for a in states:
        r=simulate_roles(a,a,q,n,t,dmax)
        exact_copy['strict_success'] += r['strict_original_escapes_remnants_eliminated']
        exact_copy['weak_success'] += r['weak_original_present_no_remnant_only']
        exact_copy['final_empty'] += (r['final_population_size']==0)
        exact_copy['original_present'] += r['original_present']
        exact_copy['remnant_only_present'] += r['remnant_only_present']
        exact_copy['remnant_influence_present'] += r['remnant_influence_present']
        exact_copy_rows.append({'initial_state':list(a),'result':r})
    # Tie-breaking invariance: state outputs identical if identical-state ordering changes.
    tie_test=[]
    provenance_tie_differences=[]
    tie_samples=states[:min(len(states),24)]
    for a in tie_samples:
        for b in tie_samples:
            r0=simulate_roles(a,b,q,n,t,dmax,'stable')
            r1=simulate_roles(a,b,q,n,t,dmax,'reverse')
            if r0['final_states'] != r1['final_states']:
                tie_test.append({'a':list(a),'b':list(b),'stable':r0['final_states'],'reverse':r1['final_states']})
            p0=(r0['original_only'],r0['remnant_only'],r0['mixed'])
            p1=(r1['original_only'],r1['remnant_only'],r1['mixed'])
            if p0 != p1:
                provenance_tie_differences.append({'a':list(a),'b':list(b),'stable':p0,'reverse':p1})
    # Validate observational labels do not change the state dynamics on all ordered inputs.
    label_mismatches=0
    for a in states:
        for b in states:
            p0=[a,b]
            for _ in range(t): p0=state_only_step(p0,q,n,dmax)
            p1=simulate_roles(a,b,q,n,t,dmax)['final_states']
            if sorted(p0)!=p1: label_mismatches+=1
    den=total
    position_strata={}
    for group_name, pred in [
        ('same_initial_position', lambda r: r['original_initial'][0] == r['remnant_initial'][0]),
        ('different_initial_positions', lambda r: r['original_initial'][0] != r['remnant_initial'][0]),
    ]:
        subset=[r for r in per_input if pred(r)]
        m=len(subset)
        position_strata[group_name]={
            'assignments':m,
            'strict_success_rate':sum(r['strict_original_escapes_remnants_eliminated'] for r in subset)/m if m else None,
            'weak_success_rate':sum(r['weak_original_present_no_remnant_only'] for r in subset)/m if m else None,
            'original_ancestry_present_rate':sum((r['original_only']+r['mixed'])>0 for r in subset)/m if m else None,
            'mixed_survivor_rate':sum(r['mixed']>0 for r in subset)/m if m else None,
            'empty_output_rate':sum(r['final_population_size']==0 for r in subset)/m if m else None,
        }
    return {
        'parameters':{'N':n,'Q':q,'T':t,'D_MAX':dmax},
        'same_vs_different_initial_position':position_strata,
        'ordered_role_assignment_count':total,
        'ordered_role_rates':{k:summary[k]/den for k in summary},
        'ordered_role_counts':dict(summary),
        'provenance_outcome_histogram':[
            {'original_only':k[0],'remnant_only':k[1],'mixed':k[2],'initial_assignments':v}
            for k,v in sorted(hist_by_case.items())
        ],
        'exact_copy_assignment_count':len(states),
        'exact_copy_counts':dict(exact_copy),
        'exact_copy_rates':{k:exact_copy[k]/len(states) for k in exact_copy},
        'label_vs_unlabelled_state_mismatches':label_mismatches,
        'tie_break_state_output_differences_in_sample':len(tie_test),
        'tie_break_provenance_differences_in_sample':len(provenance_tie_differences),
        'tie_break_provenance_examples':provenance_tie_differences[:3],
        'tie_break_examples':tie_test[:3],
        'per_input_results':per_input,
        'exact_copy_rows':exact_copy_rows,
    }


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--out', default='/mnt/data/time_remnant_role_audit/data/results.json')
    args=ap.parse_args()
    configs=[(2,7,1),(2,7,2),(2,7,3),(3,7,2)]
    results={'experiment':'original-v2 role/provenance diagnostic',
             'model_source_note':'Reconstructed from exact transition rules and pairing description available in conversation; original source file was not attached.',
             'role_semantics':{
                 'original_root':'initial particle a', 'remnant_root':'initial particle b',
                 'single_child':'inherits parent provenance',
                 'pair_child':'inherits union of both parents provenance',
                 'strict_success':'at least one original-only survivor and no remnant-only or mixed survivors',
                 'weak_success':'at least one original-descended survivor (original-only or mixed) and no remnant-only survivors',
                 'caveat':'mixed descendants contain ancestry from both roots; whether these count as original escape is a design choice, not determined by the transition rules.'
             }, 'configs':[]}
    for n,q,t in configs:
        res=audit_config(n,q,t,12)
        # Add baseline check to validate transcription against earlier GPT/Gemini totals.
        baseline=canonical_baseline(n,q,t,12)
        res['unlabelled_canonical_baseline']={k:v for k,v in baseline.items() if k!='rows'}
        results['configs'].append(res)
    Path(args.out).parent.mkdir(parents=True,exist_ok=True)
    Path(args.out).write_text(json.dumps(results,indent=2))
    print(json.dumps([{'parameters':x['parameters'],'ordered_role_rates':x['ordered_role_rates'],
                       'exact_copy_rates':x['exact_copy_rates'],
                       'label_mismatches':x['label_vs_unlabelled_state_mismatches'],
                       'baseline':x['unlabelled_canonical_baseline']} for x in results['configs']],indent=2))

if __name__=='__main__': main()
