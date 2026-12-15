"""Replay trace lineages, resource counts, policy fitting and transfer."""
import json,hashlib,sys
from pathlib import Path
from dataclasses import replace
from psolve import action_learning as W,strategy as Q,reasoning as R,terms as T,proofopt as P
from action_experiment import FIXTURE,partitions,base,task
def main(path):
    f=json.loads(FIXTURE.read_text());x=json.loads(Path(path).read_text())
    assert x['fixture_sha256']==hashlib.sha256(FIXTURE.read_bytes()).hexdigest()
    g,tr,val,lim=W.decode(x['descriptor']);b,(t0,v0,fresh0)=partitions(f);g0,optional=base(b)
    assert g.to_data()==g0.to_data() and [t.to_data() for t in tr]==[t.to_data() for t in t0] and [t.to_data() for t in val]==[t.to_data() for t in v0]
    r=x['report'];assert W.verify(x['descriptor'],r,True);q=R.decode(r['query']);assert R.same(T.fast(q)({}),T.evaluate(q,{}))
    learned=min((a for a in r['records'] if a['profile'] and a['profile']['weight']),key=lambda a:(W.rank(a['metrics'],a['profile']),a['name']))
    p=r['selected']['profile'];profiles=dict(baseline=None,neutral=next(a['profile'] for a in r['records'] if a['name']=='neutral'),selected=p,best_learned=learned['profile'])
    assert W.canonical(profiles)==W.canonical(x['profiles']) and x['best_learned']==learned['name']
    fresh=fresh0+tuple(task(n,'X') for n in b['additional_transfer']);Q.partitions(tr,val,fresh)
    assert len(fresh)==len(x['transfer'])
    totals=dict(training_tasks=len(tr),validation_tasks=len(val),transfer_tasks=len(fresh),profiles=len(r['records']),training_runs=0,validation_runs=0,transfer_runs=0,compiled_lineages=0,checked_bundles=0,negative_runs=0,action_events=0,censored_offers=0,credited_events=0,base_pops=0,guided_pops=0,composed_runs=0)
    def count(run,t,kind):
        report=run['report'];events,popped,credit=W.inspect_trace(report);s=report['stats'].get('action_guidance',{})
        totals[kind]+=1;totals['action_events']+=len(events);totals['credited_events']+=len(credit);totals['censored_offers']+=sum(e['status']=='offered' and e['child'] not in popped for _,e in events.values())
        totals['base_pops']+=s.get('base_pops',0);totals['guided_pops']+=s.get('guided_pops',0);totals['compiled_lineages']+=report['stats']['completed']
        if report['bundle'] is not None:assert R.same(P.verify_bundle(report['bundle']),t.targets);totals['checked_bundles']+=1
        if not t.positive:assert report['bundle'] is None;totals['negative_runs']+=1
    for t,row in zip(tr,r['training']):
        for run in row['runs']:count(run,t,'training_runs')
    for rec in r['records']:
        for t,run in zip(val,rec['validation']):count(run,t,'validation_runs')
    for t,row in zip(fresh,x['transfer']):
        assert row['task']==t.to_data() and set(row['runs'])==set(profiles)
        for n,run in row['runs'].items():W.evidence(t,run,W.apply(g,profiles[n]),lim,reproduce=True);count(run,t,'transfer_runs')
    prev=json.loads(Path('runs/v133_development/adaptive_policy.json').read_text());composed=replace(W.apply(g,p),adaptive_policy=Q.canonical(prev))
    expected=(task('named_chain','composition'),task('quantified_leaf','composition'),task('scaled_chain','composition'))
    assert len(x['composition'])==len(expected)
    for t,row in zip(expected,x['composition']):
        assert row['task']==t.to_data();Q.verify_run(t,composed,prev,lim,row['report'],True);totals['composed_runs']+=1
    print(json.dumps(totals,indent=2))
if __name__=='__main__':main(sys.argv[1])
