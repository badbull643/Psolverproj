"""Exposed, matched heterogeneous structural workload; not held-out discovery."""
import json,time
from collections import Counter
from tranche2_controls import arena,CONFIG,engine
from tranche5_controls import until
from tranche6_controls import alternate
from tranche15_controls import TERM as RECURSIVE
from tranche16_controls import TERM as INFORMATION
from tranche21_controls import root
from tranche32_controls import mixed
from tranche33_controls import original_outputs
from tranche34_controls import enabled,rows,projections
from psolve import strategy_handoff as SH, scoped_proof as C, proof_rules as Q, mission,base_engine as B,operation_algebra as A
from psolve.discovery import Discovery

def done(e):return until(e,lambda x:x.status!='searching',cap=8000)
def nested(on):
    a,m=arena();m.cap=8_000_000;m.deadline=time.monotonic()+60
    anchor=C.task(a,Q.const(a,False))
    p=B.mission_task(a,dict(schema=mission.SCHEMA,kind='evaluate',parameters={},term=RECURSIVE))
    p=C.task(a,p.args[0])
    x=a.call('strategy/structural-example',a.atom('first'),a.seq(a.atom('second')))
    y=a.call('grammar/structural-example',a.symbol('candidate'))
    tasks=(p,SH.observation_demand(a,anchor,'inspect',(x,)),
           SH.observation_demand(a,anchor,'transform',(x,a.atom(1),y)),
           SH.observation_demand(a,anchor,'compare',(x,y)),
           SH.observation_demand(a,anchor,'count',(y,)))
    e=Discovery(a,m,root(a,anchor,tasks),dict(CONFIG,paid_cap=8_000_000,wall_seconds=60,frontier_states=1000,structural_handoffs=on))
    e.initialize();return e,tasks

def describe(e):
    a=e.a
    vals=rows(e,'structural_strategy_value_used')
    return dict(status=e.status,paid=e.m.paid,expansions=e.expansions,
        acquired_projections=len(projections(e)),fresh_checked_name_calls=len(rows(e,'structural_strategy_name_reused')),
        dispatch_handoffs=dict(Counter(x['dependency'] for x in rows(e,'structural_handoff_used'))),
        live_values=dict(Counter(x['value_kind'] for x in vals)),
        live_sources=dict(Counter(x['source_kind'] for x in vals)),
        grammar_definitions=len(e.growth.defs),recursive_definitions=len(e.recursive.entries),
        recursive_requests=len(rows(e,'recursive_self_request')),
        recursive_adoptions=len(rows(e,'acquired_recursive_reused')),
        collective_frontier_widths=sorted({len(c.args) for q,r in e.tasks.memo.items() if q.op=='task/information' for c in r.args[2].args[0].args[3].args}),
        alias_deferrals=len(e.aliases.deferred),meta_trial_paid=sum(n for k,n in e.m.count.items() if k.startswith('meta_trial_')))
def arm(factory):
    b=done(factory());e=done(enabled(factory()))
    assert b.status==e.status
    if e.status=='certificate_candidate':
        assert C.replay(e.a,e.m,e.root_task,e.certificate)
        assert C.replay(b.a,b.m,b.root_task,b.certificate)
    return dict(CP33_compatible=describe(b),CP34=describe(e))
def main():
    result=dict(fixture='exposed structural integration only',primary_discovery=False)
    result['information']=arm(lambda:engine(INFORMATION))
    result['recursive']=arm(lambda:engine(RECURSIVE))
    # Run the grammar/scheduler workload through actual selection and named
    # witness use (not just report construction), keep subsequent bounded work.
    g0=alternate(3,1);g1=enabled(alternate(3,1))
    for g in (g0,g1):
        for _ in range(1200):
            if g.status!='searching':break
            g.expand()
    result['grammar_scheduler']=dict(bound='1200 transitions, not terminal',CP33_compatible=describe(g0),CP34=describe(g1))
    b,bt=nested(False);e,et=nested(True);done(b);done(e)
    assert b.status==e.status=='evidence_candidate'
    for q,r in zip(bt,et):
        assert b.a.pack(b.tasks.memo[q].args[1])==e.a.pack(e.tasks.memo[r].args[1]) or q.op=='task/evaluate'
    assert original_outputs(e,b)==4
    result['heterogeneous_single_root']=dict(CP33_compatible=describe(b),CP34=describe(e),checked_ordinary_requests=len(et),matched_synthesis_outputs=4)
    b=done(mixed(0));e=done(enabled(mixed(0)))
    result['mixed_population']=dict(CP33_compatible=describe(b),CP34=describe(e),matched_synthesis_outputs=original_outputs(e,b))
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
