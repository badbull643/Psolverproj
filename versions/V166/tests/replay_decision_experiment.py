"""Replay every exact state, paired continuation, policy and fresh case."""
import json,sys,hashlib
from pathlib import Path
from dataclasses import replace
from psolve import decision as E,action_learning as W,joint_learning as J,strategy as Q,terms as T,reasoning as R,proofopt as P
from decision_experiment import FIXTURE,load,make,pair_metrics,ROOT
from later_decisions import FIXTURE as LATER

def main(path):
    f,g,prior,(tr,val,fresh0)=load();x=json.loads(Path(path).read_text())
    assert x['fixture_sha256']==hashlib.sha256(FIXTURE.read_bytes()).hexdigest()
    gg,pp,t0,v0,lim,q=E.decode(x['descriptor'])
    assert gg.to_data()==g.to_data() and pp==prior and [t.to_data() for t in t0]==[t.to_data() for t in tr] and [t.to_data() for t in v0]==[t.to_data() for t in val]
    r=x['report'];assert E.verify(x['descriptor'],r,True)
    z=R.decode(r['query']);assert R.same(T.fast(z)({}),T.evaluate(z,{}))
    profiles={row['name']:row['profile'] for row in r['records']};profiles['selected']=r['selected']['profile'];profiles['v135']=prior
    assert E.canonical(profiles)==E.canonical(x['profiles'])
    fresh=fresh0+tuple(make(n,'DX') for n in f['additional_transfer']);Q.partitions(tr,val,fresh)
    assert len(fresh)==len(x['transfer'])
    tot=dict(training_tasks=len(tr),validation_tasks=len(val),transfer_tasks=len(fresh),candidates=len(r['records']),training_captures=0,transfer_captures=0,later_captures=0,
        exact_checkpoints=0,continuation_runs=0,validation_runs=0,transfer_runs=0,checked_bundles=0,negative_runs=0,composed_runs=0)
    def count(t,report):
        if report['bundle'] is not None:
            assert R.same(P.verify_bundle(report['bundle']),t.targets);tot['checked_bundles']+=1
        if not t.positive:assert report['bundle'] is None;tot['negative_runs']+=1
    def count_pair(t,p,k):
        tot[k]+=1;count(t,p['capture']['baseline'])
        if p['capture']['snapshot'] is not None:tot['exact_checkpoints']+=1
        for b in p['branches']:tot['continuation_runs']+=1;count(t,b['report'])
    for t,p in zip(tr,r['pairs']):count_pair(t,p,'training_captures')
    for rec in r['records']:
        for t,row in zip(val,rec['validation']):tot['validation_runs']+=1;count(t,row['report'])
    for t,row in zip(fresh,x['transfer']):
        assert row['task']==t.to_data() and set(row['runs'])==set(profiles)
        d=E.probe_descriptor(t,g,prior,lim);E.verify_pair(d,q,row['pair'],True);count_pair(t,row['pair'],'transfer_captures')
        for n,run in row['runs'].items():
            J.evidence(t,run,W.apply(g,profiles[n]),lim,True);tot['transfer_runs']+=1;count(t,run['report'])
        for k in ('status','score','stats','archive','calls','bundle'):
            assert E.canonical(row['pair']['capture']['baseline'][k])==E.canonical(row['runs']['v135']['report'][k])
    assert x['metrics']=={m:W.metrics(fresh,[row['runs'][m] for row in x['transfer']],lim) for m in profiles}
    assert x['training_experiments']==pair_metrics(r['pairs']) and x['transfer_experiments']==pair_metrics([row['pair'] for row in x['transfer']])
    prev=json.loads(Path('runs/v133_development/adaptive_policy.json').read_text());composed=replace(W.apply(g,profiles['selected']),adaptive_policy=Q.canonical(prev))
    expected=tuple(make(n,'Dcompose') for n in ('named_chain','quantified_leaf','scaled_chain'));assert len(x['composition'])==len(expected)
    for t,row in zip(expected,x['composition']):
        assert row['task']==t.to_data();Q.verify_run(t,composed,prev,lim,row['report'],True);tot['composed_runs']+=1
    later=json.loads((ROOT/'later_experiment.json').read_text());lf=json.loads(LATER.read_text())
    assert later['fixture_sha256']==hashlib.sha256(LATER.read_bytes()).hexdigest()
    expected=[(i,make(n,lf['partition'])) for i in lf['thresholds'] for n in lf['families']]
    assert len(later['rows'])==len(expected)
    for (i,t),row in zip(expected,later['rows']):
        assert row['threshold']==i and row['task']==t.to_data()
        E.verify_pair(E.probe_descriptor(t,g,prior,lim),q,row['pair'],True,i);count_pair(t,row['pair'],'later_captures')
    assert later['metrics']==pair_metrics([r['pair'] for r in later['rows']])
    print(json.dumps(tot,indent=2))
if __name__=='__main__':main(sys.argv[1])
