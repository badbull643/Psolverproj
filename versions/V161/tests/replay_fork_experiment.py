"""Independently rebuild the frozen acquisitions and verify every proof and charge."""
import hashlib,json,sys
from pathlib import Path
from psolve import fork as F,decision as E,agenda as A,strategy as Q,terms as T,reasoning as R,proofopt as P
from fork_experiment import load,historical,history_metrics,make,FIXTURE,EXTENSION,ROOT

def main(path):
    f,g,p,(tr,val,fresh0)=load();lim=A.Limits(**f['limits']);q=E.Quota(**f['quota'])
    x=json.loads(Path(path).read_text())
    assert x['fixture_sha256']==[hashlib.sha256(a.read_bytes()).hexdigest() for a in (FIXTURE,EXTENSION)]
    assert x['fixture_sha256']==[(ROOT/n).read_text().split()[0] for n in ('evaluation_freeze.txt','single_trial_freeze.txt')]
    assert tuple(f['candidates']+json.loads(EXTENSION.read_text())['additional_candidates'])==F.MODES and f['support']==F.SUPPORT
    fresh=fresh0+tuple(make(n,'FX') for n in f['additional_transfer']);Q.partitions(tr,val,fresh)
    tot=dict(historical_runs=0,training_runs=0,validation_runs=0,transfer_runs=0,policy_runs=0,checked_reports=0,negative_runs=0)
    def verify(t,r,m,routes):
        assert r['descriptor']==E.probe_descriptor(t,g,p,lim) and r['mode']==m and r['quota']==f['quota'] and r['routes']==routes
        assert F.verify(r,True)
        for report in [r['original_report'],r['report']]+[b['report'] for b in r['branches']]:
            if report['bundle'] is not None:
                assert R.same(P.verify_bundle(report['bundle']),t.targets);tot['checked_reports']+=1
            if not t.positive:assert report['bundle'] is None
        if not t.positive:tot['negative_runs']+=1
    old=historical();assert len(old)==len(x['history'])
    for a,b in zip(old,x['history']):
        assert F.compare_historical(a,b) and F.verify(b,True);tot['historical_runs']+=1
    h=history_metrics(x['history']);h['replay_equivalent_charged']=h['live_charged']+h['prefix_replay_avoided'];assert h==x['history_metrics']
    assert len(x['training'])==len(tr)
    for t,row in zip(tr,x['training']):
        assert t.to_data()==row['task'] and set(row['runs'])=={'skip','always','trial'}
        for m,r in row['runs'].items():verify(t,r,m,[]);tot['training_runs']+=1
    tables={m:F.fit(tr,[r['runs']['skip'] for r in x['training']],[r['runs'][m] for r in x['training']], 'context_key' if m=='trial' else 'key') for m in ('always','trial')}
    assert tables==x['tables']
    routes={'gated':F.admit(tables['always']),'gated_trial':F.admit(tables['trial'])};assert routes==x['routes']
    assert [r['mode'] for r in x['records']]==list(F.MODES)
    for row in x['records']:
        m=row['mode'];assert row['routes']==routes.get(m,[]) and len(row['validation'])==len(val)
        for t,r in zip(val,row['validation']):verify(t,r,m,row['routes']);tot['validation_runs']+=1
        assert F.metrics(val,row['validation'],lim)==row['metrics']
    sel=F.select_records(x['records']);assert F.canonical(sel)==F.canonical(x['selected'])
    z=R.decode(sel['query']);assert R.same(T.fast(z)({}),T.evaluate(z,{}))
    policy=json.loads((ROOT/'selected_policy.json').read_text())
    assert policy==F.purchase_policy(g,p,q,sel['name'],routes.get(sel['name'],[]))
    assert len(x['transfer'])==len(fresh)
    for t,row in zip(fresh,x['transfer']):
        assert row['task']==t.to_data() and set(row['runs'])==set(F.MODES)
        for m,r in row['runs'].items():verify(t,r,m,routes.get(m,[]));tot['transfer_runs']+=1
        assert F.canonical(F.run_policy(t,g,policy,lim))==F.canonical(row['runs'][sel['name']]);tot['policy_runs']+=1
    assert x['metrics']=={m:F.metrics(fresh,[r['runs'][m] for r in x['transfer']],lim) for m in F.MODES}
    print('V137 deterministic replay passed',json.dumps(tot,sort_keys=True),json.dumps(h,sort_keys=True))
if __name__=='__main__':main(sys.argv[1] if len(sys.argv)>1 else ROOT/'fork_experiment.json')
