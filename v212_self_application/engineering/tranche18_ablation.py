"""Matched exposed curricula on exact CP17 and CP18 source trees."""
import json,re,sys
from tranche2_controls import arena,CONFIG
from tranche8_controls import row,finish
from tranche15_controls import TERM
from psolve import curriculum as CU
def shifted(n):return re.sub(r'\d+',lambda x:str(int(x.group())+n),TERM)
data=dict(schema=CU.SCHEMA,branch_paid_cap=1_000_000,branch_steps=1000,tasks=[
    row('train',TERM),row('validate',shifted(10)),row('transfer',shifted(20)),row('transfer',shifted(30).replace('39==39','39==40'))])
out=[]
for selective in (False,True):
    a,m=arena();s=finish(CU.Curriculum(a,m,CONFIG,CU.plan(a,data),selective=selective))
    reports=[]
    for r in s.history:
        d=a.value(r.args[8]);reports.append(dict(role=r.args[0].args[0].atom,arm=r.args[0].args[2].atom,outcome=r.args[1].atom,
            cost=r.args[4].atom,setup=d.get('setup_paid',0),inherited_recursive=d.get('inherited_recursive',0),
            recursive_hits=d.get('recursive_hits',0),recursive_failures=d.get('recursive_failures',0)))
    out.append(dict(selective=selective,paid=m.paid,ticks=s.ticks,preferred=s.selection.args[1].atom,
        final_recursive_names=len(s.catalogue.args[4].args[0].args) if len(s.catalogue.args)==5 else 0,reports=reports))
print(json.dumps(dict(source=sys.argv[1],primary_discovery=False,modes=out),indent=2))
