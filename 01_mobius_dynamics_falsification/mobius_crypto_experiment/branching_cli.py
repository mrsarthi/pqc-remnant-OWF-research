import argparse,json
from .branching_baseline import run,scaling,theoretical_nodes
from .analysis import write_json
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--N',type=int,default=12); ap.add_argument('--T',type=int,default=8); ap.add_argument('--k',type=int,default=2); ap.add_argument('--geometry',choices=['mobius','cycle'],default='mobius'); ap.add_argument('--out',default='data/branching_baseline.json'); a=ap.parse_args(); r={'single_run':run(a.N,a.T,a.k,0.0,a.geometry),'scaling':scaling(a.N,geometry=a.geometry),'theory':'2*k^T generated leaves before pruning'}; write_json(a.out,r); print(json.dumps(r,indent=2,default=str))
if __name__=='__main__': main()
