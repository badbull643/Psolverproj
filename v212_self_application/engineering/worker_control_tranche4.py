"""Closed worker control: a failed return is not a certified mathematical claim."""
import json,os,pathlib,subprocess,sys,tempfile
p=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p/'strict_source'))
from psolve import mission
config=dict(paid_cap=3_000_000,wall_seconds=20,syntax_cost=1,syntax_terms=200,
            proof_steps=16,frontier_states=200,checkpoint_every=10,
            memory_bytes=256*1024*1024,library_cap=16)
with tempfile.TemporaryDirectory(prefix='v212-cut-wiring-') as td:
    root=pathlib.Path(td)
    (root/'input.json').write_text(json.dumps(dict(schema=mission.SCHEMA,kind='evaluate',
                                    parameters={},term='True and False')))
    (root/'config.json').write_text(json.dumps(config))
    env=dict(os.environ,PYTHONPATH=str(p/'strict_source'),PYTHONDONTWRITEBYTECODE='1')
    args=[sys.executable,'-B','-m','psolve.worker','--input',str(root/'input.json'),
          '--config',str(root/'config.json'),'--directory',str(root/'worker')]
    subprocess.run(args,env=env,check=True)
    result=json.loads((root/'worker/result.json').read_text())
    events=[json.loads(row)['event'] for row in (root/'worker/events.jsonl').read_text().splitlines()]
    startup=next(e for e in events if e['status']=='startup')
    assert startup['derived_library_size']==startup['initial_grammar_definitions']==0
    assert result['status']=='unresolved' and not result['verified']
    assert sum(e['status']=='cut_proposed_from_blocked_edge' for e in events)==1
    assert any(e['status']=='support_profile_checked' for e in events)
    assert any(e['status']=='cut_trial_after_observed_gap' for e in events)
    assert any(e['status']=='dependent_return_generated' for e in events)
    print(json.dumps(dict(fixture='exposed closed failed-return structural control',status=result['status'],
        initial_library=startup['derived_library_size'],initial_grammar_definitions=startup['initial_grammar_definitions'],
        generated_cut=True,generated_support_task=True,generated_dependent_return=True,
        did_not_certify=True,paid=result['paid'],events=len(events),primary_discovery=False),indent=2))
