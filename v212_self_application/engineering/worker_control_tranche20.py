"""Exposed failed-return control for live typed service and exact suspension."""
import json,os,pathlib,subprocess,sys,tempfile
P=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'strict_source'))
from psolve import base_objects as O,mission
CONFIG=dict(paid_cap=3_000_000,wall_seconds=20,syntax_cost=1,syntax_terms=200,
            proof_steps=16,frontier_states=200,checkpoint_every=10,
            memory_bytes=256*1024*1024,library_cap=16)
with tempfile.TemporaryDirectory(prefix='v212-typed-service-') as td:
    root=pathlib.Path(td)
    (root/'input.json').write_text(json.dumps(dict(schema=mission.SCHEMA,kind='evaluate',parameters={},term='True and False')))
    (root/'config.json').write_text(json.dumps(CONFIG))
    args=[sys.executable,'-B','-m','psolve.worker','--input',str(root/'input.json'),'--config',str(root/'config.json')]
    def run(d,*extra,source=P/'strict_source'):
        env=dict(os.environ,PYTHONPATH=str(source),PYTHONDONTWRITEBYTECODE='1')
        subprocess.run(args+['--directory',str(root/d),*extra],env=env,check=True)
        return json.loads((root/d/'result.json').read_text())
    full=run('full');assert full['status']=='unresolved' and not full['verified']
    a=O.Arena()
    ev=[json.loads(row)['event'] for row in (root/'full/events.jsonl').read_text().splitlines()]
    startup=next(r for r in ev if r['status']=='startup')
    assert startup['derived_library_size']==startup['initial_grammar_definitions']==startup['initial_recursive_programs']==startup['initial_task_fragments']==0
    assert startup['host_registry']==['proof-local-prepare'] and not startup['initial_prior_knowledge']
    services=[r for r in ev if r['status']=='structural_service_checked']
    assert services
    for row in services:
        r=a.unpack(row['result'])
        t,v,p=O.need(r,'task/result',3)
        assert t.op=='task/service' and t.args[1] is a.unpack(row['definition'])
        assert v.op=='result/checked-service' and p.op=='evidence/checked-construction'
    wait=next(r for r in ev if r['status']=='worklet_suspended' and a.unpack(r['dependency']).op=='task/service')
    n=sum(r['status']=='worklet_slice' for r in ev[:ev.index(wait)+1])+1
    paused=run('sliced','--slice-expansions',str(n))
    assert paused['status']=='paused' and not paused['verified']
    ck=json.loads((root/'sliced/checkpoint.json').read_text())
    state=O.need(a.unpack(ck['state']),'search/v212-fusion-snapshot',18)
    active,memo,unresolved,waiting,links,completed=O.need(state[6],'runtime/task-graph',6)
    assert any(t.op=='task/service' for t in active.args)
    assert any(row.args[2].op=='task/service' for row in links.args)
    resumed=run('sliced','--resume')
    for key in ('status','paid','counts','search','verified','reason','identity'):
        assert full[key]==resumed[key],key
    f,r=[json.loads((root/d/'checkpoint.json').read_text()) for d in ('full','sliced')]
    for key in ('state','log_hash','log_events','paid','counts','terminal'):
        assert f[key]==r[key],key
    assert (root/'full/events.jsonl').read_bytes()==(root/'sliced/events.jsonl').read_bytes()
    result=dict(fixture='exposed historical closed failed-return control, not primary discovery',status=full['status'],
        verified=False,source_identity=full['identity']['source'],input_identity=full['identity']['input'],config_identity=full['identity']['config'],
        initial_programs=0,initial_grammar=0,initial_recursive=0,initial_fragments=0,service_checked=len(services),
        pause_service_wait=n,exact_state=True,exact_paid_counts=True,exact_event_bytes=True,events=f['log_events'],
        paid=full['paid'],expansions=full['search']['expansions'],primary_discovery=False)
    if len(sys.argv)==2:
        baseline=run('baseline',source=pathlib.Path(sys.argv[1]).resolve())
        assert baseline['status']==full['status'] and baseline['verified']==full['verified']
        assert baseline['identity']['input']==full['identity']['input'] and baseline['identity']['config']==full['identity']['config']
        result['baseline']=dict(identity=baseline['identity'],paid=baseline['paid'],expansions=baseline['search']['expansions'],status=baseline['status'])
    print(json.dumps(result,indent=2))
