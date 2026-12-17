"""Read-only admission diagnostic, outside candidate and official budget."""
import json,sys,time
from pathlib import Path
sys.path.insert(0,str(Path('cp64-cp63/stage/source').resolve()))
from psolve import curriculum as CU,hypergraph_interfaces as HI,hypergraph_programs as GP,residual_unified as U
from psolve.structural_runtime import RuntimeArena
from psolve.program_kernel import Invalid
a=RuntimeArena(None);m=U.Meter(10000000,time.monotonic()+120)
plan=CU.plan(a,json.load(open('CP64_INPUT.json')))
rows=[]
for i,ass in enumerate(plan.args[0].args):
    task=ass.args[1]
    row=dict(claim_ordinal=i)
    try:
        g=HI.graph(a,m,task)
        inc,regions=GP.seeds(a,m,g)
        row.update(admitted=True,vertices=len(g.args[1].args),identity_edges=sum(e.args[0].atom=='identity' for e in g.args[2].args),constructor_edges=sum(e.args[0].atom=='constructor' for e in g.args[2].args),incident_seeds=len(inc),region_seeds=len(regions))
    except Invalid as exc:
        row.update(admitted=False,reason=str(exc))
    rows.append(row)
print(json.dumps(rows,indent=2))
