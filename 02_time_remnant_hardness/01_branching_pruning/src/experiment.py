"""Stage 2 branching/pruning experiment: systems A/B/C and controls."""
from __future__ import annotations
from collections import Counter, defaultdict
from dataclasses import dataclass
import csv, json, math, random, time

@dataclass(frozen=True)
class Candidate:
    state:int
    score:int
    index:int=0

def chaotic_step(x,M):
    # Public low-degree modular recurrence; deliberately not a cryptographic primitive.
    return (x*x + 3*x + 1) % M

def child_states(c,M,k):
    base=chaotic_step(c.state,M)
    return [Candidate((base+i) % M, chaotic_step(base+i,M), c.index*k+i) for i in range(k)]

def keep(c,M,mode,threshold):
    if mode=='none': return True
    if mode=='fixed': return c.index % 2 == 0
    if mode=='public_lcg': return ((1103515245*c.state+12345) % M) < threshold
    if mode=='chaotic': return c.score < threshold
    if mode=='random': return False  # random handled explicitly by simulation
    raise ValueError(mode)

def output(pop,M):
    return (len(pop)%M, sum(c.state for c in pop)%M, sum(c.score for c in pop)%M)

def simulate(x,lam,system='C',control='chaotic',k=2,T=None,threshold=None,rng=None):
    M=1<<lam; T=T or lam; threshold=threshold if threshold is not None else M//2
    pop=[Candidate(x,chaotic_step(x,M),0)]; rows=[]; generated=0
    for t in range(T):
        nxt=[]; pruned=[]; patterns=[]
        if system=='A':
            rows.append({'t':t,'population':1,'generated':1,'pruned':0,'surviving':1,'distinct_states':1,'scores':[],'pattern':[]}); continue
        for c in pop:
            kids=child_states(c,M,k); generated+=len(kids)
            for q in kids:
                survives = True if control=='random' and rng.random()<threshold/M else keep(q,M,control,threshold)
                (nxt if survives else pruned).append(q); patterns.append(int(survives))
        pop=nxt; rows.append({'t':t,'population':len(pop),'generated':sum(1 for _ in patterns),'pruned':len(pruned),'surviving':len(pop),'distinct_states':len(set(c.state for c in pop)),'scores':[c.score for c in pop],'pattern':patterns})
        if not pop: break
    return {'input':x,'system':system,'control':control,'lambda':lam,'M':M,'T':T,'final_population':len(pop),'final_output':output(pop,M),'history':rows,'histories_generated':generated,'final_states':[(c.state,c.score) for c in pop]}

def exhaustive(lam,system,control='chaotic',k=2,threshold=None):
    M=1<<lam; results=[]; start=time.perf_counter()
    for x in range(M): results.append(simulate(x,lam,system,control,k,threshold=threshold,rng=random.Random(x)))
    groups=Counter(tuple(r['final_output']) for r in results)
    return {'lambda':lam,'system':system,'control':control,'inputs':M,'distinct_outputs':len(groups),'min_preimages':min(groups.values()),'max_preimages':max(groups.values()),'mean_preimages':sum(groups.values())/len(groups),'runtime_seconds':time.perf_counter()-start,'results':results}

def attack_suite(lam,system,control='chaotic',k=2,threshold=None):
    M=1<<lam; table={}; start=time.perf_counter()
    for x in range(M): table.setdefault(simulate(x,lam,system,control,k,threshold=threshold,rng=random.Random(x))['final_output'],x)
    outputs=list(table); return {'lambda':lam,'system':system,'control':control,'bruteforce_candidates':M,'canonical_success':sum(1 for y in outputs if y in table)/len(outputs),'exhaustive_any_preimage_success':1.0,'random_guess_success':len(outputs)/M,'table_build_seconds':time.perf_counter()-start,'attack':'enumerate public input domain and verify forward output'}

def pruning_diagnostics(lam, control, threshold=None, k=2):
    """Aggregate exact pruning patterns over every small-domain input."""
    M = 1 << lam
    by_t = defaultdict(list)
    for x in range(M):
        result = simulate(x, lam, 'C', control, k, threshold=threshold,
                          rng=random.Random(x))
        for row in result['history']:
            by_t[row['t']].append(row)
    generations = []
    for t in sorted(by_t):
        rows = by_t[t]
        patterns = [tuple(row['pattern']) for row in rows]
        distinct_patterns = len(set(patterns))
        generations.append({
            't': t,
            'runs': len(rows),
            'mean_population_before': sum(row['generated'] for row in rows) / len(rows),
            'mean_pruned': sum(row['pruned'] for row in rows) / len(rows),
            'mean_surviving': sum(row['surviving'] for row in rows) / len(rows),
            'max_pruned': max(row['pruned'] for row in rows),
            'max_surviving': max(row['surviving'] for row in rows),
            'empty_population_runs': sum(row['surviving'] == 0 for row in rows),
            'distinct_patterns': distinct_patterns,
            'pattern_entropy_upper_bound_bits': math.log2(distinct_patterns) if distinct_patterns else 0.0,
        })
    return {'lambda': lam, 'control': control, 'threshold': threshold,
            'generations': generations}

def run():
    records=[]; attacks=[]; diagnostics=[]
    for lam in (6,8,10):
        for system in ('A','B','C'):
            controls=('none',) if system in ('A','B') else ('chaotic','fixed','public_lcg','random')
            for control in controls:
                r=exhaustive(lam,system,control,threshold=(1<<lam)//2); records.append({k:v for k,v in r.items() if k!='results'}); attacks.append(attack_suite(lam,system,control,threshold=(1<<lam)//2))
        for control in ('chaotic','fixed','public_lcg','random'):
            diagnostics.append(pruning_diagnostics(lam, control, threshold=(1<<lam)//2))
    return {'model':'M=2^lambda; x in [0,M); public low-degree recurrence; k=2; T=lambda; compact output=(count,sum_state,sum_score) mod M','records':records,'attacks':attacks,'pruning_diagnostics':diagnostics,'classification':'Attack results are finite-domain evidence only; no hardness claim'}

if __name__=='__main__': print(json.dumps(run(),indent=2))
