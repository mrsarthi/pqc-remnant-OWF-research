import argparse, json
from .model import Params
from .version1 import MODES, ObservationConfig, analyze_mode, scaling
from .analysis import write_json, write_csv

def main():
    ap=argparse.ArgumentParser(description='Version 1 hidden-state observation lab')
    ap.add_argument('--N',type=int,default=12); ap.add_argument('--s1',type=int,default=1)
    ap.add_argument('--s2',type=int,default=2); ap.add_argument('--steps',type=int,default=24)
    ap.add_argument('--mode',choices=MODES,default=None); ap.add_argument('--out',default='data/version1.json')
    a=ap.parse_args(); cfg=ObservationConfig(steps=a.steps); p=Params(a.N,a.s1,a.s2)
    modes=[a.mode] if a.mode else list(MODES)
    result={'public_parameters':vars(a),'observations':{m:analyze_mode(p,m,cfg) for m in modes},
            'scaling':{m:scaling([Params(n,a.s1,a.s2) for n in (4,8,12,16,24)],m,cfg) for m in modes},
            'classification':'Information ambiguity is measured by candidate-set size; enumeration cost is not hardness.'}
    write_json(a.out,result)
    rows=[dict(x,mode=m) for m,rs in result['scaling'].items() for x in rs]
    write_csv(a.out.replace('.json','.csv'),rows)
    print(json.dumps(result,indent=2,default=str))

if __name__=='__main__': main()
