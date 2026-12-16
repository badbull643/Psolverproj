"""Matched CP21/22 class-transport wiring in separate source processes.

These are explicit internal conditional engineering fixtures, not
mathematical benchmarks, and never feed source proofs to the worker.
"""
import hashlib,json,os,pathlib,subprocess,sys
P=pathlib.Path(__file__).resolve().parents[1]
def arm():
    # Inherited test helpers prepend their directory to sys.path.
    # Bind the selected source package first and verify actual origin.
    import psolve
    assert pathlib.Path(psolve.__file__).resolve().parent.parent==pathlib.Path(os.environ['PYTHONPATH'].split(os.pathsep)[0]).resolve()
    from tranche2_controls import arena,CONFIG
    from tranche3_controls import start
    from tranche20_controls import lit,ref,tup
    from psolve import scoped_proof as C,proof_rules as Q,terms as T,base_objects as O
    from psolve.worker import source_hash
    a,m=arena()
    x=T.wrap(1)+1;y=T.wrap(2);z=T.wrap(4)-2
    eq1=a.term(y==x);eq2=a.term(y==z)
    source=a.term((z+7)<(z-9));goal=a.term((x+7)<(x-9))
    c=C.context(a,(eq1,eq2,source))
    calls=tuple(C.task(a,g,c) for g in (eq1,eq2,source,goal))
    anchor=C.task(a,Q.const(a,False),c)
    root=a.call('task/build',anchor,a.seq(*(lit(a,t) for t in calls)),tup(a,*(ref(a,i) for i in range(len(calls)))))
    e=start(a,m,root)
    initial=dict(programs=len(e.learn.entries),grammar=len(e.growth.defs),recursive=len(e.recursive.entries),fragments=len(e.fragments.names),services=len(e.services.entries))
    if hasattr(e,'class_matches'):initial['scoped_equality_links']=len(e.class_matches.sources)
    assert not any(initial.values())
    for _ in range(1000):
        if e.status!='searching':break
        e.expand()
    assert e.status in ('evidence_candidate','unresolved')
    paid=m.paid;expansions=e.expansions
    checked=calls[-1] in e.tasks.memo
    replay_paid=0;a.m=None
    if checked:
        # Validate conditional proof against the original exact scoped task;
        # this is not a global certification or a worker-admitted mission.
        _,meter=arena();va=O.Arena(meter)
        vt=va.unpack(a.pack(calls[-1]));vp=va.unpack(a.pack(e.tasks.memo[calls[-1]].args[2]))
        assert C.replay(va,meter,vt,vp);replay_paid=meter.paid
    def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    offer_rows=[a.unpack(z['offer']) for z in e.events if z['status']=='class_match_offered']
    uses=[a.unpack(z['offer']) for z in e.events if z['status']=='class_match_used']
    reports=dict(offers=len(offer_rows),uses=len(uses),covered=sum(z['status']=='class_match_covered_by_other_route' for z in e.events),
        offered_rewrites=[len(o.args[0].args[2].args) for o in offer_rows],used_rewrites=[len(o.args[0].args[2].args) for o in uses],
        offer_paid=[o.args[1].atom for o in offer_rows],reconstruction_and_settlement_paid=[])
    if hasattr(e,'class_matches'):
        reports['reconstruction_and_settlement_paid']=[u.args[2].atom for u in e.class_matches.uses]
    assert all(t in e.tasks.memo for t in calls[:3])
    return dict(source=source_hash(),input=digest(a.pack(root)),config=digest(CONFIG),initial=initial,
        outcome=e.status,checked_sources=3,target_checked=checked,fresh_conditional_replay=checked,
        paid=paid,expansions=expansions,replay_paid=replay_paid,**reports,global_proof=False,primary_discovery=False)

if __name__=='__main__':
    if sys.argv[1:]==['--arm']:print(json.dumps(arm()));sys.exit()
    assert len(sys.argv)==2,'pass the exact CP21 strict_source'
    def run(source):
        env=dict(os.environ,PYTHONPATH=str(source)+os.pathsep+str(P/'engineering'),PYTHONDONTWRITEBYTECODE='1')
        return json.loads(subprocess.check_output([sys.executable,'-B',__file__,'--arm'],env=env))
    base=run(pathlib.Path(sys.argv[1]).resolve());live=run(P/'strict_source')
    for k in ('input','config'):assert base[k]==live[k],k
    assert base['source']!=live['source']
    assert base['outcome']=='unresolved' and not base['target_checked'] and base['uses']==0
    assert live['outcome']=='evidence_candidate' and live['target_checked'] and live['fresh_conditional_replay']
    assert live['offers']==2 and live['uses']==1 and live['covered']==1 and live['used_rewrites']==[3]
    print(json.dumps(dict(fixture='matched exposed internal conditional structural transport; no mathematical discovery',
        CP21=base,CP22=live,primary_discovery=False,scope='Conditional comparison receipts only. A false premise is intentionally used to disable unconditional elementary proof in this engineering control. Costs across distinct outcomes are not an efficiency comparison.'),indent=2))
