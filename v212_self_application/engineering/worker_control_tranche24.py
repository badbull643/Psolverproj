"""CP24 standalone regression of the CP23 exposed interface workload.

No reference answer, mathematical method or supplied source profile.
Run with exact CP23 strict_source directory as matched baseline.
"""
import json,os,pathlib,subprocess,sys,tempfile
P=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'strict_source'))
from psolve import mission,base_objects as O
from tranche23_controls import TRANSFER
CONFIG=dict(paid_cap=4_000_000,wall_seconds=20,syntax_cost=1,syntax_terms=200,
            proof_steps=32,frontier_states=400,checkpoint_every=10,
            memory_bytes=256*1024*1024,library_cap=32)
assert len(sys.argv)==2,'pass CP23 strict_source directory'
with tempfile.TemporaryDirectory(prefix='v212-interface-reuse-') as td:
    root=pathlib.Path(td)
    (root/'input.json').write_text(json.dumps(dict(schema=mission.SCHEMA,kind='evaluate',parameters={},term=TRANSFER)))
    (root/'config.json').write_text(json.dumps(CONFIG))
    args=[sys.executable,'-B','-m','psolve.worker','--input',str(root/'input.json'),'--config',str(root/'config.json')]
    def run(d,*extra,source=P/'strict_source'):
        env=dict(os.environ,PYTHONPATH=str(source),PYTHONDONTWRITEBYTECODE='1')
        subprocess.run(args+['--directory',str(root/d),*extra],env=env,check=True)
        return json.loads((root/d/'result.json').read_text())
    def events(d):return [json.loads(r)['event'] for r in (root/d/'events.jsonl').read_text().splitlines()]
    base=run('baseline',source=pathlib.Path(sys.argv[1]).resolve())
    full=run('full');ev0,ev=events('baseline'),events('full')
    for r in (base,full):assert r['status']=='unresolved' and not r['verified'] and 'certificate' not in r
    assert base['identity']['source']!=full['identity']['source']
    for f in ('config','input'):assert base['identity'][f]==full['identity'][f]
    assert sum(z['status']=='information_interface_used' for z in ev0)==1
    assert sum(z['status']=='representation_interface_used' for z in ev0)==1
    iuse=next(z for z in ev if z['status']=='information_interface_used')
    ruse=next(z for z in ev if z['status']=='representation_interface_used')
    a=O.Arena();u0,u1=(a.unpack(z['evidence']) for z in (iuse,ruse))
    for u,kind in ((u0,'observed-incidence'),(u1,'full-route-profile')):
        key,src,dst,work=O.need(u,'evidence/interface-use',4)
        assert key.args[0].atom==kind and src.args[0] is not dst.args[0] and work.atom>0
    target=u0.args[2].args[0]
    # Identical actual information/representation reports and actual plan
    # and debt descriptors, not merely an identical terminal status.
    for status,field in (('information_profile_checked','profile'),('representation_profile_checked','profile'),('information_plans_generated','plans')):
        assert [z[field] for z in ev0 if z['status']==status]==[z[field] for z in ev if z['status']==status],status
    # CP27 adds independently resumable structural construction between
    # the two observed tasks. Compare the exact debt sequence per task,
    # not incidental interleaving between independent worklets.
    def debts(es):
        out={}
        for z in es:
            if z['status']=='information_debt_request':
                out.setdefault(json.dumps(z['task'],sort_keys=True),[]).append((z['request'],z['dependency_status']))
        return out
    assert debts(ev0)==debts(ev)
    startup=next(z for z in ev if z['status']=='startup')
    assert startup['derived_library_size']==startup['initial_grammar_definitions']==startup['initial_recursive_programs']==startup['initial_task_fragments']==startup['initial_service_contracts']==0
    assert not startup['initial_prior_knowledge'] and startup['host_registry']==['proof-local-prepare']
    opened=next(z for z in ev if z['status']=='task_opened' and a.unpack(z['task']) is target)
    debt=next(z for z in ev if z['status']=='information_debt_request' and z['dependency_status']=='open' and a.unpack(z['task']) is target)
    n0=sum(z['status']=='worklet_slice' for z in ev[:ev.index(opened)+1])+1
    n1=sum(z['status']=='worklet_slice' for z in ev[:ev.index(debt)+1])+1
    assert n1>n0
    def checkpoint(d):return json.loads((root/d/'checkpoint.json').read_text())
    paused=run('resumed','--slice-expansions',str(n0));assert paused['status']=='paused'
    state=a.unpack(checkpoint('resumed')['state'])
    assert any(row.args[2] is target for row in state.args[6].args[4].args)
    assert len(O.need(state.args[14],'information/runtime')[2].args[0].args)==2
    assert not state.args[14].args[2].args[1].args
    paused=run('resumed','--slice-expansions',str(n1-n0),'--resume');assert paused['status']=='paused'
    state=a.unpack(checkpoint('resumed')['state'])
    assert len(state.args[14].args[2].args[1].args)==2
    assert any(row.args[2].op=='task/return' for row in state.args[6].args[4].args)
    resumed=run('resumed','--resume')
    for key in ('status','paid','counts','search','verified','reason','identity'):assert full[key]==resumed[key],key
    f,r=(checkpoint('full'),checkpoint('resumed'))
    for key in ('state','log_hash','log_events','paid','counts','terminal'):assert f[key]==r[key],key
    assert (root/'full/events.jsonl').read_bytes()==(root/'resumed/events.jsonl').read_bytes()
    names=('information_scenario_edge','information_family_test','representation_profile_test','representation_coordinate_contrast','representation_interaction_test')
    def arm(r):return dict(identity=r['identity'],paid=r['paid'],expansions=r['search']['expansions'],status=r['status'],
                          counters={k:r['counts'].get(k,0) for k in names})
    new_demands=sum(z['status']=='structural_reasoning_demand' for z in ev)
    # Before CP27 this was a whole-runtime zero-delta regression. CP27
    # intentionally pays for new structural demands. Keep the profile
    # counters exact, expose the full delta, and retain original strict
    # full-runtime assertion when the new work is not present.
    assert all(full['counts'].get(k,0)==base['counts'].get(k,0) for k in names)
    if not new_demands:
        assert full['counts']==base['counts']
        assert full['paid']==base['paid'] and full['search']==base['search']
    result=dict(fixture='exposed two different nested proof-route pairs; not primary discovery',CP23=arm(base),CP24=arm(full),
      initial_mathematical_libraries_empty=True,information_interface_uses=1,representation_interface_uses=1,
      exact_report_and_return_request_identity=True,structural_reasoning_demands=new_demands,legacy_full_cost_equality=not new_demands,actual_fresh_return_requests=sum(z['status']=='information_debt_request' and z['dependency_status']=='open' for z in ev),
      information_use_paid=u0.args[3].atom,representation_use_paid=u1.args[3].atom,paid_delta=full['paid']-base['paid'],
      pause_before_target_information=n0,pause_after_transfer_pending_return=n1,exact_state=True,exact_paid_counts=True,exact_event_bytes=True,events=f['log_events'],primary_discovery=False)
    print(json.dumps(result,indent=2))
