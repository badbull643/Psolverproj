"""Matched standalone live failure-driven structural reasoning; not discovery."""
import json,os,pathlib,subprocess,sys,tempfile
P=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'strict_source'))
from psolve import mission,base_objects as O
from tranche23_controls import TRANSFER
CONFIG=dict(paid_cap=4_000_000,wall_seconds=20,syntax_cost=1,syntax_terms=200,
            proof_steps=32,frontier_states=400,checkpoint_every=10,
            memory_bytes=256*1024*1024,library_cap=32)
assert len(sys.argv)==2,'pass exact CP26 strict_source directory'
with tempfile.TemporaryDirectory(prefix='v212-reasoning-') as td:
    root=pathlib.Path(td)
    (root/'input.json').write_text(json.dumps(dict(schema=mission.SCHEMA,kind='evaluate',parameters={},term=TRANSFER)))
    (root/'config.json').write_text(json.dumps(CONFIG))
    (root/'direct.json').write_text(json.dumps(dict(CONFIG,structural_reasoning=False)))
    common=[sys.executable,'-B','-m','psolve.worker','--input',str(root/'input.json')]
    def run(d,*extra,source=P/'strict_source',config='config.json'):
        env=dict(os.environ,PYTHONPATH=str(source),PYTHONDONTWRITEBYTECODE='1')
        subprocess.run(common+['--config',str(root/config),'--directory',str(root/d),*extra],env=env,check=True)
        return json.loads((root/d/'result.json').read_text())
    def events(d):return [json.loads(r)['event'] for r in (root/d/'events.jsonl').read_text().splitlines()]
    def checkpoint(d):return json.loads((root/d/'checkpoint.json').read_text())
    base=run('baseline',source=pathlib.Path(sys.argv[1]).resolve())
    full=run('full');direct=run('direct',config='direct.json');ev=events('full')
    a=O.Arena()
    for r in (base,full,direct):assert r['status']=='unresolved' and not r['verified'] and 'certificate' not in r
    assert base['identity']['source']!=full['identity']['source']
    for k in ('input','config'):assert base['identity'][k]==full['identity'][k]
    assert direct['identity']['source']==full['identity']['source'] and direct['identity']['input']==full['identity']['input']
    for d in ('baseline','direct'):assert not any(z['status']=='structural_reasoning_demand' for z in events(d))
    ds=[z for z in ev if z['status']=='structural_reasoning_demand']
    ss=[z for z in ev if z['status']=='structural_reasoning_selected']
    assert len(ds)==len(ss)==4
    selected=[a.unpack(z['synthesis']) for z in ss]
    assert len({r.args[0] for r in selected})==4
    assert any(r.args[2].args[1].args[1].args for r in selected[2:])
    for row in ss:
        assert any(z['status']=='information_debt_request' and z['request']==row['request'] and z['dependency_status']=='open' for z in ev)
    startup=next(z for z in ev if z['status']=='startup')
    assert startup['derived_library_size']==startup['initial_grammar_definitions']==startup['initial_recursive_programs']==startup['initial_task_fragments']==startup['initial_service_contracts']==0
    assert not startup['initial_prior_knowledge'] and startup['host_registry']==['proof-local-prepare']
    for status,field in (('information_profile_checked','profile'),('representation_profile_checked','profile'),('information_plans_generated','plans')):
        assert [z[field] for z in events('baseline') if z['status']==status]==[z[field] for z in ev if z['status']==status],status
    start=next(z for z in ev if z['status']=='task_opened' and a.unpack(z['task']).op=='task/synthesize')
    end=next(z for z in ev if z['status']=='information_debt_request' and z['dependency_status']=='open')
    n0=sum(z['status']=='worklet_slice' for z in ev[:ev.index(start)+1])+1
    n1=sum(z['status']=='worklet_slice' for z in ev[:ev.index(end)+1])+1
    assert n1>n0
    paused=run('resumed','--slice-expansions',str(n0));assert paused['status']=='paused'
    assert any(row.args[2].op=='task/synthesize' for row in a.unpack(checkpoint('resumed')['state']).args[6].args[4].args)
    paused=run('resumed','--slice-expansions',str(n1-n0),'--resume');assert paused['status']=='paused'
    assert any(row.args[2].op=='task/return' for row in a.unpack(checkpoint('resumed')['state']).args[6].args[4].args)
    resumed=run('resumed','--resume')
    for key in ('status','paid','counts','search','verified','reason','identity'):assert full[key]==resumed[key],key
    f,r=(checkpoint('full'),checkpoint('resumed'))
    for key in ('state','log_hash','log_events','paid','counts','terminal'):assert f[key]==r[key],key
    assert (root/'full/events.jsonl').read_bytes()==(root/'resumed/events.jsonl').read_bytes()
    def arm(r):return dict(identity=r['identity'],paid=r['paid'],expansions=r['search']['expansions'],status=r['status'])
    print(json.dumps(dict(fixture='exposed literal nested blocked tasks; no primary discovery',
        CP26=arm(base),CP27=arm(full),CP27_direct=arm(direct),initial_mathematical_libraries_empty=True,
        endogenous_demands=len(ds),checked_definitions=len(ss),consumed_returns=len(ss),
        paid_delta=full['paid']-base['paid'],pause_pending_synthesis=n0,pause_pending_return=n1,
        exact_state=True,exact_paid_counts=True,exact_event_bytes=True,events=f['log_events'],primary_discovery=False),indent=2))
