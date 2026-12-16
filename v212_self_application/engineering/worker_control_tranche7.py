"""Standalone named task composition; exact pause/resume and proof replay."""
import json,os,pathlib,subprocess,sys,tempfile
from tranche7_controls import CONFIG5,EXPRESSION
from psolve import mission,base_objects as O
p=pathlib.Path(__file__).resolve().parents[1]
cfg=dict(CONFIG5,checkpoint_every=10)
with tempfile.TemporaryDirectory(prefix='v212-fragment-wiring-') as td:
    root=pathlib.Path(td)
    (root/'input.json').write_text(json.dumps(dict(schema=mission.SCHEMA,kind='evaluate',parameters={},term=EXPRESSION)))
    (root/'config.json').write_text(json.dumps(cfg))
    env=dict(os.environ,PYTHONPATH=str(p/'strict_source'),PYTHONDONTWRITEBYTECODE='1')
    args=[sys.executable,'-B','-m','psolve.worker','--input',str(root/'input.json'),'--config',str(root/'config.json')]
    def run(d,*extra):
        subprocess.run(args+['--directory',str(root/d),*extra],env=env,check=True)
        return json.loads((root/d/'result.json').read_text())
    full=run('full')
    assert full['status']=='certified_claim' and full['verified']
    ev=[json.loads(r)['event'] for r in (root/'full/events.jsonl').read_text().splitlines()]
    names=[r for r in ev if r['status']=='task_fragment_acquired'];probes=[r for r in ev if r['status']=='task_fragment_applied']
    assert len(names)==len(probes)==2
    assert {(r['positions'],r['unique']) for r in probes}=={(2,1),(2,2)}
    pause0=sum(r['status']=='worklet_slice' for r in ev[:ev.index(names[0])+1])+1
    pause1=sum(r['status']=='worklet_slice' for r in ev[:ev.index(probes[0])+1])+1
    first=run('resumed','--slice-expansions',str(pause0))
    mid=run('resumed','--slice-expansions',str(pause1-pause0),'--resume')
    assert first['status']==mid['status']=='paused'
    a=O.Arena();checkpoint=json.loads((root/'resumed/checkpoint.json').read_text())
    book=O.need(a.unpack(checkpoint['state']),'search/v212-fusion-snapshot',18)[17]
    assert len(O.need(book,'fragment/book',5)[3].args)==1
    final=run('resumed','--resume')
    assert final['status']=='certified_claim' and final['verified']
    assert full['certificate']==final['certificate'] and full['paid']==final['paid'] and full['counts']==final['counts']
    f,r=(json.loads((root/d/'checkpoint.json').read_text()) for d in ('full','resumed'))
    assert f['state']==r['state'] and f['paid']==r['paid'] and f['counts']==r['counts']
    assert f['log_hash']==r['log_hash'] and f['log_events']==r['log_events']
    assert (root/'full/events.jsonl').read_bytes()==(root/'resumed/events.jsonl').read_bytes()
    init=next(e for e in ev if e['status']=='startup')
    assert init['initial_grammar_definitions']==init['derived_library_size']==init['initial_task_fragments']==init['initial_fragment_sources']==0
    print(json.dumps(dict(fixture='exposed composition wiring only',initial_library=0,initial_grammar_definitions=0,initial_task_fragments=init['initial_task_fragments'],initial_fragment_sources=init['initial_fragment_sources'],
        status=full['status'],verified=full['verified'],expansions=full['search']['expansions'],name_pause=pause0,grant_pause=pause1,
        fragments=len(names),probes=[{k:v for k,v in t.items() if k not in ('task','evidence')} for t in probes],
        paid=f['paid'],events=f['log_events'],same_certificate=True,same_state=True,same_paid_ledger=True,
        same_append_only_event_hash=True,same_append_only_event_bytes=True,primary_discovery=False),indent=2))
