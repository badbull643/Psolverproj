"""Predeclared V136 exact-state intervention and deployment experiment."""
import json,hashlib
from pathlib import Path
from dataclasses import replace
from psolve import decision as E,agenda as A,action_learning as W,joint_learning as J,strategy as Q
from strategy_experiment import base,task
from action_experiment import extra
from joint_experiment import new
ROOT=Path('runs/v136_development')
FIXTURE=Path('tests/fixtures/v136_decision_experiment.json')
def make(n,p):
    if n in ('four_named','wide_wrong'):return extra(n,p)
    if n in ('shared_scaled','independent_named','fork_named','three_shared','joint_wrong','two_independent_scaled'):return new(n,p)
    return task(n,p)
def load():
    f=json.loads(FIXTURE.read_text());b=json.loads(Path(f['base_fixture']).read_text())
    g,_=base(b);p=json.loads(Path('runs/v135_development/selected_profile.json').read_text())
    parts=tuple(tuple(make(n,x) for n in f['families'] for x in f['partitions'][part]) for part in ('train','validation','transfer'))
    return f,g,p,parts
def pair_metrics(rows):
    es=[r['effect'] for r in rows if r['effect'] is not None]
    return dict(tasks=len(rows),checkpoints=len(es),comparable=sum(e['comparable'] for e in es),wins=sum(e['win'] for e in es),losses=sum(e['loss'] for e in es),
       ties=sum(e['comparable'] and not(e['win'] or e['loss']) for e in es),uncertain=sum(e['uncertain'] for e in es),signed_delta=sum(e['delta'] or 0 for e in es),
       capture_probes=sum(E.charge(r['capture']['counts']) for r in rows),
       paired_replay_probes=sum(e['paired_replay_probes'] for e in es),ideal_local_probe_saving=sum(e['ideal_local_probe_saving'] for e in es),purchases_break_even_once=sum(e['one_purchase_net']>=0 for e in es))

def main():
    f,g,prior,(tr,val,fresh0)=load();dhash=hashlib.sha256(FIXTURE.read_bytes()).hexdigest()
    assert dhash==(ROOT/'evaluation_freeze.txt').read_text().split()[0]
    assert f['min_pop']==E.MIN_POP and f['support']==E.SUPPORT and tuple(f['candidates'])==E.CANDIDATES
    lim=A.Limits(**f['limits']);q=E.Quota(**f['quota'])
    data=E.descriptor(g,prior,tr,val,lim,q);r=E.select(data);E.verify(data,r)
    print('training experiments',json.dumps(pair_metrics(r['pairs'])),flush=True)
    for t,row in zip(tr,r['pairs']):
        print('train',t.name,row['effect'],flush=True)
    for row in r['records']:
        print('validation',row['name'],len(row['profile']['routes']),row['metrics'],flush=True)
    assert r['selected'];print('selected',r['selected']['name'],flush=True)
    fresh=fresh0+tuple(make(n,'DX') for n in f['additional_transfer']);Q.partitions(tr,val,fresh)
    profiles={x['name']:x['profile'] for x in r['records']}
    profiles['selected']=r['selected']['profile'];profiles['v135']=prior
    ev=[]
    for t in fresh:
        rows={n:E.measured(t,W.apply(g,p),lim) for n,p in profiles.items()}
        for n,row in rows.items():J.evidence(t,row,W.apply(g,profiles[n]),lim)
        # Transfer local effects measured only AFTER selection; diagnostic,
        # never used to update the gate or tune the experiment.
        pair=E.pair(E.probe_descriptor(t,g,prior,lim),q);E.verify_pair(E.probe_descriptor(t,g,prior,lim),q,pair)
        ev.append(dict(task=t.to_data(),runs=rows,pair=pair))
        print('transfer',t.name,[(n,J.probes(row['report'])) for n,row in rows.items()],pair['effect'],flush=True)
    metrics={m:W.metrics(fresh,[row['runs'][m] for row in ev],lim) for m in profiles}
    p=profiles['selected'];h=W.apply(g,p)
    prev=json.loads(Path('runs/v133_development/adaptive_policy.json').read_text());composed=replace(h,adaptive_policy=Q.canonical(prev));comp=[]
    for t in (task('named_chain','Dcompose'),task('quantified_leaf','Dcompose'),task('scaled_chain','Dcompose')):
        z=Q.run(t,composed,prev,lim);Q.verify_run(t,composed,prev,lim,z);assert z['bundle'] is not None
        comp.append(dict(task=t.to_data(),report=z))
    out=dict(fixture_sha256=dhash,descriptor=data,report=r,profiles=profiles,transfer=ev,metrics=metrics,
        training_experiments=pair_metrics(r['pairs']),transfer_experiments=pair_metrics([x['pair'] for x in ev]),composition=comp)
    (ROOT/'decision_experiment.json').write_text(json.dumps(out,separators=(',',':')))
    (ROOT/'selected_profile.json').write_text(json.dumps(p,indent=2))
    (ROOT/'selected_grammar.json').write_text(json.dumps(h.to_data(),indent=2))
    (ROOT/'composed_grammar.json').write_text(json.dumps(composed.to_data(),indent=2))
    print('transfer experiments',json.dumps(out['transfer_experiments']),flush=True)
    print('metrics',json.dumps(metrics),flush=True)
if __name__=='__main__':main()
