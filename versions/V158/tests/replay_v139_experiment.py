"""Semantic replay of V139. Timing records are checked, not expected to repeat."""
import hashlib,json,statistics
from pathlib import Path
from psolve import incremental as I,opportunity as U,reservation as V,strategy as Q,projection as P,reasoning as R,terms as T
from psolve.spec import Spec
from efficiency_experiment import setup_eff,run_task
from opportunity_experiment import load,settings
from opportunity_controls import run_control
from reservation_experiment import setup
from projection_experiment import path,limits,independent_literal
ROOT=Path('runs/v139_development')
OLD=Path('runs/v138_development')
def read(p):return json.loads(p.read_text())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def equal(a,b):assert U.canonical(a)==U.canonical(b)
def main():
    for freeze in ('evaluation_freeze.txt','projection_freeze.txt'):
        for line in (ROOT/freeze).read_text().splitlines():
            d,p=line.split();assert d==digest(Path(p))
    f,g,lim,p=setup_eff();e=read(ROOT/'efficiency_experiment.json')
    assert e['fixture_sha256']==digest(Path('tests/fixtures/v139_efficiency.json'))
    checks=0
    for row in e['checks']:
        t=Q.Task.from_data(row['task'])
        for m in I.MODES:
            r,perf=run_task(t,g,lim,p['reserved_fixed'],m)
            equal(r,row['rows'][m]['row']);equal(perf['stats'],row['rows'][m]['stats']);V.verify(t,g,p['reserved_fixed'],lim,r)
            checks+=1
    for m,s in e['summary'].items():
        rs=[r for r in e['timings'] if r['mode']==m]
        assert len(rs)==len(f['families'])*f['repeats']
        for key in ('cpu_ns','wall_ns'):
            assert s[key]==sum(statistics.median(r[key] for r in rs if r['family']==n) for n in f['families'])
        assert s['probes']==sum(next(r['probes'] for r in rs if r['family']==n) for n in f['families'])
        assert s['stats']=={key:sum(r['stats'].get(key,0) for r in rs) for key in sorted({k for r in rs for k in r['stats']})}
    print('execution ablation replay',checks,'exact rows and timing aggregate arithmetic',flush=True)
    f0,g0,p0,_=load();_,lim0,_=settings(f0)
    x=read(OLD/'opportunity_experiment.json');m=x['selected']['name'];pol=x['records'][x['selected']['index']]['policy']
    for row in x['transfer']:
        t=Q.Task.from_data(row['task'])
        with I.scope('combined'):r=U.run_policy(t,g0,pol,lim0)
        equal(r,row['runs'][m]);U.verify(r,False)
    y=read(OLD/'reservation_experiment.json');m=y['selected']['name'];pol=y['records'][y['selected']['index']]['policy']
    for row in y['transfer']:
        t=Q.Task.from_data(row['task'])
        with I.scope('combined'):r=V.run(t,g,pol,lim)
        equal(r,row['runs'][m]);V.verify(t,g,pol,lim,r)
    for b,r in zip((True,False),read(OLD/'partial_controls.json')):
        with I.scope('combined'):got=run_control(g0,p0['prior'],lim0,b)
        equal(got,r)
    print('optimised inherited transfer',len(x['transfer']),len(y['transfer']),'forced partial controls 2',flush=True)
    fpath=Path('tests/fixtures/v139_projection_extension.json');f=read(fpath);z=read(ROOT/'projection_experiment.json');assert z['fixture_sha256']==digest(fpath)
    for row in z['challenge']+z['transfer']:
        n=row['encoding'];params=row['parameters'];s=Spec(str(path(n)));c=row['certificate'];r=row['result']
        assert row['encoding_sha256']==digest(path(n))
        equal(c,P.projection(P.descriptor(s.term,params),f['assignment_cap']))
        equal(r,P.solve(c,**limits(f)));P.verify_result(c,r)
        if row['original_exhaustive'] is not None:assert independent_literal(s,params)==row['original_exhaustive']
        if row['ordinary_equivalence'] is True:
            assert T.fast(P.relation_term(c))(params) is True
            assert T.fast(R.decode(c['projected_term']))(params)==row['original_exhaustive']
    for row in z['unsupported']:
        s=Spec(str(path(row['encoding'])))
        try:P.projection(P.descriptor(s.term,s.params),f['assignment_cap'])
        except P.Unsupported as exc:assert str(exc)==row['reason']
        else:raise AssertionError('unsupported accepted')
    print('projection replay',len(z['challenge']),len(z['transfer']),len(z['unsupported']),flush=True)
    bp=Path('tests/fixtures/v139_frontier.json');b=read(ROOT/'frontier_baseline.json')
    assert b['fixture_sha256']==digest(bp);enc=Path(read(bp)['primary']);assert b['encoding_sha256']==digest(enc)
    s=Spec(str(enc))
    for row in b['rows']:
        params=row['parameters'];assert row['cardinality']==s.space(params).size()
        w=frozenset(tuple(p) for p in row['witness']);assert s.holds(w,params) and s.val(w,params)==row['value']
        if row['exhausted']:assert independent_literal(s,params)==row['value']
    print('literal baseline: complete values and all witnesses checked; timeouts observational',flush=True)
if __name__=='__main__':main()
