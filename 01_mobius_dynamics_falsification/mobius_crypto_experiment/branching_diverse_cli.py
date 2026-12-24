import argparse,json
from .branching_diverse import campaign
from .analysis import write_json
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--out',default='data/branching_diverse.json'); a=ap.parse_args(); r=campaign(); write_json(a.out,r); print(json.dumps(r,indent=2,default=str))
if __name__=='__main__': main()
