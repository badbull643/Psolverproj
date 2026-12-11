"""Post-benchmark amendment: defer goal row and stream its degree layers."""
import json
from pathlib import Path
from lazy import solve
from verify_v6 import replay
from engine import verify
ROOT=Path(__file__).parent

def run():
    p=json.loads((ROOT/'protocol.json').read_text());old=json.loads((ROOT/'v5_protocol.json').read_text());out=[]
    for t in old['tasks']+p['tasks']:
        r=solve(t,p['support_bound'],p['node_cap'],p['work_cap'],policy='deferred-goal');r['task']=t['id']
        if r['status']=='excluded-within-bound':assert replay(t,r)[0]
        if r['status']=='separated':assert verify(t,r['certificate'])
        out.append(r);print(t['id'],r['status'],r['work'].get('columns',0),r['work'].get('endpoint_candidates',0),r['wall_ns']/1e6,flush=True)
    (ROOT/'deferred_results.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':run()
