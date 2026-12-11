import json,hashlib
from pathlib import Path
from engine import run
p=Path('protocol.json'); assert hashlib.sha256(p.read_bytes()).hexdigest()==Path('PROTOCOL.sha256').read_text().split()[0]
protocol=json.loads(p.read_text())
with open('results.jsonl','w') as out:
    for c in protocol['cases']:
        for arm in protocol['arms']:
            r=run(c,arm,protocol['cap']); out.write(json.dumps(r)+'\n');out.flush()
            print(c['id'],arm,r['status'],r.get('count'),round(r['ms'],2),r['work'].get('branches',r['work'].get('cells')),flush=True)
