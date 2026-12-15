"""Post-test manual witness diagnostics. Not supplied to engine or scored as autonomous solves."""
import json
from pathlib import Path
from psolve import growth as G
from replay import reference
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text())
a=('arg',0);b=('arg',1)
lo='object_643aa3acf7ec8c48d2fed955';hi='object_282721a47c76b5d57a9d6f2d'
witnesses={'10':('op','pair',('call',lo,a,b),('call',hi,a,b)),
           '20':('op','lt',b,('call',hi,('op','first',a),('op','second',a)))}
results={}
for i,p in witnesses.items():
    target=read(ROOT/'cases'/(i+'.json'));defs,_=G.validate_catalogue(read(ROOT/'results/cut'/i/'before.json'))
    _,rows=G.rows_of(target);flat=G.expanded(p,defs);cert=dict(kind='finite_construction_v178',task_digest=G.digest(target),task=target,program=p,expansion=flat,
      grammar_cost=G.cost(p),elementary_cost=G.cost(flat),definitions=list(defs.values()),rows=len(rows),used_names=sorted({u[1] for u in G.walk_expr(p) if u[0]=='call'}))
    assert G.verify_expression(cert)['contract_verified'] and all(reference(i,row,flat) for row in rows)
    results[i]=dict(manual_diagnostic_not_engine_output=True,certificate=cert,checked_rows=len(rows))
# Verify all diagnostic certificates, including expanded symbolic path.
for p in sorted((ROOT/'diagnostics').glob('*/*/answer.json')):
    r=read(p);c=r['certificate']
    if c:
        checked=G.verify_proof(c) if c['kind']=='replayed_procedure_v178' else G.verify_expression(c)
        assert checked==r['verification'];(p.parent/'replay.json').write_text(json.dumps(checked,indent=1))
(ROOT/'diagnostics'/'manual_witnesses.json').write_text(json.dumps(results,indent=1)+'\n')
for i,x in results.items():print(i,'expressible; manually composed witness (NOT a solve)',x['certificate']['grammar_cost'],x['certificate']['elementary_cost'],x['checked_rows'])
