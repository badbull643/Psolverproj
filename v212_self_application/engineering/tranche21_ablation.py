"""Matched subprocess structural acquisition control; not external missions.

Run against a CP20 strict_source directory and the current source. The
fixture is identical in both processes and uses only CP20 constructors.
"""
import hashlib,json,os,pathlib,subprocess,sys
P=pathlib.Path(__file__).resolve().parents[1]

def run_arm():
    # Inherited engineering helpers prepend their local source directory.
    # Bind the actual package first, from this arm's explicit PYTHONPATH.
    import psolve
    assert pathlib.Path(psolve.__file__).resolve().parent.parent==pathlib.Path(os.environ["PYTHONPATH"].split(os.pathsep)[0]).resolve()
    from tranche2_controls import arena,CONFIG
    from tranche3_controls import start,finish
    from tranche20_controls import lit,ref,tup,lift_name_service
    from psolve import dependent_build as DB,scoped_proof as C,terms as T
    from psolve.worker import source_hash
    a,m=arena()
    terms=tuple(a.term(T.named('given',T.member(T.var(w),T.var('S')))) for w in ('u','v','w','z'))
    c=C.context(a,terms);ps=tuple(C.task(a,x,c) for x in terms)
    d=lift_name_service(a)
    calls=tuple(DB.service_task(a,ps[0],d,(p,)) for p in ps[:3])
    q=a.call('task/build',ps[0],a.seq(*(lit(a,t) for t in calls)),tup(a,*(ref(a,i) for i in range(3))))
    e=start(a,m,q)
    initial=dict(programs=len(e.learn.entries),grammar=len(e.growth.defs),recursive=len(e.recursive.entries),fragments=len(e.fragments.names))
    if hasattr(e,'services'):initial['services']=len(e.services.entries)
    assert not any(initial.values())
    finish(e,'evidence_candidate')
    def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    stats=e.stats()
    return dict(source=source_hash(),input=digest(a.pack(q)),config=digest(CONFIG),output=digest(a.pack(e.tasks.memo[q])),
        outcome=e.status,initial=initial,paid=m.paid,expansions=stats['expansions'],events=len(e.events),
        acquired=sum(z['status']=='service_contract_acquired' for z in e.events),uses=sum(z['status']=='service_contract_used' for z in e.events),
        checked_dependencies=sum(z['status']=='service_contract_dependency_checked' for z in e.events))

if __name__=='__main__':
    if sys.argv[1:] == ['--arm']:print(json.dumps(run_arm()));sys.exit(0)
    assert len(sys.argv)==2,'pass exact CP20 strict_source'
    def arm(source):
        env=dict(os.environ,PYTHONPATH=str(source)+os.pathsep+str(P/'engineering'),PYTHONDONTWRITEBYTECODE='1')
        return json.loads(subprocess.check_output([sys.executable,'-B',__file__,'--arm'],env=env))
    baseline=arm(pathlib.Path(sys.argv[1]).resolve());current=arm(P/'strict_source')
    for field in ('input','config','output','outcome'):assert baseline[field]==current[field],field
    assert baseline['acquired']==baseline['uses']==0
    assert current['acquired']==current['uses']==1 and current['checked_dependencies']==2
    print(json.dumps(dict(fixture='matched internal exposed structural calls, not external mathematical discovery',
        CP20=baseline,CP21=current,paid_delta=current['paid']-baseline['paid'],paid_percent=100*(current['paid']/baseline['paid']-1),
        same_output=True,primary_discovery=False),indent=2))
