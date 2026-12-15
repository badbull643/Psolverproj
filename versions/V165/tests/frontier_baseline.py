"""Literal frontier baseline: no new interpretation or specialised solver."""
import json,hashlib
from pathlib import Path
from psolve.spec import Spec
from psolve.evaluate import answer,shutdown
ROOT=Path('runs/v139_development');FIXTURE=Path('tests/fixtures/v139_frontier.json')
def main():
    f=json.loads(FIXTURE.read_text());s=Spec(f['primary']);rows=[]
    for d in f['direct_dimensions']:
        p=dict(dim=d,mod=f['modulus']);v=answer(s,p,f['direct_seconds'])
        w=v.get('witness');valid=None if w is None else s.holds(w,p) and s.val(w,p)==v['value']
        r=dict(parameters=p,cardinality=s.space(p).size(),status=v['status'],value=v.get('value'),exhausted=v.get('exhausted',False),checked=v.get('checked'),witness_checked=valid,seconds=v.get('seconds'),error=v.get('error'),witness=None if w is None else sorted(w))
        rows.append(r);print(r,flush=True)
    shutdown();(ROOT/'frontier_baseline.json').write_text(json.dumps(dict(fixture_sha256=hashlib.sha256(FIXTURE.read_bytes()).hexdigest(),encoding_sha256=hashlib.sha256(Path(f['primary']).read_bytes()).hexdigest(),rows=rows),indent=2))
if __name__=='__main__':main()
