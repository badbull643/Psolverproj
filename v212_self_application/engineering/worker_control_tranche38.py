"""Standalone worker carry and exact resume, exposed engineering inputs."""
import json,os,pathlib,subprocess,sys,tempfile
from tranche38_controls import CONFIG,DATA
P=pathlib.Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='psolve-composition-') as d:
    root=pathlib.Path(d)
    (root/'input.json').write_text(json.dumps(dict(DATA,tasks=DATA['tasks'][:4])))
    # Avoid repeated disk serialization on this small engineering control.
    config=dict(CONFIG,checkpoint_every=2000)
    (root/'config.json').write_text(json.dumps(config))
    env=dict(os.environ,PYTHONPATH=str(P/'strict_source'),PYTHONDONTWRITEBYTECODE='1')
    def run(name,*extra):
        subprocess.run([sys.executable,'-B','-m','psolve.curriculum_worker','--input',str(root/'input.json'),
            '--config',str(root/'config.json'),'--directory',str(root/name),'--no-portfolio-experiments',*extra],env=env,check=True)
        return json.loads((root/name/'result.json').read_text())
    full=run('full')
    assert full['status']=='completed' and full['construction_definitions']==2
    paused=run('resume','--slice-transitions','150')
    assert paused['status']=='paused'
    resumed=run('resume','--resume')
    for k in full:assert full[k]==resumed[k],k
    assert (root/'full/events.jsonl').read_bytes()==(root/'resume/events.jsonl').read_bytes()
    a,b=(json.loads((root/x/'checkpoint.json').read_text()) for x in ('full','resume'))
    for k in ('state','counts','paid','log_hash','log_events','terminal'):assert a[k]==b[k],k
    events=[json.loads(r)['event'] for r in (root/'full/events.jsonl').read_text().splitlines()]
    startup=next(e for e in events if e['status']=='curriculum_startup')
    assert not any(startup[k] for k in ('initial_programs','initial_grammar','initial_receipts','initial_recursive','initial_construction_definitions','initial_construction_examples'))
    used=[e['branch'] for e in events if e['status']=='curriculum_engine_event' and e['event']['status']=='construction_composition_used']
    assert used==[2,4,6]
    print(json.dumps(dict(status=full['status'],source=full['identity']['source'],paid=full['paid'],ticks=full['ticks'],
        completed=full['completed'],comparison=full['comparison'],composition_use_branches=used,empty_initial_catalogue=True,
        resumed_completed_at_pause=paused['completed'],exact_resume=True,fixture='exposed engineering control',primary_discovery=False),indent=2))
