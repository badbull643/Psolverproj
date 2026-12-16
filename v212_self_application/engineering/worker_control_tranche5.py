"""Standalone exposed grammar/alias wiring and exact mid-search resume."""
import json,os,pathlib,subprocess,sys,tempfile
p=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p/'strict_source'))
from psolve import mission
from tranche5_controls import CONFIG5

# Same explicit wiring fixture as tranche5_controls; no sealed problem.
config=dict(CONFIG5,checkpoint_every=100)
with tempfile.TemporaryDirectory(prefix='v212-grammar-wiring-') as td:
    root=pathlib.Path(td)
    (root/'input.json').write_text(json.dumps(dict(schema=mission.SCHEMA,kind='evaluate',parameters={},
        term='(0+0+0 == 0) and (1+1+1 == 3) and exists(x, integers(0,1), False)')))
    (root/'config.json').write_text(json.dumps(config))
    env=dict(os.environ,PYTHONPATH=str(p/'strict_source'),PYTHONDONTWRITEBYTECODE='1')
    args=[sys.executable,'-B','-m','psolve.worker','--input',str(root/'input.json'),'--config',str(root/'config.json')]
    def run(d,n,*extra):
        subprocess.run(args+['--directory',str(root/d),'--slice-expansions',str(n),*extra],env=env,check=True)
        return json.loads((root/d/'result.json').read_text())
    full=run('full',700);first=run('resumed',400);last=run('resumed',300,'--resume')
    assert full['status']==first['status']==last['status']=='paused'
    assert not full['verified'] and not last['verified']
    f,r=(json.loads((root/d/'checkpoint.json').read_text()) for d in ('full','resumed'))
    assert f['state']==r['state'] and f['paid']==r['paid'] and f['counts']==r['counts']
    assert f['log_hash']==r['log_hash'] and f['log_events']==r['log_events']
    assert (root/'full/events.jsonl').read_bytes()==(root/'resumed/events.jsonl').read_bytes()
    events=[json.loads(row)['event'] for row in (root/'full/events.jsonl').read_text().splitlines()]
    startup=next(e for e in events if e['status']=='startup')
    assert startup['derived_library_size']==startup['initial_grammar_definitions']==0
    required=('acquired_grammar_definition','grammar_route_deferred','grammar_route_reopened',
              'grammar_definition_invoked','grammar_named_witness_observed','equivalent_witness_deferred')
    for status in required:assert any(e['status']==status for e in events),status
    print(json.dumps(dict(fixture='exposed grammar and equivalence structural wiring only',status=full['status'],
        expansions=full['search']['expansions'],initial_library=startup['derived_library_size'],
        initial_grammar_definitions=startup['initial_grammar_definitions'],
        observed={s:sum(e['status']==s for e in events) for s in required},
        paid=f['paid'],events=f['log_events'],same_state=True,same_paid_ledger=True,
        same_append_only_event_hash=True,same_append_only_event_bytes=True,primary_discovery=False),indent=2))
