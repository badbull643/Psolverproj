"""Standalone curriculum and exact pause/resume of inherited open B contracts."""
import json,os,pathlib,subprocess,sys,tempfile
p=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p/'strict_source'))
from psolve import curriculum as CU,base_objects as O
from tranche18_controls import DATA,CONFIG

with tempfile.TemporaryDirectory(prefix='v212-recursive-transfer-') as td:
    root=pathlib.Path(td)
    (root/'input.json').write_text(json.dumps(DATA))
    (root/'config.json').write_text(json.dumps(dict(CONFIG,wall_seconds=60)))
    env=dict(os.environ,PYTHONPATH=str(p/'strict_source'),PYTHONDONTWRITEBYTECODE='1')
    args=[sys.executable,'-B','-m','psolve.curriculum_worker','--input',str(root/'input.json'),
          '--config',str(root/'config.json'),'--whole-catalogue-activation']
    def run(d,*extra):
        subprocess.run(args+['--directory',str(root/d),*extra],env=env,check=True)
        return json.loads((root/d/'result.json').read_text())
    full=run('full');assert full['status']=='completed' and full['completed']==7 and full['recursive_programs']==1,full
    ev=[json.loads(r)['event'] for r in (root/'full/events.jsonl').read_text().splitlines()]
    init=next(r for r in ev if r['status']=='curriculum_startup')
    assert init['initial_programs']==init['initial_grammar']==init['initial_receipts']==init['initial_recursive']==0
    starts=[r for r in ev if r['status']=='curriculum_task_start']
    assert [r['inherited_recursive'] for r in starts]==[0,0,1,0,1,0,1]
    assert all(r['initial_checked_tasks']==0 for r in starts)
    rows=[r for r in ev if r['status']=='curriculum_task_finished']
    assert [r['outcome'] for r in rows]==['certified']*5+['bounded']*2
    assert all(rows[i]['telemetry']['recursive_hits']>0 for i in (2,4,6))
    assert rows[6]['telemetry']['recursive_failures']>0
    # Pause immediately after training publishes the name, and again while
    # an inherited recursive invocation is waiting on a same-name child.
    n0=rows[0]['tick']
    req=next(r for r in ev if r['branch']==2 and r.get('event',{}).get('status')=='recursive_self_request' and r['event']['dependency_status']=='open')
    n1=req['tick'];assert n1>n0
    r0=run('resumed','--slice-transitions',str(n0));assert r0['status']=='paused'
    a=O.Arena();state=a.unpack(json.loads((root/'resumed/checkpoint.json').read_text())['state'])
    assert len(CU.recursive_rows(state.args[4]).args)==1 and state.args[6] is a.atom(None)
    r1=run('resumed','--slice-transitions',str(n1-n0),'--resume');assert r1['status']=='paused'
    a=O.Arena();state=a.unpack(json.loads((root/'resumed/checkpoint.json').read_text())['state'])
    active=state.args[6].args[0]
    # Runtime graph links are authoritative, independently of job telemetry.
    assert any(row.args[1].op=='task/recursive-call' and row.args[2].op=='task/recursive-call' for row in active.args[6].args[4].args)
    # Inherited provenance resides in the recursive book, not task memo.
    assert len(active.args[4].args[1].args)==6
    final=run('resumed','--resume');assert final['status']=='completed'
    f,r=(json.loads((root/d/'checkpoint.json').read_text()) for d in ('full','resumed'))
    assert full['paid']==final['paid'] and full['counts']==final['counts'] and full['ticks']==final['ticks']
    assert f['state']==r['state'] and f['log_hash']==r['log_hash'] and f['log_events']==r['log_events']
    assert (root/'full/events.jsonl').read_bytes()==(root/'resumed/events.jsonl').read_bytes()
    contracts=[r for r in ev if r.get('event',{}).get('status')=='recursive_open_contract_checked']
    print(json.dumps(dict(fixture='exposed nested logical proof curriculum, whole catalogue activation',
                          primary_discovery=False,initial_programs=0,initial_recursive=0,initial_grammar=0,
                          branches=len(rows),outcomes=[r['outcome'] for r in rows],
                          recursive_names=full['recursive_programs'],transferred_hits=[rows[i]['telemetry']['recursive_hits'] for i in (2,4,6)],
                          transferred_failures=rows[6]['telemetry']['recursive_failures'],open_contracts=len(contracts),
                          initial_checked_tasks_all_zero=True,validation_preferred=full['preferred'],
                          publication_pause=n0,recursive_wait_pause=n1,paid=f['paid'],ticks=full['ticks'],events=f['log_events'],
                          same_state=True,same_paid_ledger=True,same_append_only_event_hash=True,same_append_only_event_bytes=True),indent=2))
