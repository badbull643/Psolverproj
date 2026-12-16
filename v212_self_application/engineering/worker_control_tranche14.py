"""Standalone exposed typed-repair wiring with exact checkpoints, not discovery."""
import json,os,pathlib,subprocess,sys,tempfile
p=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p/'strict_source'))
from psolve import mission,base_objects as O
config=dict(paid_cap=4_000_000,wall_seconds=20,syntax_cost=0,syntax_terms=200,
            proof_steps=32,frontier_states=400,checkpoint_every=10,
            memory_bytes=256*1024*1024,library_cap=32)
with tempfile.TemporaryDirectory(prefix='v212-repair-wiring-') as td:
    root=pathlib.Path(td)
    (root/'input.json').write_text(json.dumps(dict(schema=mission.SCHEMA,kind='evaluate',
                                    parameters={},term='exists(x,integers(0,9),x+x==4)')))
    (root/'config.json').write_text(json.dumps(config))
    env=dict(os.environ,PYTHONPATH=str(p/'strict_source'),PYTHONDONTWRITEBYTECODE='1')
    args=[sys.executable,'-B','-m','psolve.worker','--input',str(root/'input.json'),
          '--config',str(root/'config.json')]
    def run(d,*extra):
        subprocess.run(args+['--directory',str(root/d),*extra],env=env,check=True)
        return json.loads((root/d/'result.json').read_text())
    full=run('full')
    assert full['status']=='certified_claim' and full['verified']
    ev=[json.loads(r)['event'] for r in (root/'full/events.jsonl').read_text().splitlines()]
    task_event=next(r for r in ev if r['status']=='typed_repair_task_generated')
    opened=next(r for r in ev if r['status']=='task_opened' and r['task']==task_event['task'])
    checked=next(r for r in ev if r['status']=='typed_repair_candidates_checked')
    trials=[r for r in ev if r['status']=='typed_repair_candidate_proposed']
    first=trials[0]
    assert ev.index(opened)<ev.index(checked)<ev.index(first)
    n0=sum(r['status']=='worklet_slice' for r in ev[:ev.index(opened)+1])+1
    n1=sum(r['status']=='worklet_slice' for r in ev[:ev.index(first)+1])+1
    first_pause=run('resumed','--slice-expansions',str(n0));assert first_pause['status']=='paused'
    a=O.Arena();ck=json.loads((root/'resumed/checkpoint.json').read_text())
    graph=O.need(a.unpack(ck['state']),'search/v212-fusion-snapshot',18)[6]
    active,memo,*_=O.need(graph,'runtime/task-graph',6)
    assert any(t.op=='task/repair' for t in active.args)
    mid=run('resumed','--slice-expansions',str(n1-n0),'--resume');assert mid['status']=='paused'
    a=O.Arena();ck=json.loads((root/'resumed/checkpoint.json').read_text())
    graph=O.need(a.unpack(ck['state']),'search/v212-fusion-snapshot',18)[6]
    active,memo,*_=O.need(graph,'runtime/task-graph',6)
    assert any(r.args[0].op=='task/repair' for r in memo.args)
    final=run('resumed','--resume');assert final['status']=='certified_claim' and final['verified']
    assert full['certificate']==final['certificate'] and full['paid']==final['paid'] and full['counts']==final['counts']
    f,r=(json.loads((root/d/'checkpoint.json').read_text()) for d in ('full','resumed'))
    assert f['state']==r['state'] and f['log_hash']==r['log_hash'] and f['log_events']==r['log_events']
    assert (root/'full/events.jsonl').read_bytes()==(root/'resumed/events.jsonl').read_bytes()
    startup=next(e for e in ev if e['status']=='startup')
    assert startup['derived_library_size']==startup['initial_grammar_definitions']==0
    a=O.Arena();cert=a.unpack(full['certificate']);winner=cert.args[2].args[0]
    rr=a.unpack(checked['result'])
    assert any(t.args[2] is winner for t in rr.args[1].args[0].args)
    print(json.dumps(dict(fixture='exposed typed witness construction wiring, direct syntax cost zero',
        status=full['status'],verified=True,initial_library=0,initial_grammar_definitions=0,
        repair_pause=n0,candidate_pause=n1,repair_candidates=checked['count'],proposed=len(trials),
        winning_candidate=O.show(winner),paid=full['paid'],events=f['log_events'],same_certificate=True,
        same_state=True,same_paid_ledger=True,same_append_only_event_hash=True,
        same_append_only_event_bytes=True,primary_discovery=False),indent=2))
