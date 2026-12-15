"""Reconstruct paired interventions, gate fit, ordinary minimum and transfer."""
import json,hashlib,sys
from pathlib import Path
from dataclasses import replace
from psolve import joint_learning as J,action_learning as W,strategy as Q,terms as T,reasoning as R,proofopt as P
from joint_experiment import FIXTURE,partitions,base,task,new

def main(path):
    f=json.loads(FIXTURE.read_text());x=json.loads(Path(path).read_text())
    assert x['fixture_sha256']==hashlib.sha256(FIXTURE.read_bytes()).hexdigest()
    g,tr,val,lim=J.decode(x['descriptor']);b,parts=partitions(json.loads(Path(f['base_fixture']).read_text()))
    tr0,val0,fresh0=tuple(p+tuple(new(n,y) for n in f['new_families'] for y in f['new_partitions'][part]) for p,part in zip(parts,('train','validation','transfer')))
    g0,_=base(b)
    assert g.to_data()==g0.to_data() and [t.to_data() for t in tr]==[t.to_data() for t in tr0] and [t.to_data() for t in val]==[t.to_data() for t in val0]
    r=x['report'];assert J.verify(x['descriptor'],r,True)
    q=R.decode(r['query']);assert R.same(T.fast(q)({}),T.evaluate(q,{}))
    profiles={row['name']:row['profile'] for row in r['records']}
    profiles['selected']=r['selected']['profile']
    profiles['v134']=json.loads(Path('runs/v134_development/selected_profile.json').read_text())
    assert J.canonical(profiles)==J.canonical(x['profiles'])
    fresh=fresh0+tuple(new(n,'JX') if n=='two_independent_scaled' else task(n,'JX') for n in f['additional_transfer']);Q.partitions(tr,val,fresh)
    assert len(fresh)==len(x['transfer'])
    totals=dict(training_tasks=len(tr),validation_tasks=len(val),transfer_tasks=len(fresh),candidates=len(r['records']),training_runs=0,paired_runs=0,validation_runs=0,transfer_runs=0,checked_bundles=0,negative_runs=0,composed_runs=0,joint_reorders=0,goal_reorders=0)
    def count(t,run,kind):
        report=run['report'];totals[kind]+=1
        if report['bundle'] is not None:assert R.same(P.verify_bundle(report['bundle']),t.targets);totals['checked_bundles']+=1
        if not t.positive:assert report['bundle'] is None;totals['negative_runs']+=1
        s=report['stats'].get('action_guidance',{})
        for k in ('joint_reorders','goal_reorders'):totals[k]+=s.get(k,0)
    for t,row in zip(tr,r['training']):
        for run in row['runs']:count(t,run,'training_runs')
    for t,row in zip(tr,r['pairs']):
        for run in row['runs'].values():count(t,run,'paired_runs')
    for row in r['records']:
        for t,run in zip(val,row['validation']):count(t,run,'validation_runs')
    for t,row in zip(fresh,x['transfer']):
        assert row['task']==t.to_data() and set(row['runs'])==set(profiles)
        for n,run in row['runs'].items():
            J.evidence(t,run,W.apply(g,profiles[n]),lim,True);count(t,run,'transfer_runs')
    assert x['metrics']=={m:W.metrics(fresh,[row['runs'][m] for row in x['transfer']],lim) for m in profiles}
    assert x['transfer_contrasts']==J.factorial(x['transfer'],lim)
    prev=json.loads(Path('runs/v133_development/adaptive_policy.json').read_text());composed=replace(W.apply(g,profiles['selected']),adaptive_policy=Q.canonical(prev))
    expected=(task('named_chain','Jcompose'),task('quantified_leaf','Jcompose'),task('scaled_chain','Jcompose'))
    assert len(x['composition'])==len(expected)
    for t,row in zip(expected,x['composition']):
        assert row['task']==t.to_data();Q.verify_run(t,composed,prev,lim,row['report'],True);totals['composed_runs']+=1
    print(json.dumps(totals,indent=2))
if __name__=='__main__':main(sys.argv[1])
