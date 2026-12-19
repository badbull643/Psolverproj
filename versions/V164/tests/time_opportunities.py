"""Exploratory process-CPU timing including screen/fork/checker overhead.
Not used in route fitting/validation, no broad runtime benchmark claim.
"""
import json,time,statistics,platform
from psolve import reservation as V,opportunity as U,decision as E
from reservation_experiment import setup,ROOT
from opportunity_experiment import task
def main():
    _,g,p,lim,q,_,_,_,_=setup();exp=json.loads((ROOT/'reservation_experiment.json').read_text())
    policies={r['mode']:r['policy'] for r in exp['records']}
    names=('named_chain','late_guard','delayed_guard','guard_chain','paired_guard','joint_wrong')
    modes=('skip','v137','learned_fixed','reserved_fixed');reps=3;rows=[]
    for repeat in range(reps):
        for n in names:
            t=task(n,'Timing')
            for m in modes[repeat:]+modes[:repeat]:
                c=time.process_time_ns();w=time.perf_counter_ns();r=V.run(t,g,policies[m],lim);cpu=time.process_time_ns()-c;wall=time.perf_counter_ns()-w
                rows.append(dict(task=n,repeat=repeat,mode=m,cpu_ns=cpu,wall_ns=wall,probes=U.view(r['run'])['charged_probes']))
    summary={m:dict(median_cpu_ns=sum(statistics.median(r['cpu_ns'] for r in rows if r['mode']==m and r['task']==n) for n in names),
        median_wall_ns=sum(statistics.median(r['wall_ns'] for r in rows if r['mode']==m and r['task']==n) for n in names),
        probes=sum(next(r['probes'] for r in rows if r['mode']==m and r['task']==n) for n in names)) for m in modes}
    (ROOT/'timing.json').write_text(json.dumps(dict(python=platform.python_version(),method='sum of per-task medians of 3 rotated-order runs, process CPU and elapsed wall time, includes runner and proof checks, excludes deterministic external replay; concurrent machine load may vary',rows=rows,summary=summary),indent=2))
    print(json.dumps(summary))
if __name__=='__main__':main()
