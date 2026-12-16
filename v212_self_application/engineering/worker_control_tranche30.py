"""Exact source/worker comparison; exposed literal missions only."""
import json,os,pathlib,subprocess,sys,tempfile
P=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'strict_source'))
from psolve import mission
from tranche23_controls import TRANSFER
from tranche2_controls import CONFIG
assert len(sys.argv)==2,'pass exact CP29 strict_source directory'
with tempfile.TemporaryDirectory(prefix='v212-representation-') as td:
    root=pathlib.Path(td);base=pathlib.Path(sys.argv[1]).resolve()
    (root/'input.json').write_text(json.dumps(dict(schema=mission.SCHEMA,kind='evaluate',parameters={},term=TRANSFER)))
    (root/'config.json').write_text(json.dumps(CONFIG))
    (root/'compat.json').write_text(json.dumps(dict(CONFIG,structural_strategy_composition=False)))
    (root/'disabled.json').write_text(json.dumps(dict(CONFIG,structural_representation_optimization=False,structural_strategy_composition=False)))
    common=[sys.executable,'-B','-m','psolve.worker','--input',str(root/'input.json')]
    def run(d,*extra,source=P/'strict_source',config='compat'):
        env=dict(os.environ,PYTHONPATH=str(source),PYTHONDONTWRITEBYTECODE='1')
        subprocess.run(common+['--config',str(root/(config+'.json')),'--directory',str(root/d),*extra],env=env,check=True)
        return json.loads((root/d/'result.json').read_text())
    def events(d):return [json.loads(r)['event'] for r in (root/d/'events.jsonl').read_text().splitlines()]
    def checkpoint(d):return json.loads((root/d/'checkpoint.json').read_text())
    baseline=run('cp29',source=base,config='config');full=run('full');disabled=run('disabled',config='disabled')
    for r in (baseline,full,disabled):assert r['status']=='unresolved' and not r['verified'] and 'certificate' not in r
    assert baseline['identity']['source']!=full['identity']['source']
    assert baseline['identity']['input']==full['identity']['input']
    assert baseline['identity']['config']!=full['identity']['config'] # explicit CP31-off compatibility arm
    assert baseline['paid']==disabled['paid'] and baseline['counts']==disabled['counts']
    def debts(es):return sorted(json.dumps(z['request'],sort_keys=True) for z in es if z['status']=='information_debt_request' and z['dependency_status']=='open')
    assert debts(events('cp29'))==debts(events('full'))==debts(events('disabled'))
    for name in ('cp29','full','disabled'):
        s=next(z for z in events(name) if z['status']=='startup')
        assert all(s[k]==0 for k in ('derived_library_size','initial_grammar_definitions','initial_recursive_programs','initial_task_fragments','initial_fragment_sources','initial_service_contracts'))
        assert not s['initial_prior_knowledge'] and s['host_registry']==['proof-local-prepare']
    assert run('resume','--slice-expansions','15')['status']=='paused'
    assert run('resume','--slice-expansions','30','--resume')['status']=='paused'
    resumed=run('resume','--resume')
    for key in ('status','paid','counts','search','verified','reason','identity'):assert full[key]==resumed[key],key
    f,rr=(checkpoint('full'),checkpoint('resume'))
    for key in ('state','log_hash','log_events','paid','counts','terminal'):assert f[key]==rr[key],key
    assert (root/'full/events.jsonl').read_bytes()==(root/'resume/events.jsonl').read_bytes()
    def arm(r):return dict(identity=r['identity'],paid=r['paid'],expansions=r['search']['expansions'],status=r['status'],representation_cost={k:v for k,v in r['counts'].items() if k.startswith('B_representation')})
    print(json.dumps(dict(fixture='exposed literal nested proof debts; no mathematical discovery',
        CP29=arm(baseline),CP30=arm(full),CP30_disabled=arm(disabled),
        initial_libraries_empty=True,same_actual_debts=True,exact_checkpoint=True,exact_paid=True,exact_event_bytes=True,
        primary_discovery=False),indent=2))
