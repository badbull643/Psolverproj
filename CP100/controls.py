"""Native baselines for all orders, sharing exactly the CP100 workload."""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from CP100.run import Workspace, ORDERS, workload, run


if __name__=='__main__':
    results = {}
    for order in (*ORDERS,'remix'):
        result = run(Workspace(),workload(order))
        if order in ORDERS:
            saved = json.loads((HERE.parent/'CP98'/('off_'+order+'.json')).read_text())
            if result['events']!=saved['events']:
                raise ValueError('native mismatch '+order)
        results[order] = result
        print(order,result['kinds']['integer'],flush=True)
    data = json.dumps(results,sort_keys=True,indent=2)+'\n'
    path = HERE/'controls.json'
    if path.exists() and path.read_text()!=data:
        raise ValueError('native reproduction mismatch')
    path.write_text(data)
