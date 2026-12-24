from pathlib import Path
import json,time,platform,multiprocessing as mp
ROOT=Path(__file__).resolve().parent
def worker(size,mode,seed,q):
    import pycryptosat
    ip=ROOT/'instances'/f'instance_n{size}_seed20261221{size:03d}.json'; cp=ip.with_suffix('.cnf'); inst=json.loads(ip.read_text()); clauses=[]; n=m=None
    for line in cp.read_text().splitlines():
        if not line or line.startswith('c'): continue
        if line.startswith('p '): _,_,n,m=line.split(); n=int(n); m=int(m)
        else: clauses.append([int(x) for x in line.split() if x!='0'])
    opts={'xor':'1','maxxorsize':'12','seed':'1'} if mode=='automatic-XOR' else {'xor':'0','seed':str(seed)}
    s=pycryptosat.Solver(threads=1,options=opts)
    for c in clauses: s.add_clause(c)
    if mode=='explicit-XOR':
        for e in inst['factors']: s.add_xor_clause([i+1 for i in e],False)
    t=time.perf_counter(); status,model=s.solve(time_limit=60); wall=time.perf_counter()-t
    row={'n':n,'instance_seed':inst['seed'],'solver_seed':seed,'configuration':mode,'solver':'CryptoMiniSat 5.18.1','wall_seconds':wall,'status':('SAT' if status is True else 'UNSAT' if status is False else 'TIMEOUT/UNKNOWN'),'valid_integer':None,'valid_cnf':None,'solution_class':None}
    if status is True:
        vals=[1 if model[i] else 0 for i in range(1,n+1)]; row['valid_integer']=all(sum(vals[i] for i in e)==6 for e in inst['factors']); row['valid_cnf']=all(any((lit>0)==bool(vals[abs(lit)-1]) for lit in c) for c in clauses)
        planted=inst['planted']; comp=[1-x for x in planted]
        row['solution_class']='planted' if vals==planted else 'complement' if vals==comp else 'other-valid' if row['valid_integer'] and row['valid_cnf'] else 'invalid'
    q.put(row)
def one(size,mode,seed):
    q=mp.Queue(); p=mp.Process(target=worker,args=(size,mode,seed,q)); p.start(); p.join(65)
    if p.is_alive():
        p.terminate(); p.join()
        return {'n':size,'instance_seed':20261221000+size,'solver_seed':seed,'configuration':mode,'solver':'CryptoMiniSat 5.18.1','wall_seconds':60,'status':'TIMEOUT/UNKNOWN','valid_integer':None,'valid_cnf':None,'solution_class':None,'enforced_external_timeout':True}
    return q.get() if not q.empty() else {'n':size,'solver_seed':seed,'configuration':mode,'status':'TIMEOUT/UNKNOWN','wall_seconds':60,'error':'worker exited without result'}
if __name__=='__main__':
    mp.freeze_support(); rows=[]
    for size in (84,96,108):
        for seed in (1,2,3): rows.append(one(size,'CNF-only',seed))
        for seed in (1,2,3): rows.append(one(size,'explicit-XOR',seed))
        if size in (96,108): rows.append(one(size,'automatic-XOR',1))
    out={'python':platform.python_version(),'timeout_seconds':60,'results':rows}
    (ROOT/'cryptominisat_seed_scaling_results.json').write_text(json.dumps(out,indent=2)); print(json.dumps(out,indent=2))
