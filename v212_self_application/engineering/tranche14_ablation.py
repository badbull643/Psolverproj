"""Exposed matched wiring contrasts; do not use as prospective discovery data."""
import json
from tranche14_controls import fixture,DirectOnly,events
from psolve import discovery as D,scoped_proof as C
from psolve.residual_unified import Stop
rows=[]
for cost in (0,1):
    for target in (4,7):
        for label,cls in (('direct-only',DirectOnly),('repair-live',D.Discovery)):
            e=fixture(target=target,cls=cls,cost=cost)
            assert not e.learn.entries and not e.growth.defs
            stop=None
            try:
                for _ in range(1700):
                    if e.status!='searching':break
                    e.expand()
            except Stop as exc:stop=str(exc)
            status='bounded-cap' if e.status=='searching' else e.status
            row=dict(syntax_cost=cost,fixture=f'x+x=={target}',mode=label,status=status,
                     stop=stop or ('expansion cap' if status=='bounded-cap' else None),
                     paid=e.m.paid,expansions=e.expansions,
                     repair_tasks=len(events(e,'typed_repair_task_generated')),
                     repair_candidates=sum(r['count'] for r in events(e,'typed_repair_candidates_checked')),
                     repair_proposed=len(events(e,'typed_repair_candidate_proposed')),
                     repair_repeats=len(events(e,'typed_repair_exact_repeat')))
            row['replayed']=bool(e.certificate and C.replay(e.a,e.m,e.root_task,e.certificate))
            rows.append(row)
print(json.dumps(dict(primary_discovery=False,limitations='Exposed, selected structural wiring fixtures. Direct-only in-process subclass suppresses only repair proposals. No mathematical performance or generalization inference.',rows=rows),indent=2))
