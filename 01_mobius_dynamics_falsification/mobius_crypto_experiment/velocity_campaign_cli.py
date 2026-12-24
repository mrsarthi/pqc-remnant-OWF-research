import argparse,json
from .velocity_campaign import run_campaign
from .analysis import write_json
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--N',type=int,default=8); ap.add_argument('--steps',type=int,default=16); ap.add_argument('--out',default='data/velocity_campaign.json'); a=ap.parse_args(); r=run_campaign(a.N,a.steps); write_json(a.out,r); print(json.dumps(r,indent=2,default=str))
if __name__=='__main__': main()
