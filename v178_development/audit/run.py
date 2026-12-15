"""Each arm is sequential. Fresh subprocess per problem, only past catalogue and current formal contract."""
import concurrent.futures,json,os,shutil,signal,subprocess,sys,tempfile,time
from pathlib import Path
from psolve import growth as G
ROOT=Path(__file__).resolve().parents[1]
def run(mode):
    prior=G.empty()
    for job in json.loads((ROOT/'cases/jobs.json').read_text()):
        case=job['id'];out=ROOT/'results'/mode/case;out.mkdir(parents=True,exist_ok=True)
        (out/'before.json').write_text(json.dumps(prior,indent=1,sort_keys=True))
        with tempfile.TemporaryDirectory(prefix='v178-') as t:
            td=Path(t);shutil.copytree(ROOT/'psolve',td/'psolve',ignore=shutil.ignore_patterns('__pycache__'))
            shutil.copy2(ROOT/job['input'],td/'problem.json');shutil.copy2(out/'before.json',td/'catalogue.json')
            env=dict(os.environ,PYTHONPATH=str(td),PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(td),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
            cmd=[sys.executable,'-m','psolve.run','problem.json','--grammar-mode',mode,'--budget','6','--grammar-trials','30000','--grammar-cost','5','--grammar-library','catalogue.json','--out','answer.json']
            start=time.monotonic()
            with (out/'stdout.log').open('w') as so,(out/'stderr.log').open('w') as se:
                p=subprocess.Popen(cmd,cwd=td,env=env,stdout=so,stderr=se,start_new_session=True)
                pid,stat,usage=os.wait4(p.pid,os.WNOHANG);watchdog=False
                while not pid:
                    if time.monotonic()-start>12:
                        watchdog=True;os.killpg(p.pid,signal.SIGKILL);pid,stat,usage=os.wait4(p.pid,0);break
                    time.sleep(.015);pid,stat,usage=os.wait4(p.pid,os.WNOHANG)
                p.returncode=os.waitstatus_to_exitcode(stat)
            proc=dict(case=case,mode=mode,elapsed_seconds=time.monotonic()-start,cpu_user=usage.ru_utime,cpu_system=usage.ru_stime,max_rss_kib=usage.ru_maxrss,exit_code=p.returncode,watchdog=watchdog,command=cmd)
            (out/'process.json').write_text(json.dumps(proc,indent=1))
            for f in ('answer.json','answer.txt'):
                if (td/f).exists():shutil.copy2(td/f,out/f)
            prior=json.loads((td/'catalogue.json').read_text())
            (out/'after.json').write_text(json.dumps(prior,indent=1,sort_keys=True))
        rec=json.loads((out/'answer.json').read_text()) if (out/'answer.json').exists() else {}
        print(mode,case,rec.get('status','process_failure'),rec.get('stats',{}).get('reason',''),len(prior['entries']),round(proc['elapsed_seconds'],3),flush=True)
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as p:list(p.map(run,('fixed','name','grow','cut')))
