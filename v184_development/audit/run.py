"""Cold independent interface research runs. Frozen V184 open growth runner."""
import concurrent.futures,json,os,shutil,signal,subprocess,sys,tempfile,time
from pathlib import Path
from psolve import open_growth as I
ROOT=Path(__file__).resolve().parents[1]
CAP=30000;BUDGET=6;COST=5;WORKERS=4
def run(job,mode):
    out=ROOT/'results'/job['cohort']/mode/job['id'];out.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory(prefix='v184-') as td:
        td=Path(td)
        shutil.copytree(ROOT/'psolve',td/'psolve',ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copy2(ROOT/job['input'],td/'problem.json')
        env=dict(os.environ,PYTHONPATH=str(td),PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(td),
                 OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
        cmd=[sys.executable,'-m','psolve.run','problem.json','--grammar-mode',mode,'--budget',str(BUDGET),
             '--grammar-trials',str(CAP),'--grammar-cost',str(COST),'--out','answer.json']
        if mode.endswith('transfer'):
            shutil.copy2(ROOT/'knowledge.json',td/'knowledge.json');cmd+=['--grammar-library','knowledge.json']
        start=time.monotonic()
        with (out/'stdout.log').open('w') as so,(out/'stderr.log').open('w') as se:
            p=subprocess.Popen(cmd,cwd=td,env=env,stdout=so,stderr=se,start_new_session=True)
            pid,stat,usage=os.wait4(p.pid,os.WNOHANG);watchdog=False
            while not pid:
                if time.monotonic()-start>12:
                    watchdog=True;os.killpg(p.pid,signal.SIGKILL);pid,stat,usage=os.wait4(p.pid,0);break
                time.sleep(.015);pid,stat,usage=os.wait4(p.pid,os.WNOHANG)
            p.returncode=os.waitstatus_to_exitcode(stat)
        proc=dict(case=job['id'],cohort=job['cohort'],mode=mode,elapsed_seconds=time.monotonic()-start,
                  cpu_user=usage.ru_utime,cpu_system=usage.ru_stime,max_rss_kib=usage.ru_maxrss,
                  exit_code=p.returncode,watchdog=watchdog,command=cmd)
        (out/'process.json').write_text(json.dumps(proc,indent=1))
        for f in ('answer.json','answer.txt'):
            if (td/f).exists():shutil.copy2(td/f,out/f)
    r=json.loads((out/'answer.json').read_text()) if (out/'answer.json').exists() else {}
    print(job['cohort'],mode,job['id'],r.get('status','process_failure'),r.get('paid'),r.get('reason',''),round(proc['elapsed_seconds'],3),flush=True)
if __name__=='__main__':
    jobs=json.loads((ROOT/'cases/jobs.json').read_text())
    with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as p:
        list(p.map(lambda j:run(*j),[(job,mode) for job in jobs for mode in I.MODES]))
