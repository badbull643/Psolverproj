"""Primary simultaneous strategy deletion, full V204 control, acquisition controls."""
import concurrent.futures,os,sys,shutil,subprocess,signal,time,tempfile,hashlib,json
from pathlib import Path
from psolve import mission_engine as E
from delete_dispatch import delete
ROOT=Path(__file__).resolve().parents[1]
def jobs():
    inherited=E.read(ROOT/'cases/jobs.json')+sum((E.read(ROOT/f'cases/v{v}_jobs.json') for v in (194,195,196,197,199,200,201,202,203,204)),[])
    fresh=E.read(ROOT/'cases/v205_jobs.json');out=[]
    focus={('v202_fresh',f'{i:02d}') for i in (3,6,7,8)} | {('v203_fresh',f'{i:02d}') for i in range(1,13)} | {('v204_fresh',f'{i:02d}') for i in range(1,13)}
    for j in inherited+fresh:
        out.extend((j,m) for m in ('v204','learned'))
        if (j['cohort'],j['id']) in focus or j['cohort']=='v205_fresh':
            out.extend((j,m) for m in ('primitive-only','empty'))
    return out
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(j,mode):
    out=ROOT/'results_v205'/j['cohort']/mode/j['id'];out.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory(prefix='v205-') as td:
        td=Path(td);shutil.copy2(ROOT/j['input'],td/'problem.json')
        if mode=='v204':
            shutil.copytree(ROOT/'psolve',td/'psolve',ignore=shutil.ignore_patterns('__pycache__'));deleted=delete(td/'psolve')
            for n in ('lean_engine.py','learned_dispatch.py'):(td/'psolve'/n).unlink()
            for src,dst in [('control/v187_templates.json','templates.json'),('control/v191_library.json','legacy.json'),('control/v192_library.json','base_library.json'),('v193_library.json','strategy_library.json'),('learned_library.json','learned.json'),('capabilities_v204.json','capabilities.json')]:
                shutil.copy2(ROOT/src,td/dst)
            cmd=[sys.executable,'-m','psolve.dispatch_engine','problem.json','--catalogue','templates.json','--legacy-library','legacy.json','--library','base_library.json','--strategies','strategy_library.json','--learned','learned.json','--capabilities','capabilities.json','--mode','declarative']
            library_count=None;library_hash=None
        else:
            shutil.copytree(ROOT/'lean_source'/'psolve',td/'psolve',ignore=shutil.ignore_patterns('__pycache__'))
            # Completely absent on disk, not merely disabled: prior
            # capability definitions, source training data and specialist code.
            rows=E.read(ROOT/'acquired_capabilities_v205.json')
            if mode=='primitive-only':rows=[r for r in rows if r['primitive_only']]
            if mode=='empty':rows=[]
            E.dump(td/'acquired.json',rows);library_count=len(rows);library_hash=hashfile(td/'acquired.json')
            deleted=[];cmd=[sys.executable,'-m','psolve.lean_engine','problem.json','--library','acquired.json','--mode',mode]
        cmd+=['--seconds',str(j.get('seconds',6)),'--cap',str(j['cap']),'--out','answer.json']
        inventory={p.name:hashfile(p) for p in sorted((td/'psolve').glob('*.py'))}
        if mode!='v204':assert inventory==E.read(ROOT/'lean_image_manifest.json')
        data=sorted(p.name for p in td.iterdir() if p.is_file())
        if mode!='v204':assert data==['acquired.json','problem.json']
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
        E.dump(out/'process.json',dict(command=cmd,wall=time.monotonic()-start,cpu=usage.ru_utime+usage.ru_stime,rss_kib=usage.ru_maxrss,watchdog=watch,exit=p.returncode,inventory=inventory,data_files=data,deleted=deleted,acquired_count=library_count,acquired_hash=library_hash))
        if (td/'answer.json').exists():shutil.copy2(td/'answer.json',out/'answer.json')
    r=E.read(out/'answer.json') if (out/'answer.json').exists() else {}
    print(j['cohort'],j['id'],mode,r.get('status','process_failure'),r.get('answer'),round(time.monotonic()-start,3),flush=True)
def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(lambda pair:run(*pair),jobs()))
if __name__=='__main__':main()
