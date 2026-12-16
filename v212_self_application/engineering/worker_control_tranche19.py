"""Re-run original exposed F3 mission/config verbatim, not a discovery benchmark."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

P=Path(__file__).resolve().parents[1]
F3=P.parent/'v211_full_structure/dev'
env=dict(os.environ,PYTHONPATH=str(P/'strict_source'),PYTHONDONTWRITEBYTECODE='1')
old=json.loads((F3/'evidence/F3-mechanics.json').read_text())['exposed_metrics']
with tempfile.TemporaryDirectory(prefix='v212-f3-regression-') as td:
    root=Path(td)
    args=[sys.executable,'-B','-m','psolve.worker','--input',str(F3/'engineering-input.json'),'--config',str(F3/'config.json')]
    def run(d,*extra):
        subprocess.run(args+['--directory',str(root/d),*extra],env=env,check=True)
        return json.loads((root/d/'result.json').read_text())
    full=run('full')
    paused=run('sliced','--slice-expansions','128')
    resumed=run('sliced','--resume')
    assert full['verified'] and full['status']=='certified_claim'
    assert paused['status']=='paused' and not paused['verified']
    for k in ('paid','counts','search','replay_paid','certificate','identity'):
        assert full[k]==resumed[k],k
    f,r=[json.loads((root/d/'checkpoint.json').read_text()) for d in ('full','sliced')]
    for k in ('state','log_hash','log_events','paid','counts','terminal'):
        assert f[k]==r[k],k
    assert (root/'full/events.jsonl').read_bytes()==(root/'sliced/events.jsonl').read_bytes()
    startup=next(e for e in [json.loads(row)['event'] for row in (root/'full/events.jsonl').read_text().splitlines()] if e['status']=='startup')
    assert startup['derived_library_size']==startup['initial_grammar_definitions']==startup['initial_recursive_programs']==startup['initial_task_fragments']==0
    assert not startup['initial_prior_knowledge']
    print(json.dumps(dict(scope='original archived F3 exposed engineering input/config only; not primary discovery; CP18 local process, F3 hosted historical comparison',
        source_identity=full['identity']['source'],input_identity=full['identity']['input'],config_identity=full['identity']['config'],
        original_f3_paid=old['paid'],original_f3_replay_paid=old['replay_paid'],
        cp18_paid=full['paid'],cp18_replay_paid=full['replay_paid'],cp18_status=full['status'],cp18_verified=full['verified'],
        initial_programs=startup['derived_library_size'],initial_grammar=startup['initial_grammar_definitions'],initial_recursive=startup['initial_recursive_programs'],initial_fragments=startup['initial_task_fragments'],
        pause_expansions=128,paused_status=paused['status'],events=f['log_events'],same_certificate=True,same_paid_ledger=True,
        same_state=True,same_log_hash=True,same_log_bytes=True,original_f3_expansions=old['search']['expansions'],
        cp18_expansions=full['search']['expansions'],current_isolation_probes=False,primary_discovery=False),indent=2))
