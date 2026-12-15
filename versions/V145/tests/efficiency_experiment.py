"""Exact ablations of V138 runner machinery, fresh scopes and paired CPU."""
import json,hashlib,time,statistics,platform
from pathlib import Path
from psolve import incremental as I,reservation as V,opportunity as U
from reservation_experiment import setup,extra
ROOT=Path('runs/v139_development');FIXTURE=Path('tests/fixtures/v139_efficiency.json')
def setup_eff():
    f=json.loads(FIXTURE.read_text());_,g,p,lim,q,_,_,_,_=setup()
    old=json.loads(Path('runs/v138_development/reservation_experiment.json').read_text())
    policies={r['mode']:r['policy'] for r in old['records']}
    return f,g,lim,policies
def run_task(t,g,lim,policy,mode):
    with I.scope(mode) as s:
        c=time.process_time_ns();w=time.perf_counter_ns();r=V.run(t,g,policy,lim);cpu=time.process_time_ns()-c;wall=time.perf_counter_ns()-w
        stats=dict(s.stats)
    return r,dict(cpu_ns=cpu,wall_ns=wall,stats=stats)
def main():
    f,g,lim,p=setup_eff();assert tuple(f['modes'])==I.MODES
    checks=[]
    for n in f['families']:
        for part in f['partitions']:
            t=extra(n,part);rows={}
            for m in I.MODES:
                r,perf=run_task(t,g,lim,p['reserved_fixed'],m);V.verify(t,g,p['reserved_fixed'],lim,r)
                rows[m]=dict(row=r,stats=perf['stats'])
            assert all(U.canonical(v['row'])==U.canonical(rows['legacy']['row']) for v in rows.values())
            checks.append(dict(task=t.to_data(),rows=rows))
            print('exact',t.name,U.view(rows['legacy']['row']['run'])['charged_probes'],flush=True)
    timings=[]
    # Same eight families, three rotated paired runs; timing partition
    # distinct from equivalence controls. Skip comparison is descriptive.
    modes=list(I.MODES)+['skip_legacy','skip_combined']
    for k in range(f['repeats']):
        for n in f['families']:
            t=extra(n,f['timing_partition']);ref={}
            for m in modes[k:]+modes[:k]:
                is_skip=m.startswith('skip_')
                mode=m.split('_',1)[1] if is_skip else m
                r,perf=run_task(t,g,lim,p['skip' if is_skip else 'reserved_fixed'],mode)
                ref[m]=r
                timings.append(dict(family=n,repeat=k,mode=m,probes=U.view(r['run'])['charged_probes'],**perf))
            assert all(U.canonical(ref[m])==U.canonical(ref['legacy']) for m in I.MODES)
            assert U.canonical(ref['skip_legacy'])==U.canonical(ref['skip_combined'])
    summary={}
    for m in modes:
        rs=[r for r in timings if r['mode']==m]
        summary[m]=dict(cpu_ns=sum(statistics.median(r['cpu_ns'] for r in rs if r['family']==n) for n in f['families']),
            wall_ns=sum(statistics.median(r['wall_ns'] for r in rs if r['family']==n) for n in f['families']),
            probes=sum(next(r['probes'] for r in rs if r['family']==n) for n in f['families']),
            stats={key:sum(r['stats'].get(key,0) for r in rs) for key in sorted({k for r in rs for k in r['stats']})})
    out=dict(fixture_sha256=hashlib.sha256(FIXTURE.read_bytes()).hexdigest(),python=platform.python_version(),checks=checks,timings=timings,summary=summary)
    (ROOT/'efficiency_experiment.json').write_text(json.dumps(out,separators=(',',':')))
    print('summary',json.dumps(summary),flush=True)
if __name__=='__main__':main()
