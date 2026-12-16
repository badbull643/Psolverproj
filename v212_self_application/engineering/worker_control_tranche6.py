"""Standalone meta-task, actual fork, live application and exact resume."""
import json,os,pathlib,subprocess,sys,tempfile
from tranche6_controls import CONFIG5
from psolve import mission,base_objects as O
p=pathlib.Path(__file__).resolve().parents[1]
cfg=dict(CONFIG5,checkpoint_every=100)
with tempfile.TemporaryDirectory(prefix='v212-policy-wiring-') as td:
    root=pathlib.Path(td)
    (root/'input.json').write_text(json.dumps(dict(schema=mission.SCHEMA,kind='evaluate',parameters={},
      term='(0+0+0 == 0) and (1+1+1 == 3) and exists(x, integers(0,3), False)')))
    (root/'config.json').write_text(json.dumps(cfg))
    env=dict(os.environ,PYTHONPATH=str(p/'strict_source'),PYTHONDONTWRITEBYTECODE='1')
    args=[sys.executable,'-B','-m','psolve.worker','--input',str(root/'input.json'),'--config',str(root/'config.json')]
    def run(d,n,*extra):
        subprocess.run(args+['--directory',str(root/d),'--slice-expansions',str(n),*extra],env=env,check=True)
        return json.loads((root/d/'result.json').read_text())
    full=run('full',300)
    ev=[json.loads(r)['event'] for r in (root/'full/events.jsonl').read_text().splitlines()]
    trials=[r for r in ev if r['status']=='policy_trial_observed']
    assert len(trials)==2, [r['status'] for r in ev if 'policy' in r['status']]
    stage=[r for r in ev if r['status']=='policy_activated'];assert len(stage)==1
    # The open meta task and active policy are separate interruption points.
    trial_slice=sum(r['status']=='worklet_slice' for r in ev[:ev.index(trials[0])+1])+1
    lease_slice=sum(r['status']=='worklet_slice' for r in ev[:ev.index(stage[0])+1])+7
    first=run('resumed',trial_slice)
    mid=run('resumed',lease_slice-trial_slice,'--resume')
    a=O.Arena();checkpoint=json.loads((root/'resumed/checkpoint.json').read_text())
    meta=O.need(a.unpack(checkpoint['state']),'search/v212-fusion-snapshot',18)[16]
    assert meta.args[2].atom>0
    last=run('resumed',300-lease_slice,'--resume')
    assert full['status']==first['status']==mid['status']==last['status']=='paused'
    f,r=(json.loads((root/d/'checkpoint.json').read_text()) for d in ('full','resumed'))
    assert f['state']==r['state'] and f['paid']==r['paid'] and f['counts']==r['counts']
    assert f['log_hash']==r['log_hash'] and f['log_events']==r['log_events']
    assert (root/'full/events.jsonl').read_bytes()==(root/'resumed/events.jsonl').read_bytes()
    init=next(e for e in ev if e['status']=='startup')
    assert init['initial_grammar_definitions']==init['derived_library_size']==0
    live=next(e for e in ev if e['status']=='policy_applied_to_live_work')
    assert live['worklet']==trials[1]['worklets'][0]
    assert any(e['status']=='policy_rollback' for e in ev)
    print(json.dumps(dict(fixture='exposed meta-policy wiring only',initial_library=init['derived_library_size'],
        initial_grammar_definitions=init['initial_grammar_definitions'],expansions=300,trial_pause=trial_slice,lease_pause=lease_slice,
        trials=[{k:v for k,v in t.items() if k!='report'} for t in trials],
        live_first_worklet=live['worklet'],paid=f['paid'],events=f['log_events'],same_state=True,same_paid_ledger=True,
        same_append_only_event_hash=True,same_append_only_event_bytes=True,primary_discovery=False),indent=2))
