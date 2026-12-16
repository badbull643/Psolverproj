"""V203 cold physical ablation matched and mined wrapper controls."""
import concurrent.futures,os,sys,shutil,subprocess,signal,time,tempfile
from pathlib import Path
from psolve import mission_engine as E
ROOT=Path(__file__).resolve().parents[1]
def jobs():
    inherited=E.read(ROOT/'cases/jobs.json')+sum((E.read(ROOT/f'cases/v{v}_jobs.json') for v in (194,195,196,197,199,200,201,202)),[])
    fresh=E.read(ROOT/'cases/v203_jobs.json');out=[]
    focus={('v191_fresh','09'),('v201_fresh','10')} | {('v202_fresh',f'{i:02d}') for i in range(1,9)}
    for j in inherited+fresh:
        out.extend((j,m) for m in ('ordered','construct'))
        if (j['cohort'],j['id']) in focus or j['cohort']=='v203_fresh':
            out.extend((j,m) for m in ('no-recursion','mined-only'))
    return out
def run(j,mode):
    out=ROOT/'results_v203'/j['cohort']/mode/j['id'];out.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory(prefix='v203-') as td:
        td=Path(td);shutil.copytree(ROOT/'psolve',td/'psolve',ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copy2(ROOT/j['input'],td/'problem.json')
        for src,dst in [('control/v187_templates.json','templates.json'),('control/v191_library.json','legacy.json'),('control/v192_library.json','base_library.json'),('v193_library.json','strategy_library.json')]:
            shutil.copy2(ROOT/src,td/dst)
        removed=mode!='ordered'
        files=['support_engine.py','support_program.py']+(['ordered_engine.py','ordered_polynomial.py'] if removed else [])
        for file in files:
            (td/'psolve'/file).unlink();assert not (td/'psolve'/file).exists()
        module='ordered_engine' if mode=='ordered' else 'recursive_engine'
        cmd=[sys.executable,'-m','psolve.'+module,'problem.json','--catalogue','templates.json','--legacy-library','legacy.json','--library','base_library.json','--strategies','strategy_library.json','--seconds',str(j.get('seconds',6)),'--cap',str(j['cap']),'--out','answer.json']
        shutil.copy2(ROOT/'learned_library.json',td/'learned.json');cmd+=['--learned','learned.json']
        if removed:cmd+=['--mode',mode]
        if mode=='mined-only':
            shutil.copy2(ROOT/'square_library.json',td/'square.json');cmd+=['--square-library','square.json']
        env=dict(os.environ,PYTHONPATH=str(td),PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(td),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONHASHSEED='0')
        start=time.monotonic();watch=False
        with (out/'stdout.log').open('w') as so,(out/'stderr.log').open('w') as se:
            p=subprocess.Popen(cmd,cwd=td,env=env,stdout=so,stderr=se,start_new_session=True)
            pid,stat,usage=os.wait4(p.pid,os.WNOHANG)
            while not pid:
                if time.monotonic()-start>j.get('watchdog',10):
                    watch=True;os.killpg(p.pid,signal.SIGKILL);pid,stat,usage=os.wait4(p.pid,0);break
                time.sleep(.015);pid,stat,usage=os.wait4(p.pid,os.WNOHANG)
            p.returncode=os.waitstatus_to_exitcode(stat)
        E.dump(out/'process.json',dict(command=cmd,wall=time.monotonic()-start,cpu=usage.ru_utime+usage.ru_stime,rss_kib=usage.ru_maxrss,watchdog=watch,exit=p.returncode,v201_support_files_removed=True,v202_ordered_files_removed=removed,square_library_present=mode=='mined-only'))
        if (td/'answer.json').exists():shutil.copy2(td/'answer.json',out/'answer.json')
    r=E.read(out/'answer.json') if (out/'answer.json').exists() else {}
    print(j['cohort'],j['id'],mode,r.get('status','process_failure'),r.get('answer'),round(time.monotonic()-start,3),flush=True)
def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(lambda pair:run(*pair),jobs()))
if __name__=='__main__':main()
