"""Repeatable standalone-worker wiring control, no discovery benchmark."""
import json,os,pathlib,subprocess,sys,tempfile
p=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p/'strict_source'))
from psolve import mission
config=dict(paid_cap=3_000_000,wall_seconds=20,syntax_cost=1,syntax_terms=200,
            proof_steps=16,frontier_states=200,checkpoint_every=10,
            memory_bytes=256*1024*1024,library_cap=16)
with tempfile.TemporaryDirectory(prefix='v212-wiring-') as td:
    root=pathlib.Path(td)
    (root/'input.json').write_text(json.dumps(dict(schema=mission.SCHEMA,kind='evaluate',
                                    parameters={},term='True and (False or True)')))
    (root/'config.json').write_text(json.dumps(config))
    en=dict(os.environ,PYTHONPATH=str(p/'strict_source'),PYTHONDONTWRITEBYTECODE='1')
    args=[sys.executable,'-B','-m','psolve.worker','--input',str(root/'input.json'),
          '--config',str(root/'config.json')]
    def run(d,*extra):
        subprocess.run(args+['--directory',str(root/d),*extra],env=en,check=True)
        return json.loads((root/d/'result.json').read_text())
    full=run('full');pause=run('resumed','--slice-expansions','5');resume=run('resumed','--resume')
    assert pause['status']=='paused' and full['status']==resume['status']=='certified_claim'
    assert full['certificate']==resume['certificate']
    assert full['paid']==resume['paid'] and full['counts']==resume['counts']
    x,y=(json.loads((root/q/'checkpoint.json').read_text()) for q in ('full','resumed'))
    assert x['log_hash']==y['log_hash'] and x['log_events']==y['log_events']
    assert (root/'full/events.jsonl').read_bytes()==(root/'resumed/events.jsonl').read_bytes()
    events=[json.loads(row)['event'] for row in (root/'full/events.jsonl').read_text().splitlines()]
    startup=next(e for e in events if e['status']=='startup')
    assert startup['derived_library_size']==startup['initial_grammar_definitions']==0
    print(json.dumps(dict(fixture='exposed closed propositional wiring only',
        uninterrupted=full['status'],interruption=pause['status'],resumed=resume['status'],
        same_certificate=True,same_paid_ledger=True,same_append_only_event_hash=True,
        same_append_only_event_bytes=True,paid=full['paid'],events=x['log_events'],
        initial_library=startup['derived_library_size'],
        initial_grammar_definitions=startup['initial_grammar_definitions'],
        primary_discovery=False),indent=2))
