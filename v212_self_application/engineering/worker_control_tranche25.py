"""Opt-in live structural synthesis on the existing exposed failed-return control."""
import json,os,pathlib,subprocess,sys,tempfile
P=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'strict_source'))
from psolve import base_objects as O,mission
CONFIG=dict(paid_cap=3_000_000,wall_seconds=20,syntax_cost=1,syntax_terms=200,
            proof_steps=16,frontier_states=200,checkpoint_every=10,
            memory_bytes=256*1024*1024,library_cap=16)
with tempfile.TemporaryDirectory(prefix='v212-construction-') as td:
    root=pathlib.Path(td)
    (root/'input.json').write_text(json.dumps(dict(schema=mission.SCHEMA,kind='evaluate',parameters={},term='True and False')))
    args=[sys.executable,'-B','-m','psolve.worker','--input',str(root/'input.json')]
    def run(d,*extra,enabled=True):
        conf=root/('construction.json' if enabled else 'incumbent.json')
        conf.write_text(json.dumps(dict(CONFIG,construction_search=enabled)))
        env=dict(os.environ,PYTHONPATH=str(P/'strict_source'),PYTHONDONTWRITEBYTECODE='1')
        subprocess.run(args+['--config',str(conf),'--directory',str(root/d),*extra],env=env,check=True)
        return json.loads((root/d/'result.json').read_text())
    def events(d):return [json.loads(r)['event'] for r in (root/d/'events.jsonl').read_text().splitlines()]
    incumbent=run('incumbent',enabled=False);full=run('full');ev=events('full')
    for r in (full,incumbent):assert r['status']=='unresolved' and not r['verified'] and 'certificate' not in r
    assert incumbent['identity']['input']==full['identity']['input']
    startup=next(z for z in ev if z['status']=='startup')
    assert startup['derived_library_size']==startup['initial_grammar_definitions']==startup['initial_recursive_programs']==startup['initial_task_fragments']==startup['initial_service_contracts']==0
    assert not startup['initial_prior_knowledge'] and startup['host_registry']==['proof-local-prepare']
    checked=[z for z in ev if z['status']=='synthesis_definition_checked']
    returns=[z for z in ev if z['status']=='synthesized_return_generated']
    assert checked and returns
    a=O.Arena()
    for row in checked:
        t,v,p=O.need(a.unpack(row['result']),'task/result',3)
        assert t.op=='task/synthesize' and v.op=='result/synthesis' and p.op=='evidence/synthesis'
        assert v.args[0] is a.unpack(row['definition'])
    wait=next(z for z in ev if z['status']=='worklet_suspended' and a.unpack(z['dependency']).op=='task/synthesize')
    n=sum(z['status']=='worklet_slice' for z in ev[:ev.index(wait)+1])+1
    paused=run('sliced','--slice-expansions',str(n));assert paused['status']=='paused'
    def checkpoint(d):return json.loads((root/d/'checkpoint.json').read_text())
    state=O.need(a.unpack(checkpoint('sliced')['state']),'search/v212-fusion-snapshot',18)
    assert any(t.op=='task/synthesize' for t in state[6].args[0].args)
    assert any(row.args[2].op=='task/synthesize' for row in state[6].args[4].args)
    resumed=run('sliced','--resume')
    for key in ('status','paid','counts','search','verified','reason','identity'):assert full[key]==resumed[key],key
    f,r=checkpoint('full'),checkpoint('sliced')
    for key in ('state','log_hash','log_events','paid','counts','terminal'):assert f[key]==r[key],key
    assert (root/'full/events.jsonl').read_bytes()==(root/'sliced/events.jsonl').read_bytes()
    def arm(r):return dict(status=r['status'],verified=r['verified'],paid=r['paid'],expansions=r['search']['expansions'],identity=r['identity'])
    print(json.dumps(dict(fixture='exposed failed-return wiring, not mathematical discovery',primary_discovery=False,
        incumbent=arm(incumbent),construction=arm(full),checked_definitions=len(checked),generated_returns=len(returns),
        bounded_candidates=sum(z['status']=='synthesis_candidate_bounded' for z in ev),
        fallback=sum(z['status']=='return_synthesis_fallback' for z in ev),
        initial_library=0,initial_grammar=0,initial_services=0,pause_expansions=n,
        exact_state=True,exact_paid_counts=True,exact_event_bytes=True),indent=2))
