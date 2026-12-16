"""Matched exposed route-profile ablation. No primary discovery claims."""
import json
from tranche2_controls import engine
from tranche15_controls import finish
from tranche16_controls import TERM,NESTED,reports
from psolve import scoped_proof as C

fixtures=(
    ('distinct-open-debts',TERM),
    ('same-open-debt',TERM.replace('forall(y,integers(0,2),y==y)','forall(x,integers(0,2),x==x)')),
    ('two-nested-profiles',NESTED),
    ('direct-positive',TERM.replace('forall(y,integers(0,2),y==y)','True')),
    ('single-route', 'True and False'),
)
rows=[]
for name,term in fixtures:
    for active in (False,True):
        e=engine(term)
        if not active:e.propose_information=lambda *args:None
        finish(e);paid=e.m.paid
        rows.append(dict(fixture=name,information_active=active,status=e.status,paid=paid,expansions=e.expansions,
            information_attempts=len(e.information.attempted),information_reports=len(reports(e)),
            new_return_requests=sum(v['status']=='information_debt_request' and v['dependency_status']=='open' for v in e.events),
            profile_labels=[r.args[2].args[3].args[2].atom for q,r in reports(e)],
            verified=bool(e.certificate is not None and C.replay(e.a,e.m,e.root_task,e.certificate))))
print(json.dumps(dict(scope='exposed engineering ablation; suppress only CP16 proposal, prior CP4 cuts unchanged',primary_discovery=False,rows=rows),indent=2))
