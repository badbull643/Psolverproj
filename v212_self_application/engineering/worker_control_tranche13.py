"""Independent worker structural control, including exact suspended build replay."""
import json,os,pathlib,subprocess,sys,tempfile
p=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p/'strict_source'))
from psolve import mission,base_objects as O
config=dict(paid_cap=3_000_000,wall_seconds=20,syntax_cost=1,syntax_terms=200,
            proof_steps=16,frontier_states=200,checkpoint_every=10,
            memory_bytes=256*1024*1024,library_cap=16)
with tempfile.TemporaryDirectory(prefix='v212-dependent-wiring-') as td:
    root=pathlib.Path(td)
    (root/'input.json').write_text(json.dumps(dict(schema=mission.SCHEMA,kind='evaluate',
                                    parameters={},term='True and False')))
    (root/'config.json').write_text(json.dumps(config))
    env=dict(os.environ,PYTHONPATH=str(p/'strict_source'),PYTHONDONTWRITEBYTECODE='1')
    args=[sys.executable,'-B','-m','psolve.worker','--input',str(root/'input.json'),
          '--config',str(root/'config.json')]
    def run(d,*extra):
        subprocess.run(args+['--directory',str(root/d),*extra],env=env,check=True)
        return json.loads((root/d/'result.json').read_text())
    full=run('full')
    ev=[json.loads(r)['event'] for r in (root/'full/events.jsonl').read_text().splitlines()]
    starts=[r for r in ev if r['status']=='dependent_return_generated']
    checked=[r for r in ev if r['status']=='dependent_construction_checked']
    assert starts and checked
    # Pause immediately after the live nested result has been checked.
    n=sum(r['status']=='worklet_slice' for r in ev[:ev.index(checked[0])+1])+1
    pause=run('resumed','--slice-expansions',str(n))
    assert pause['status']=='paused'
    a=O.Arena();ck=json.loads((root/'resumed/checkpoint.json').read_text())
    graph=O.need(a.unpack(ck['state']),'search/v212-fusion-snapshot',18)[6]
    active,memo,*_=O.need(graph,'runtime/task-graph',6)
    assert any(t.op=='task/build' for t in active.args)
    assert any(r.args[0].op=='task/build' for r in memo.args)
    resumed=run('resumed','--resume')
    assert full['status']==resumed['status']=='unresolved' and not full['verified'] and not resumed['verified']
    assert full['reason']==resumed['reason']=='bounded structural agenda exhausted'
    assert full['paid']==resumed['paid'] and full['counts']==resumed['counts']
    f,r=(json.loads((root/d/'checkpoint.json').read_text()) for d in ('full','resumed'))
    assert f['state']==r['state'] and f['log_hash']==r['log_hash'] and f['log_events']==r['log_events']
    assert (root/'full/events.jsonl').read_bytes()==(root/'resumed/events.jsonl').read_bytes()
    startup=next(e for e in ev if e['status']=='startup')
    assert startup['derived_library_size']==startup['initial_grammar_definitions']==0
    print(json.dumps(dict(fixture='exposed closed failed-return structural control',status=full['status'],verified=False,
         initial_library=0,initial_grammar_definitions=0,pause_after_expansions=n,
         construction_checked=len(checked),checked_registers=sum(x['status']=='construction_register_checked' for x in ev),
         generated_return_requests=len(starts),fallbacks=sum(x['status']=='dependent_construction_fallback' for x in ev),
         paid=full['paid'],events=f['log_events'],same_state=True,same_paid_ledger=True,
         same_append_only_event_hash=True,same_append_only_event_bytes=True,primary_discovery=False),indent=2))
