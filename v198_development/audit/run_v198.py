"""Cold matched primary. Legacy arm sources and V197 learned library unchanged."""
import concurrent.futures,os,sys,shutil,subprocess,signal,time,tempfile
from pathlib import Path
from psolve import mission_engine as E,mission as M
ROOT=Path(__file__).resolve().parents[1]
MODES=('v196','v197','basis','repair','reuse')
def jobs():
    rows=E.read(ROOT/'cases/v198_jobs.json')
    return [(j,m) for j in rows for m in MODES]
def run(j,mode):
    out=ROOT/'results_v198'/j['cohort']/mode/j['id'];out.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory(prefix='v198-') as td:
        td=Path(td);shutil.copytree(ROOT/'psolve',td/'psolve',ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copy2(ROOT/j['input'],td/'problem.json')
        for src,dst in [('control/v187_templates.json','templates.json'),('control/v191_library.json','legacy.json'),('control/v192_library.json','base_library.json'),('v193_library.json','strategy_library.json')]:shutil.copy2(ROOT/src,td/dst)
        module={'v196':'admission_engine','v197':'learning_engine'}.get(mode,'repair_engine')
        cmd=[sys.executable,'-m','psolve.'+module,'problem.json','--catalogue','templates.json','--legacy-library','legacy.json','--library','base_library.json','--strategies','strategy_library.json','--seconds','6','--cap',str(j['cap']),'--out','answer.json']
        if mode=='v196':cmd+=['--mode','shared']
        else:
            shutil.copy2(ROOT/'learned_library.json',td/'learned.json');cmd+=['--learned','learned.json']
            if mode=='basis':cmd+=['--basis']
            if mode=='reuse':
                shutil.copy2(ROOT/'repair_candidates.json',td/'repair_catalogue.json');cmd+=['--repair-catalogue','repair_catalogue.json']
        env=dict(os.environ,PYTHONPATH=str(td),PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(td),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONHASHSEED='0')
        start=time.monotonic();watch=False
        with (out/'stdout.log').open('w') as so,(out/'stderr.log').open('w') as se:
            p=subprocess.Popen(cmd,cwd=td,env=env,stdout=so,stderr=se,start_new_session=True)
            pid,stat,usage=os.wait4(p.pid,os.WNOHANG)
            while not pid:
                if time.monotonic()-start>10:
                    watch=True;os.killpg(p.pid,signal.SIGKILL);pid,stat,usage=os.wait4(p.pid,0);break
                time.sleep(.015);pid,stat,usage=os.wait4(p.pid,os.WNOHANG)
            p.returncode=os.waitstatus_to_exitcode(stat)
        E.dump(out/'process.json',dict(command=cmd,wall=time.monotonic()-start,cpu=usage.ru_utime+usage.ru_stime,rss_kib=usage.ru_maxrss,watchdog=watch,exit=p.returncode))
        if (td/'answer.json').exists():shutil.copy2(td/'answer.json',out/'answer.json')
    r=E.read(out/'answer.json') if (out/'answer.json').exists() else {}
    print(j['cohort'],j['id'],mode,r.get('status','process_failure'),r.get('answer'),round(time.monotonic()-start,3),flush=True)
def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(lambda pair:run(*pair),jobs()))
if __name__=='__main__':main()
