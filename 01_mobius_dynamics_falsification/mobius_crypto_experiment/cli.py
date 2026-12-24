from __future__ import annotations
import argparse, json
from .model import Params
from .attacks import trajectory, cycle_detect, predecessors, algebraic_summary
from .analysis import symbolic_metrics, write_json, write_csv

def main():
    ap=argparse.ArgumentParser(description='Adversarial Möbius dynamics laboratory')
    ap.add_argument('--N',type=int,default=12); ap.add_argument('--s1',type=int,default=1); ap.add_argument('--s2',type=int,default=2)
    ap.add_argument('--steps',type=int,default=100); ap.add_argument('--out',default='data/run.json')
    a=ap.parse_args(); p=Params(a.N,a.s1,a.s2); initial=((0,1),(a.N//2,-1))
    tr=trajectory(initial,p,a.steps); cyc=cycle_detect(initial,p)
    seq=''.join('C' if x['collision'] else '.' for x in tr)
    result={'parameters':vars(a),'initial_state':initial,'trajectory':tr,'cycle':vars(cyc),
            'algebraic_attack':algebraic_summary(initial,p),'symbolic_metrics':symbolic_metrics(seq)}
    write_json(a.out,result); write_csv(a.out.replace('.json','.csv'),tr)
    print(json.dumps({k:v for k,v in result.items() if k!='trajectory'},indent=2,default=str))

if __name__=='__main__': main()

