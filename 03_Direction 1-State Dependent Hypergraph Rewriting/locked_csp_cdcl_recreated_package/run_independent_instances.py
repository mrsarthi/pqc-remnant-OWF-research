from pathlib import Path
import json, time, csv, multiprocessing as mp, itertools, statistics
ROOT=Path(__file__).resolve().parent; INST=ROOT/'instances'
SEEDS={96:[20261222096,20261222097,20261222098,20261222099],108:[20261222108,20261222109,20261222110,20261222111]}
def rank2(rows,n):
    a=[sum(1<<v for v in e) for e in rows]; r=0
    for c in range(n):
        p=next((i for i in range(r,len(a)) if (a[i]>>c)&1),None)
        if p is None: continue
        a[r],a[p]=a[p],a[r]
        for i in range(len(a)):
            if i!=r and ((a[i]>>c)&1): a[i]^=a[r]
        r+=1
    return r
def audit(seed,n):
    d=json.loads((INST/f'instance_n{n}_seed{seed}.json').read_text()); fs=d['factors']; deg=[0]*n
    structural=all(len(e)==12 and len(set(e))==12 and all(0<=v<n for v in e) for e in fs)
    for e in fs:
        for v in e: deg[v]+=1
    planted=d['planted']; exact=all(sum(planted[v] for v in e)==6 for e in fs)
    cnf=INST/f'instance_n{n}_seed{seed}.cnf'; lines=cnf.read_text().splitlines(); hdr=next(x for x in lines if x.startswith('p ')).split(); clauses=[list(map(int,x.split()[:-1])) for x in lines if x and not x.startswith(('c','p'))]
    cnf_ok=len(clauses)==int(hdr[3]) and all(any((lit>0)==bool(planted[abs(lit)-1]) for lit in c) for c in clauses)
    rank=rank2(fs,n)
    return {'n':n,'seed':seed,'structural':structural,'regular_L5':all(x==5 for x in deg),'planted_exact6':exact,'cnf_corresponds':cnf_ok,'gf2_rank':rank,'gf2_nullity':n-rank,'expected_nullity':7*n//12}
def worker(n,seed,mode,solver_seed,limit,q):
    import pycryptosat
    d=json.loads((INST/f'instance_n{n}_seed{seed}.json').read_text()); cnf=(INST/f'instance_n{n}_seed{seed}.cnf').read_text().splitlines(); clauses=[]
    for x in cnf:
        if x and not x.startswith(('c','p')): clauses.append([int(v) for v in x.split() if v!='0'])
    opts={'xor':'0','seed':str(solver_seed)}; s=pycryptosat.Solver(threads=1,options=opts)
    for c in clauses:s.add_clause(c)
    if mode=='explicit-XOR':
        for e in d['factors']:s.add_xor_clause([v+1 for v in e],False)
    t=time.perf_counter(); st,model=s.solve(time_limit=limit); wall=time.perf_counter()-t
    row={'n':n,'instance_seed':seed,'solver_seed':solver_seed,'configuration':mode,'limit':limit,'wall_seconds':wall,'status':'SAT' if st is True else 'UNSAT' if st is False else 'TIMEOUT/UNKNOWN','valid_integer':None,'valid_cnf':None,'solution_class':None}
    if st is True:
        vals=[int(bool(model[i])) for i in range(1,n+1)]; row['valid_integer']=all(sum(vals[v] for v in e)==6 for e in d['factors']); row['valid_cnf']=all(any((lit>0)==bool(vals[abs(lit)-1]) for lit in c) for c in clauses); p=d['planted']; row['solution_class']='planted' if vals==p else 'complement' if vals==[1-x for x in p] else 'other-valid' if row['valid_integer'] and row['valid_cnf'] else 'invalid'
    q.put(row)
def run(n,seed,mode,ss,limit):
    q=mp.Queue(); p=mp.Process(target=worker,args=(n,seed,mode,ss,limit,q)); p.start(); p.join(limit+5)
    if p.is_alive():p.terminate();p.join();return {'n':n,'instance_seed':seed,'solver_seed':ss,'configuration':mode,'limit':limit,'wall_seconds':limit,'status':'TIMEOUT/UNKNOWN','valid_integer':None,'valid_cnf':None,'solution_class':None,'external_timeout':True}
    return q.get() if not q.empty() else {'n':n,'instance_seed':seed,'solver_seed':ss,'configuration':mode,'limit':limit,'status':'TIMEOUT/UNKNOWN','error':'worker exited'}
if __name__=='__main__':
    mp.freeze_support(); audits=[]; rows=[]
    for n,ss in SEEDS.items():
        for seed in ss:
            audits.append(audit(seed,n)); rows += [run(n,seed,'CNF-only',1,60),run(n,seed,'explicit-XOR',1,60)]
    for r in list(rows):
        if r['status']=='TIMEOUT/UNKNOWN':
            rows += [run(r['n'],r['instance_seed'],r['configuration'],2,60),run(r['n'],r['instance_seed'],r['configuration'],3,60)]
    for n in (96,108):
        hard=[r for r in rows if r['n']==n and r['status']=='TIMEOUT/UNKNOWN']
        if hard:
            rep=hard[0]['instance_seed']; rows += [run(n,rep,'CNF-only',1,300),run(n,rep,'explicit-XOR',1,300)]
    out={'audits':audits,'results':rows}; (ROOT/'independent_instances_results.json').write_text(json.dumps(out,indent=2))
    with open(ROOT/'independent_instances_results.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=sorted({k for r in rows for k in r}));w.writeheader();w.writerows(rows)
    print(json.dumps(out,indent=2))
