"""V199 cold-worker protocol: exact unchanged V196/V197 controls and bounded case-only ablation."""
import concurrent.futures,os,sys,shutil,subprocess,signal,time,tempfile
from pathlib import Path
from psolve import mission_engine as E
ROOT=Path(__file__).resolve().parents[1]
def jobs():
    old=E.read(ROOT/'cases/jobs.json')+E.read(ROOT/'cases/v194_jobs.json')+E.read(ROOT/'cases/v195_jobs.json')+E.read(ROOT/'cases/v196_jobs.json')
    out=[]
    for j in old+E.read(ROOT/'cases/v197_jobs.json')+E.read(ROOT/'cases/v199_jobs.json'):
        out.extend((j,m) for m in ('supplied','learned','partition'))
        if j['cohort']=='v199_fresh' or (j['cohort'],j['id']) in {('v194_fresh','12'),('v195_fresh','09'),('v196_fresh','08'),('v197_fresh','07')}:out.append((j,'cases-only'))
    return out
def run(j,mode):
    out=ROOT/'results_v199'/j['cohort']/mode/j['id'];out.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory(prefix='v199-') as td:
        td=Path(td);shutil.copytree(ROOT/'psolve',td/'psolve',ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copy2(ROOT/j['input'],td/'problem.json')
        for src,dst in [('control/v187_templates.json','templates.json'),('control/v191_library.json','legacy.json'),('control/v192_library.json','base_library.json'),('v193_library.json','strategy_library.json')]:
            shutil.copy2(ROOT/src,td/dst)
        module='admission_engine' if mode=='supplied' else 'learning_engine' if mode=='learned' else 'partition_engine'
        cmd=[sys.executable,'-m','psolve.'+module,'problem.json','--catalogue','templates.json','--legacy-library','legacy.json','--library','base_library.json','--strategies','strategy_library.json','--seconds','6','--cap',str(j['cap']),'--out','answer.json']
        if mode=='supplied':cmd+=['--mode','shared']
        else:
            shutil.copy2(ROOT/'learned_library.json',td/'learned.json');cmd+=['--learned','learned.json']
        if mode=='cases-only':cmd+=['--cases-only']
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
