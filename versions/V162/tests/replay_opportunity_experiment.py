"""Replay frozen rolling acquisition, independent proof/cost checks, and extension."""
import json,sys
from pathlib import Path
from psolve import opportunity as U,reservation as V,fork as F,decision as E,strategy as Q,proofopt as P,reasoning as R,terms as T
from opportunity_experiment import load,settings,task,diagnostic_metrics,ROOT
from opportunity_controls import run_control
from reservation_experiment import setup

def main(path):
    f,g,p,(tr,val,fresh0)=load();digest,lim,q=settings(f);x=json.loads(Path(path).read_text())
    assert digest==x['fixture_sha256'];fresh=fresh0+tuple(task(n,'OX') for n in f['additional_transfer']);Q.partitions(tr,val,fresh)
    counts=dict(training_tasks=0,diagnostic_pilots=0,validation_runs=0,transfer_runs=0,checked_reports=0,negative_runs=0,partial_controls=0,reservation_validation=0,reservation_transfer=0)
    def check(t,row,reproduce=True):
        r=row['legacy'] if 'legacy' in row else row
        assert r['descriptor']==E.probe_descriptor(t,g,p['prior'],lim)
        U.verify(row,reproduce)
        reports=[r['report'],r['original_report']]
        if 'legacy' in row:reports.extend(b['report'] for b in r['branches'])
        else:reports.extend(a['branch']['report'] for s in r['sites'] for a in s['pilots'])
        for a in reports:
            if a['bundle'] is not None:
                assert R.same(P.verify_bundle(a['bundle']),t.targets);counts['checked_reports']+=1
            if not t.positive:assert a['bundle'] is None
        if not t.positive:counts['negative_runs']+=1
    assert [r['task'] for r in x['training']]==[t.to_data() for t in tr]
    for t,r in zip(tr,x['training']):
        check(t,r['run']);counts['training_tasks']+=1;counts['diagnostic_pilots']+=sum(len(s['pilots']) for s in r['run']['sites'])
    diag=[r['run'] for r in x['training']];assert diagnostic_metrics(diag)==x['diagnostic_metrics']
    tables={m:U.fit(tr,diag,m=='adaptive') for m in ('fixed','adaptive')};assert tables==x['tables']
    routes={m:U.admit(v) for m,v in tables.items()};assert routes==x['routes']
    def get(m):return routes['fixed'] if m=='learned_fixed' else routes['adaptive'] if m.startswith('learned') else []
    assert [r['mode'] for r in x['records']]==list(U.MODES)
    for rec in x['records']:
        m=rec['mode'];assert rec['policy']==U.policy(g,p['prior'],q,m,get(m),p['routes']) and len(rec['validation'])==len(val)
        for t,r in zip(val,rec['validation']):
            check(t,r);assert U.canonical(U.run_policy(t,g,rec['policy'],lim))==U.canonical(r);counts['validation_runs']+=1
        assert U.metrics(val,rec['validation'],lim)==rec['metrics']
    s=F.select_records(x['records']);assert U.canonical(s)==U.canonical(x['selected'])
    z=R.decode(s['query']);assert R.same(T.fast(z)({}),T.evaluate(z,{}))
    assert json.loads((ROOT/'selected_policy.json').read_text())==x['records'][s['index']]['policy']
    assert [r['task'] for r in x['transfer']]==[t.to_data() for t in fresh]
    policies={r['mode']:r['policy'] for r in x['records']}
    for t,row in zip(fresh,x['transfer']):
        assert set(row['runs'])==set(U.MODES)
        for m,r in row['runs'].items():
            check(t,r);assert U.canonical(U.run_policy(t,g,policies[m],lim))==U.canonical(r);counts['transfer_runs']+=1
    assert x['metrics']=={m:U.metrics(fresh,[r['runs'][m] for r in x['transfer']],lim) for m in U.MODES}
    cs=json.loads((ROOT/'partial_controls.json').read_text())
    for positive,row in zip((True,False),cs):
        got=run_control(g,p['prior'],lim,positive);assert U.canonical(got)==U.canonical(row);counts['partial_controls']+=1
        for r in row['runs'].values():U.verify(r,True)
    print('primary deterministic replay passed',counts,flush=True)
    y=json.loads((ROOT/'reservation_experiment.json').read_text());dd,gg,pp,ll,qq,tt,vv,ff,primary=setup()
    assert dd==y['fixture_sha256'] and primary['fixture_sha256']==digest
    table=V.fit(tt,[r['run'] for r in primary['training']],routes['fixed']);plans=V.admit(table)
    assert table==y['table'] and plans==y['plans']
    assert [r['mode'] for r in y['records']]==list(V.MODES)
    for r in y['records']:
        assert r['policy']==V.policy(g,p['prior'],q,r['mode'],routes['fixed'],p['routes'],plans)
        for t,z in zip(vv,r['validation']):
            V.verify(t,g,r['policy'],lim,z,True);check(t,z['run'],False);counts['reservation_validation']+=1
        assert r['metrics']==U.metrics(vv,[a['run'] for a in r['validation']],lim)
    ss=F.select_records(y['records']);assert U.canonical(ss)==U.canonical(y['selected'])
    assert json.loads((ROOT/'reservation_policy.json').read_text())==y['records'][ss['index']]['policy']
    assert [r['task'] for r in y['transfer']]==[t.to_data() for t in ff]
    for t,r in zip(ff,y['transfer']):
        assert set(r['runs'])==set(V.MODES)
        for c in y['records']:
            z=r['runs'][c['mode']];V.verify(t,g,c['policy'],lim,z,True);check(t,z['run'],False);counts['reservation_transfer']+=1
    assert y['metrics']=={m:U.metrics(ff,[r['runs'][m]['run'] for r in y['transfer']],lim) for m in V.MODES}
    print('V138 all deterministic replay passed',json.dumps(counts,sort_keys=True),flush=True)
if __name__=='__main__':main(sys.argv[1] if len(sys.argv)>1 else ROOT/'opportunity_experiment.json')
