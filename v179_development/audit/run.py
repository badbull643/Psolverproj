"""Frozen V179 experiment runner. No references copied into any child."""
import concurrent.futures, json, os, shutil, signal, subprocess, sys, tempfile, time
from pathlib import Path
from psolve import growth as G, goal_search as S
ROOT=Path(__file__).resolve().parents[1]
MODES=S.MODES
BUDGET=6
CAP=30000
COST=5
WORKERS=4

def run_one(job,mode,prior,root,cap=CAP):
    case=job['id']
    out=root/mode/case
    out.mkdir(parents=True,exist_ok=False)
    (out/'before.json').write_text(json.dumps(prior,indent=1,sort_keys=True))
    with tempfile.TemporaryDirectory(prefix='v179-') as t:
        td=Path(t)
        shutil.copytree(ROOT/'psolve',td/'psolve',ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copy2(ROOT/job['input'],td/'problem.json')
        shutil.copy2(out/'before.json',td/'catalogue.json')
        env=dict(os.environ,PYTHONPATH=str(td),PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(td),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
        cmd=[sys.executable,'-m','psolve.run','problem.json','--grammar-mode',mode,'--budget',str(BUDGET),'--grammar-trials',str(cap),'--grammar-cost',str(COST),'--grammar-library','catalogue.json','--out','answer.json']
        start=time.monotonic()
        with (out/'stdout.log').open('w') as so,(out/'stderr.log').open('w') as se:
            p=subprocess.Popen(cmd,cwd=td,env=env,stdout=so,stderr=se,start_new_session=True)
            pid,stat,usage=os.wait4(p.pid,os.WNOHANG)
            watchdog=False
            while not pid:
                if time.monotonic()-start>12:
                    watchdog=True
                    os.killpg(p.pid,signal.SIGKILL)
                    pid,stat,usage=os.wait4(p.pid,0)
                    break
                time.sleep(.015)
                pid,stat,usage=os.wait4(p.pid,os.WNOHANG)
            p.returncode=os.waitstatus_to_exitcode(stat)
        proc=dict(case=case,mode=mode,elapsed_seconds=time.monotonic()-start,cpu_user=usage.ru_utime,cpu_system=usage.ru_stime,max_rss_kib=usage.ru_maxrss,exit_code=p.returncode,watchdog=watchdog,command=cmd)
        (out/'process.json').write_text(json.dumps(proc,indent=1))
        for f in ('answer.json','answer.txt'):
            if (td/f).exists():
                shutil.copy2(td/f,out/f)
        # A failed child is retained; the next case receives the last
        # checked catalogue, never a partial unauthorized promotion.
        if not watchdog and p.returncode==0 and (td/'answer.json').exists():
            prior=json.loads((td/'catalogue.json').read_text())
            G.validate_catalogue(prior)
        (out/'after.json').write_text(json.dumps(prior,indent=1,sort_keys=True))
    rec=json.loads((out/'answer.json').read_text()) if (out/'answer.json').exists() else {}
    print(root.name,mode,case,rec.get('status','process_failure'),rec.get('stats',{}).get('reason',''),rec.get('stats',{}).get('paid_trials',''),len(prior['entries']),round(proc['elapsed_seconds'],3),flush=True)
    return prior

def arm(mode):
    prior=G.empty()
    for job in json.loads((ROOT/'cases/jobs.json').read_text()):
        prior=run_one(job,mode,prior,ROOT/'results')

def diagnostics():
    for cap in (30000,300000):
        for i in ('10','20'):
            job=dict(id=i,input='diagnostic_inputs/'+i+'.json')
            prior=json.loads((ROOT/'diagnostic_inputs'/(i+'_before.json')).read_text())
            for mode in ('global','ordered','obligation'):
                run_one(job,mode,prior,ROOT/('diagnostics_'+str(cap)),cap)

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='diagnostics':
        diagnostics()
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as p:
            list(p.map(arm,MODES))
