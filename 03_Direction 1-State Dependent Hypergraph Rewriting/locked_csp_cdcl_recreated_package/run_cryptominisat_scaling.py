from pathlib import Path
import json,time,platform,math,pycryptosat
ROOT=Path(__file__).resolve().parent
def run_instance(size):
    ip=ROOT/'instances'/f'instance_n{size}_seed20261221{size:03d}.json'; cp=ip.with_suffix('.cnf'); inst=json.loads(ip.read_text()); clauses=[]; n=m=None
    for line in cp.read_text().splitlines():
        if not line or line.startswith('c'): continue
        if line.startswith('p '): _,_,n,m=line.split(); n=int(n); m=int(m)
        else: clauses.append([int(x) for x in line.split() if x!='0'])
    expected=inst['m']*2*math.comb(12,7)
    if (n,m,len(clauses))!=(inst['n'],expected,expected): raise RuntimeError('CNF mismatch')
    def check(model):
        vals=[1 if model[i] else 0 for i in range(1,n+1)]
        return all(sum(vals[i] for i in e)==6 for e in inst['factors']) and all(any((lit>0)==bool(vals[abs(lit)-1]) for lit in c) for c in clauses)
    rows=[]
    for mode,opts,explicit in [('CNF-only',{'xor':'0','seed':'1'},False),('automatic-XOR',{'xor':'1','maxxorsize':'12','seed':'1'},False),('explicit-XOR',{'xor':'0','seed':'1'},True)]:
        s=pycryptosat.Solver(threads=1,options=opts)
        for c in clauses: s.add_clause(c)
        if explicit:
            for e in inst['factors']: s.add_xor_clause([i+1 for i in e],False)
        t=time.perf_counter(); status,model=s.solve(time_limit=60); wall=time.perf_counter()-t
        row={'n':n,'instance':ip.name,'instance_seed':inst['seed'],'mode':mode,'solver':'CryptoMiniSat 5.18.1','solver_seed':'1','status':('SAT' if status is True else 'UNSAT' if status is False else 'UNKNOWN'),'wall_seconds':wall,'valid_model':check(model) if status is True else None,'stats_available':False}
        rows.append(row)
    return rows
all_rows=[]
for size in (72,84): all_rows.extend(run_instance(size))
out={'python':platform.python_version(),'results':all_rows}
(ROOT/'cryptominisat_scaling_results.json').write_text(json.dumps(out,indent=2)); print(json.dumps(out,indent=2))
