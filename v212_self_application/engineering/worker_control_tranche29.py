"""Matched CP28->CP29 primary worker engineering control; not discovery."""
import json,os,pathlib,subprocess,sys,tempfile
P=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'strict_source'))
from psolve import mission,base_objects as O
from tranche23_controls import TRANSFER
CONFIG=dict(paid_cap=4_000_000,wall_seconds=20,syntax_cost=1,syntax_terms=200,
            proof_steps=32,frontier_states=400,checkpoint_every=10,
            memory_bytes=256*1024*1024,library_cap=32)
assert len(sys.argv)==2,'pass exact CP28 strict_source directory'
with tempfile.TemporaryDirectory(prefix='v212-economic-') as td:
    root=pathlib.Path(td)
    (root/'input.json').write_text(json.dumps(dict(schema=mission.SCHEMA,kind='evaluate',parameters={},term=TRANSFER)))
    for name,cfg in [('config',CONFIG),('eager',dict(CONFIG,construction_policy_economics=False)),('disabled',dict(CONFIG,structural_self_optimization=False))]:
        (root/(name+'.json')).write_text(json.dumps(cfg))
    common=[sys.executable,'-B','-m','psolve.worker','--input',str(root/'input.json')]
    def run(d,*extra,source=P/'strict_source',config='config'):
        env=dict(os.environ,PYTHONPATH=str(source),PYTHONDONTWRITEBYTECODE='1')
        subprocess.run(common+['--config',str(root/(config+'.json')),'--directory',str(root/d),*extra],env=env,check=True)
        return json.loads((root/d/'result.json').read_text())
    def events(d):return [json.loads(r)['event'] for r in (root/d/'events.jsonl').read_text().splitlines()]
    def checkpoint(d):return json.loads((root/d/'checkpoint.json').read_text())
    baseline=run('cp28',source=pathlib.Path(sys.argv[1]).resolve())
    full=run('full');eager=run('eager',config='eager');disabled=run('disabled',config='disabled')
    for r in (baseline,full,eager,disabled):assert r['status']=='unresolved' and not r['verified'] and 'certificate' not in r
    assert baseline['identity']['source']!=full['identity']['source']
    assert baseline['identity']['input']==full['identity']['input'] and baseline['identity']['config']==full['identity']['config']
    ev=events('full')
    assert not any(z['status']=='construction_policy_trial' for z in ev)
    assert any(z['status']=='construction_policy_trial' for z in events('cp28'))
    assert any(z['status']=='construction_policy_trial' for z in events('eager'))
    qs=[z for z in ev if z['status']=='construction_purchase_decision' and z['decision']]
    assert qs and all(z['decision']['decision']=='defer' for z in qs)
    assert full['paid']<baseline['paid'] and full['paid']<eager['paid']
    def debts(es):return sorted(json.dumps(z['request'],sort_keys=True) for z in es if z['status']=='information_debt_request' and z['dependency_status']=='open')
    assert debts(events('cp28'))==debts(ev)==debts(events('eager'))==debts(events('disabled'))
    def step(row):return sum(z['status']=='worklet_slice' for z in ev[:ev.index(row)+1])+1
    n0=step(qs[0]);n1=step(qs[-1])
    assert n1>=n0
    paused=run('resume','--slice-expansions',str(n0));assert paused['status']=='paused'
    if n1>n0:
        paused=run('resume','--slice-expansions',str(n1-n0),'--resume');assert paused['status']=='paused'
    resumed=run('resume','--resume')
    for key in ('status','paid','counts','search','verified','reason','identity'):assert full[key]==resumed[key],key
    f,rr=(checkpoint('full'),checkpoint('resume'))
    for key in ('state','log_hash','log_events','paid','counts','terminal'):assert f[key]==rr[key],key
    assert (root/'full/events.jsonl').read_bytes()==(root/'resume/events.jsonl').read_bytes()
    for name in ('cp28','full','eager','disabled'):
        startup=next(z for z in events(name) if z['status']=='startup')
        assert all(startup[k]==0 for k in ('derived_library_size','initial_grammar_definitions','initial_recursive_programs','initial_task_fragments','initial_service_contracts'))
        assert not startup['initial_prior_knowledge'] and startup['host_registry']==['proof-local-prepare']
    def arm(r):return dict(identity=r['identity'],paid=r['paid'],expansions=r['search']['expansions'],status=r['status'])
    print(json.dumps(dict(fixture='exposed literal nested proof debts; no mathematical discovery',
        CP28=arm(baseline),CP29=arm(full),CP29_eager=arm(eager),CP29_disabled=arm(disabled),
        gate_quotes=[z['decision'] for z in qs],gate_paid=sum(z['decision_paid'] for z in ev if z['status']=='construction_purchase_decision'),
        initial_libraries_empty=True,same_actual_debts=True,exact_checkpoint=True,
        exact_paid=True,exact_event_bytes=True,pause_after_quote=n0,second_pause=n1,primary_discovery=False),indent=2))
