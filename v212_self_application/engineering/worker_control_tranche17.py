"""Independent process wiring and exact resume of representation B requests."""
import json,os,pathlib,subprocess,sys,tempfile
p=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p/'strict_source'))
from psolve import mission,base_objects as O
from tranche16_controls import TERM

config=dict(paid_cap=4_000_000,wall_seconds=20,syntax_cost=1,syntax_terms=200,
            proof_steps=32,frontier_states=400,checkpoint_every=10,
            memory_bytes=256*1024*1024,library_cap=32)
with tempfile.TemporaryDirectory(prefix='v212-representation-wiring-') as td:
    root=pathlib.Path(td)
    (root/'input.json').write_text(json.dumps(dict(schema=mission.SCHEMA,kind='evaluate',parameters={},term=TERM)))
    (root/'config.json').write_text(json.dumps(config))
    env=dict(os.environ,PYTHONPATH=str(p/'strict_source'),PYTHONDONTWRITEBYTECODE='1')
    args=[sys.executable,'-B','-m','psolve.worker','--input',str(root/'input.json'),'--config',str(root/'config.json')]
    def run(d,*extra):
        subprocess.run(args+['--directory',str(root/d),*extra],env=env,check=True)
        return json.loads((root/d/'result.json').read_text())
    full=run('full');assert full['status']=='unresolved' and not full['verified'] and 'certificate' not in full,full
    ev=[json.loads(r)['event'] for r in (root/'full/events.jsonl').read_text().splitlines()]
    generated=next(r for r in ev if r['status']=='representation_task_generated')
    opened=next(r for r in ev if r['status']=='task_opened' and r['task']==generated['task'])
    report=next(r for r in ev if r['status']=='representation_profile_checked')
    asked=[r for r in ev if r['status']=='representation_question_consumed' and r['dependency_status']=='open']
    assert report['retained']==2 and report['forgotten']==0 and report['classes']==4 and report['questions']==2 and len(asked)==2
    n0=sum(r['status']=='worklet_slice' for r in ev[:ev.index(opened)+1])+1
    n1=sum(r['status']=='worklet_slice' for r in ev[:ev.index(asked[0])+1])+1
    assert n1>n0
    r0=run('resumed','--slice-expansions',str(n0));assert r0['status']=='paused'
    a=O.Arena();s=a.unpack(json.loads((root/'resumed/checkpoint.json').read_text())['state'])
    assert any(row.args[2].op=='task/representation' for row in s.args[6].args[4].args)
    r1=run('resumed','--slice-expansions',str(n1-n0),'--resume');assert r1['status']=='paused'
    a=O.Arena();s=a.unpack(json.loads((root/'resumed/checkpoint.json').read_text())['state'])
    assert any(r.args[0].op=='task/representation' for r in s.args[6].args[1].args)
    assert any(row.args[2].op=='task/return' for row in s.args[6].args[4].args)
    final=run('resumed','--resume');assert final['status']=='unresolved' and not final['verified']
    assert full['paid']==final['paid'] and full['counts']==final['counts'] and full['reason']==final['reason']
    f,r=(json.loads((root/d/'checkpoint.json').read_text()) for d in ('full','resumed'))
    assert f['state']==r['state'] and f['log_hash']==r['log_hash'] and f['log_events']==r['log_events']
    assert (root/'full/events.jsonl').read_bytes()==(root/'resumed/events.jsonl').read_bytes()
    startup=next(e for e in ev if e['status']=='startup')
    assert startup['derived_library_size']==startup['initial_grammar_definitions']==startup['initial_recursive_programs']==0
    prof=a.unpack(report['profile'])
    assert prof.args[3] is not a.atom(None)
    assert any(row.args[2].atom=='substitutable' for row in prof.args[5].args)
    print(json.dumps(dict(fixture='exposed competing unsupported proof routes',status=full['status'],verified=False,
        initial_ordinary_library=0,initial_grammar=0,initial_recursive_names=0,
        retained_coordinates=report['retained'],forgotten_coordinates=report['forgotten'],
        quotient_classes=report['classes'],root_only_loss_witness=True,discriminating_questions=report['questions'],
        actual_dependent_requests=len(asked),representation_wait_pause=n0,return_wait_pause=n1,
        paid=full['paid'],events=f['log_events'],same_state=True,same_paid_ledger=True,same_append_only_event_hash=True,
        same_append_only_event_bytes=True,primary_discovery=False),indent=2))
