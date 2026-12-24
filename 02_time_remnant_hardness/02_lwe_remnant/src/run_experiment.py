import json
from pathlib import Path
from experiment import run
base=Path(__file__).resolve().parents[1]
for name in ('data/raw','data/summaries','attacks','experiments','plots'):
    (base/name).mkdir(parents=True,exist_ok=True)
result=run()
(base/'data/raw/results.json').write_text(json.dumps(result,indent=2),encoding='utf8')
(base/'data/summaries/results.json').write_text(json.dumps(result['records'],indent=2),encoding='utf8')
print(json.dumps({'records':len(result['records'])},indent=2))
