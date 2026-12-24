from pathlib import Path
import importlib.util, json, time, sys

ROOT=Path(__file__).resolve().parents[3]
MODEL_PATH=ROOT/'01_mobius_dynamics_falsification'/'experiments'/'logistic_branching_v2'/'experiment.py'
spec=importlib.util.spec_from_file_location('frozen_model',MODEL_PATH)
model=importlib.util.module_from_spec(spec); sys.modules['frozen_model']=model; spec.loader.exec_module(model)

def edges(state,N): return model.mobius_neighbours(state[0],N)
def child(state,edge,p,a,b,tn,td,limit):
    c=model.advance_child(state,edge,p,a,b); Q=1<<p
    return c if c[1]*td>=tn*Q and c[2]<limit else None

def forward(initial,N,T,p,limit):
    paths=[(initial,())]; checks=0
    for _ in range(T):
        nxt=[]
        for state,path in paths:
            for edge in edges(state,N):
                checks+=1; c=child(state,edge,p,4,1,1,2,limit)
                if c is not None: nxt.append((c,path+(edge.edge_id,)))
        paths=nxt
        if not paths: break
    return paths,checks

def backward(target,N,T,p,limit):
    frontier={target:()}; checks=0
    for _ in range(T):
        prev={}
        for wanted,path in frontier.items():
            for u in range(2*N):
                for x in range((1<<p)+1):
                    for d in range(limit):
                        state=(u,x,d)
                        for edge in edges(state,N):
                            checks+=1
                            if child(state,edge,p,4,1,1,2,limit)==wanted and state not in prev:
                                prev[state]=(edge.edge_id,)+path
        frontier=prev
        if not frontier: break
    item=next(iter(frontier.items()),(None,None))
    return item,checks

def run_case(N,T,p,limit):
    Q=1<<p; initial=(0,Q//2,0)
    paths,fw=forward(initial,N,T,p,limit)
    if not paths: return {'N':N,'T':T,'p':p,'raw_histories':3**T,'valid_paths':0,'forward_checks':fw,'backward_found':False}
    target=paths[0][0]; started=time.perf_counter()
    (root,witness),bw=backward(target,N,T,p,limit)
    return {'N':N,'T':T,'p':p,'decay_limit':limit,'raw_histories':3**T,
            'valid_paths':len(paths),'target':list(target),'forward_checks':fw,
            'backward_checks':bw,'backward_found':root is not None,
            'backward_root':list(root) if root else None,'backward_seconds':time.perf_counter()-started,
            'witness':list(witness) if witness else None,'verification':root is not None}

def main():
    rows=[run_case(*args) for args in ((2,2,3,20),(2,3,3,20),(3,3,3,20),(3,4,4,30))]
    out=ROOT/'02_time_remnant_hardness'/'03_history_attack'/'data'; out.mkdir(parents=True,exist_ok=True)
    payload={'seed':20261219,'model_source':str(MODEL_PATH),'rows':rows}
    (out/'results.json').write_text(json.dumps(payload,indent=2),encoding='utf8')
    print(json.dumps(payload,indent=2))
if __name__=='__main__': main()
