import argparse,json
from .branching_compression import run
from .analysis import write_json
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--out',default='data/branching_compression.json'); a=ap.parse_args(); r=run(); write_json(a.out,r); print(json.dumps(r,indent=2,default=str))
if __name__=='__main__': main()
