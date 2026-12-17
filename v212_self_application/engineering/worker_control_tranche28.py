"""CP28 eager structural self-application compatibility control on current source."""
import json,os,pathlib,subprocess,sys,tempfile
P=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'strict_source'))
from psolve import mission,base_objects as O
from tranche23_controls import TRANSFER
CONFIG=dict(paid_cap=4_000_000,wall_seconds=20,syntax_cost=1,syntax_terms=200,
            proof_steps=32,frontier_states=400,checkpoint_every=10,
            memory_bytes=256*1024*1024,library_cap=32)
assert len(sys.argv)==2,'pass exact CP27 strict_source directory'
with tempfile.TemporaryDirectory(prefix='v212-selfopt-') as td:
    root=pathlib.Path(td)
    (root/'input.json').write_text(json.dumps(dict(schema=mission.SCHEMA,kind='evaluate',parameters={},term=TRANSFER)))
    (root/'config.json').write_text(json.dumps(CONFIG))
    (root/'eager.json').write_text(json.dumps(dict(CONFIG,construction_policy_economics=False)))
    (root/'direct.json').write_text(json.dumps(dict(CONFIG,construction_policy_economics=False,structural_self_optimization=False)))
    common=[sys.executable,'-B','-m','psolve.worker','--input',str(root/'input.json')]
    def run(d,*extra,source=P/'strict_source',config='eager.json'):
        env=dict(os.environ,PYTHONPATH=str(source),PYTHONDONTWRITEBYTECODE='1')
        subprocess.run(common+['--config',str(root/config),'--directory',str(root/d),*extra],env=env,check=True)
        return json.loads((root/d/'result.json').read_text())
    def events(d):return [json.loads(r)['event'] for r in (root/d/'events.jsonl').read_text().splitlines()]
    def checkpoint(d):return json.loads((root/d/'checkpoint.json').read_text())
    base=run('baseline',source=pathlib.Path(sys.argv[1]).resolve(),config='config.json')
    full=run('full');direct=run('direct',config='direct.json');ev=events('full')
    a=O.Arena()
    for r in (base,full,direct):assert r['status']=='unresolved' and not r['verified'] and 'certificate' not in r
    assert base['identity']['source']!=full['identity']['source']
    assert base['identity']['input']==full['identity']['input']
    assert base['identity']['config']!=full['identity']['config'] # explicit CP29 eager ablation
    assert direct['identity']['source']==full['identity']['source'] and direct['identity']['input']==full['identity']['input']
    for d in ('baseline','direct'):assert not any(z['status']=='construction_policy_demand' for z in events(d))
    ds=[z for z in ev if z['status']=='construction_policy_demand']
    trials=[z for z in ev if z['status']=='construction_policy_trial']
    checked=[z for z in ev if z['status']=='construction_policy_checked']
    used=[z for z in ev if z['status']=='construction_policy_consumed']
    assert len(ds)==len(trials)==len(used)==2 and len(checked)==1 and all(z['selected'] for z in used)
    r=a.unpack(checked[0]['result']);report=r.args[2]
    assert report.args[3].atom=='checked-prefix-improvement'
    old,new=(a.unpack(z['report']) for z in trials)
    assert old.args[0] is new.args[0] is r.args[0]
    assert old.args[1].args[0].atom==4 and new.args[1].args[0].atom==1
    assert new.args[-1].args[1].args==old.args[-1].args[1].args[:1] and new.args[-1].args[0] is old.args[-1].args[0]
    assert new.args[4].atom<old.args[4].atom and new.args[5].atom<old.args[5].atom
    assert any(a.unpack(z['task']) is not r.args[0].args[1] for z in used)
    startup=next(z for z in ev if z['status']=='startup')
    assert startup['derived_library_size']==startup['initial_grammar_definitions']==startup['initial_recursive_programs']==startup['initial_task_fragments']==startup['initial_service_contracts']==0
    assert not startup['initial_prior_knowledge'] and startup['host_registry']==['proof-local-prepare']
    for status,field in (('information_profile_checked','profile'),('representation_profile_checked','profile'),('information_plans_generated','plans')):
        assert [z[field] for z in events('baseline') if z['status']==status]==[z[field] for z in ev if z['status']==status],status
    def debts(es):
        return sorted(json.dumps(z['request'],sort_keys=True) for z in es if z['status']=='information_debt_request' and z['dependency_status']=='open')
    assert debts(events('baseline'))==debts(ev)==debts(events('direct'))
    def step(row):return sum(z['status']=='worklet_slice' for z in ev[:ev.index(row)+1])+1
    n0=step(trials[0]);n1=step(used[-1]);assert n1>n0
    paused=run('resumed','--slice-expansions',str(n0));assert paused['status']=='paused'
    s=a.unpack(checkpoint('resumed')['state'])
    assert any(j.args[3].atom=='construction-policy' and len(j.args[4].args[0].args)==1 for j in s.args[5].args[1].args)
    paused=run('resumed','--slice-expansions',str(n1-n0),'--resume');assert paused['status']=='paused'
    resumed=run('resumed','--resume')
    for key in ('status','paid','counts','search','verified','reason','identity'):assert full[key]==resumed[key],key
    f,rr=(checkpoint('full'),checkpoint('resumed'))
    for key in ('state','log_hash','log_events','paid','counts','terminal'):assert f[key]==rr[key],key
    assert (root/'full/events.jsonl').read_bytes()==(root/'resumed/events.jsonl').read_bytes()
    def arm(r):return dict(identity=r['identity'],paid=r['paid'],expansions=r['search']['expansions'],status=r['status'])
    cost=a.unpack(checked[0]['economics'])
    print(json.dumps(dict(fixture='exposed literal nested proof debts; no mathematical discovery',
        CP27=arm(base),current_CP28_eager_compatibility=arm(full),current_policy_disabled=arm(direct),initial_mathematical_libraries_empty=True,
        actual_policy_tasks=len(checked),actual_policy_consumers=len(used),paid_delta=full['paid']-base['paid'],
        incumbent_planner_paid=old.args[4].atom,candidate_planner_paid=new.args[4].atom,
        trial_arm_total_paid=cost.args[1].atom,local_planner_saving=cost.args[2].atom,
        conditional_minimum_uses=cost.args[3].atom,
        pause_between_trials=n0,pause_after_consumed_policy=n1,
        exact_state=True,exact_paid_counts=True,exact_event_bytes=True,events=f['log_events'],primary_discovery=False),indent=2))
