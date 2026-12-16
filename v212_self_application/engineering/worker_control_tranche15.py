"""Standalone cold, actual recursive demand and checkpoint replay. Not discovery."""
import json,os,pathlib,subprocess,sys,tempfile
p=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p/'strict_source'))
from psolve import mission,base_objects as O
from tranche15_controls import TERM
config=dict(paid_cap=4_000_000,wall_seconds=20,syntax_cost=1,syntax_terms=200,
            proof_steps=32,frontier_states=400,checkpoint_every=10,
            memory_bytes=256*1024*1024,library_cap=32)
with tempfile.TemporaryDirectory(prefix='v212-recursive-wiring-') as td:
    root=pathlib.Path(td)
    (root/'input.json').write_text(json.dumps(dict(schema=mission.SCHEMA,kind='evaluate',parameters={},term=TERM)))
    (root/'config.json').write_text(json.dumps(config))
    env=dict(os.environ,PYTHONPATH=str(p/'strict_source'),PYTHONDONTWRITEBYTECODE='1')
    args=[sys.executable,'-B','-m','psolve.worker','--input',str(root/'input.json'),'--config',str(root/'config.json')]
    def run(d,*extra):
        subprocess.run(args+['--directory',str(root/d),*extra],env=env,check=True)
        return json.loads((root/d/'result.json').read_text())
    full=run('full');assert full['status']=='certified_claim' and full['verified'],full
    ev=[json.loads(r)['event'] for r in (root/'full/events.jsonl').read_text().splitlines()]
    defined=[r for r in ev if r['status']=='acquired_recursive_definition']
    requested=[r for r in ev if r['status']=='recursive_self_request' and r['dependency_status']=='open']
    checked=[r for r in ev if r['status']=='recursive_invocation_checked']
    reused=[r for r in ev if r['status']=='acquired_recursive_reused']
    assert len(defined)==1 and len(requested)>=2 and len(reused)>=1 and any(r['self_dependencies'] for r in checked)
    n0=sum(r['status']=='worklet_slice' for r in ev[:ev.index(requested[0])+1])+1
    n1=sum(r['status']=='worklet_slice' for r in ev[:ev.index(checked[0])+1])+1
    assert n1>n0
    r0=run('resumed','--slice-expansions',str(n0));assert r0['status']=='paused'
    a=O.Arena();s=a.unpack(json.loads((root/'resumed/checkpoint.json').read_text())['state'])
    active,memo,unresolved,waiting,links,completed=O.need(s.args[6],'runtime/task-graph',6)
    assert any(row.args[1].op=='task/recursive-call' and row.args[2].op=='task/recursive-call' and row.args[1].args[1] is row.args[2].args[1] for row in links.args)
    r1=run('resumed','--slice-expansions',str(n1-n0),'--resume');assert r1['status']=='paused'
    a=O.Arena();s=a.unpack(json.loads((root/'resumed/checkpoint.json').read_text())['state'])
    assert any(r.args[0].op=='task/recursive-call' for r in s.args[6].args[1].args)
    final=run('resumed','--resume');assert final['status']=='certified_claim' and final['verified']
    assert full['certificate']==final['certificate'] and full['paid']==final['paid'] and full['counts']==final['counts']
    f,r=(json.loads((root/d/'checkpoint.json').read_text()) for d in ('full','resumed'))
    assert f['state']==r['state'] and f['log_hash']==r['log_hash'] and f['log_events']==r['log_events']
    assert (root/'full/events.jsonl').read_bytes()==(root/'resumed/events.jsonl').read_bytes()
    startup=next(e for e in ev if e['status']=='startup')
    assert startup['derived_library_size']==startup['initial_grammar_definitions']==startup['initial_recursive_programs']==0
    a=O.Arena();origin=a.unpack(defined[0]['entry'])
    print(json.dumps(dict(fixture='exposed nested logical proof wiring',status=full['status'],verified=True,
        initial_ordinary_library=0,initial_grammar=0,initial_recursive_names=0,recursive_name=origin.args[0].atom,
        source_records=2,induction_episodes=4,opened_same_name_dependencies=len(requested),
        checked_invocations=len(checked),checked_self_dependencies=sum(z['self_dependencies'] for z in checked),
        consuming_reuses=len(reused),recursive_wait_pause=n0,checked_child_pause=n1,paid=full['paid'],events=f['log_events'],
        same_certificate=True,same_state=True,same_paid_ledger=True,same_append_only_event_hash=True,
        same_append_only_event_bytes=True,primary_discovery=False),indent=2))
