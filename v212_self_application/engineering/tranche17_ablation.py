"""Identical exposed controls on exact CP16 and CP17 source trees.

Run this script twice with PYTHONPATH pointing at the corresponding
strict_source and engineering directories. These are not unknown problems.
"""
import json,sys
from tranche2_controls import engine
from tranche15_controls import finish
from tranche16_controls import TERM,NESTED,reports
from psolve import scoped_proof as C

rows=[]
fixtures=(('distinct-open-debts',TERM),
    ('same-open-debt',TERM.replace('forall(y,integers(0,2),y==y)','forall(x,integers(0,2),x==x)')),
    ('two-nested-profiles',NESTED),
    ('direct-positive',TERM.replace('forall(y,integers(0,2),y==y)','True')),
    ('single-route','True and False'))
for name,term in fixtures:
    e=finish(engine(term));paid=e.m.paid
    rows.append(dict(fixture=name,status=e.status,paid=paid,expansions=e.expansions,
        information_reports=len(reports(e)),representation_reports=sum(q.op=='task/representation' for q in e.tasks.memo),
        return_attempts=sum(v['status']=='information_debt_request' and v['dependency_status']=='open' for v in e.events),
        questions_consumed=sum(v['status']=='representation_question_consumed' and v['dependency_status']=='open' for v in e.events),
        verified=bool(e.certificate is not None and C.replay(e.a,e.m,e.root_task,e.certificate))))
print(json.dumps(dict(source=sys.argv[1],primary_discovery=False,rows=rows),indent=2))
