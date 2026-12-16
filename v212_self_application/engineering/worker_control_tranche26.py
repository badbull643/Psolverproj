"""Live standalone proof-return uses CP26's reified checked-name service.
Exposed failed-return wiring only, with exact CP25 source as matched baseline.
"""
import json,os,pathlib,subprocess,sys,tempfile
P=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'strict_source'))
from psolve import base_objects as O,mission,operation_algebra as A
CONFIG=dict(paid_cap=3_000_000,wall_seconds=20,syntax_cost=1,syntax_terms=200,
            proof_steps=16,frontier_states=200,checkpoint_every=10,
            memory_bytes=256*1024*1024,library_cap=16,construction_search=True)
assert len(sys.argv)==2,'pass exact CP25 strict_source directory'
with tempfile.TemporaryDirectory(prefix='v212-ops-') as td:
    root=pathlib.Path(td)
    (root/'input.json').write_text(json.dumps(dict(schema=mission.SCHEMA,kind='evaluate',parameters={},term='True and False')))
    (root/'config.json').write_text(json.dumps(CONFIG))
    args=[sys.executable,'-B','-m','psolve.worker','--input',str(root/'input.json'),'--config',str(root/'config.json')]
    def run(d,*extra,source=P/'strict_source'):
        env=dict(os.environ,PYTHONPATH=str(source),PYTHONDONTWRITEBYTECODE='1')
        subprocess.run(args+['--directory',str(root/d),*extra],env=env,check=True)
        return json.loads((root/d/'result.json').read_text())
    def events(d):return [json.loads(r)['event'] for r in (root/d/'events.jsonl').read_text().splitlines()]
    base=run('baseline',source=pathlib.Path(sys.argv[1]).resolve());full=run('full');ev=events('full')
    for r in (full,base):assert r['status']=='unresolved' and not r['verified'] and 'certificate' not in r
    assert full['identity']['source']!=base['identity']['source']
    for k in ('input','config'):assert full['identity'][k]==base['identity'][k]
    startup=next(z for z in ev if z['status']=='startup')
    assert startup['derived_library_size']==startup['initial_grammar_definitions']==startup['initial_recursive_programs']==startup['initial_task_fragments']==startup['initial_service_contracts']==0
    assert startup['core_structural_operations']==list(A.SPECS)
    assert not startup['initial_prior_knowledge'] and startup['host_registry']==['proof-local-prepare']
    a=O.Arena();name=A.core(a,'checked-name').args[3]
    calls=[z for z in ev if z['status']=='structural_service_checked' and a.unpack(z['definition']) is name]
    assert calls and any(z['status']=='synthesized_return_generated' for z in ev)
    for z in calls:
        t,v,p=O.need(a.unpack(z['result']),'task/result',3)
        r=O.need(v,'result/checked-service',1)[0];assert r.args[0].op=='task/name'
        assert r.args[2] is a.call('proof/task-dependency',t.args[2].args[0])
        assert O.need(p,'evidence/checked-construction',3)[1].args==(r,)
    wait=next(z for z in ev if z['status']=='worklet_suspended' and (lambda q:q.op=='task/service' and q.args[1] is name)(a.unpack(z['dependency'])))
    n=sum(z['status']=='worklet_slice' for z in ev[:ev.index(wait)+1])+1
    paused=run('resumed','--slice-expansions',str(n));assert paused['status']=='paused'
    def checkpoint(d):return json.loads((root/d/'checkpoint.json').read_text())
    state=O.need(a.unpack(checkpoint('resumed')['state']),'search/v212-fusion-snapshot',18)
    assert any(t.op=='task/service' and t.args[1] is name for t in state[6].args[0].args)
    resumed=run('resumed','--resume')
    for k in ('status','paid','counts','search','verified','reason','identity'):assert full[k]==resumed[k],k
    f,r=checkpoint('full'),checkpoint('resumed')
    for k in ('state','log_hash','log_events','paid','counts','terminal'):assert f[k]==r[k],k
    assert (root/'full/events.jsonl').read_bytes()==(root/'resumed/events.jsonl').read_bytes()
    def arm(r):return dict(status=r['status'],verified=r['verified'],identity=r['identity'],paid=r['paid'],expansions=r['search']['expansions'])
    print(json.dumps(dict(fixture='exposed closed failed-return wiring, not a discovery problem',
        primary_discovery=False,CP25=arm(base),CP26=arm(full),declared_structural_operations=len(A.SPECS),
        checked_core_name_calls=len(calls),initial_library=0,initial_grammar=0,initial_services=0,
        pause_expansions=n,exact_state=True,exact_paid_counts=True,exact_event_bytes=True),indent=2))
