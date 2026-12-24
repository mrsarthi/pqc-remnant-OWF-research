import json
from pathlib import Path
from experiment import run
base=Path(__file__).resolve().parents[1]; out=base/'data'/'summaries'; out.mkdir(parents=True,exist_ok=True)
raw=base/'data'/'raw'; raw.mkdir(parents=True,exist_ok=True)
result=run(); (out/'results.json').write_text(json.dumps(result,indent=2),encoding='utf8')
(raw/'pruning_diagnostics.json').write_text(json.dumps(result['pruning_diagnostics'],indent=2),encoding='utf8')
with (out/'scaling.csv').open('w',newline='',encoding='utf8') as f:
 import csv
 rows=result['records']; w=csv.DictWriter(f,fieldnames=['lambda','system','control','inputs','distinct_outputs','min_preimages','max_preimages','mean_preimages','runtime_seconds']); w.writeheader(); w.writerows(rows)
with (out/'attacks.csv').open('w',newline='',encoding='utf8') as f:
 import csv
 rows=result['attacks']; w=csv.DictWriter(f,fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
print(json.dumps({'records':len(result['records']),'attacks':len(result['attacks'])},indent=2))
