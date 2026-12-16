"""Cold, isolated paired solves; original parent never on worker import path."""
import concurrent.futures,os,sys,shutil,subprocess,signal,time,tempfile,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];PARENT=ROOT.parent/'v205_development'
def load(p):return json.loads(p.read_text())
def dump(p,v):p.write_text(json.dumps(v,indent=1,sort_keys=True,default=str)+'\n')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def jobs():
    old=load(PARENT/'cases/jobs.json')+sum((load(PARENT/f'cases/v{v}_jobs.json') for v in (194,195,196,197,199,200,201,202,203,204,205)),[])
    fresh=load(ROOT/'cases/jobs.json')
    return [dict(j,partition='exposed') for j in old]+[dict(j,partition='fresh') for j in fresh]
def matrix():
    for j in jobs():
        for mode in ('v205','v206'):yield j,mode
        if j['partition']=='fresh' or (j['cohort'],j['id']) in {('v192_fresh','03'),('regression_exposed','N2'),('fresh_breadth','12'),('v205_fresh','11')}:
            yield j,'v206-old-library';yield j,'v206-leaves'
def library(mode):
    if mode in ('v205','v206-old-library'):return load(ROOT/'acquired_capabilities_v205.json')
    r=load(ROOT/'combined_v206.json')
    return [x for x in r if x['primitive_only']] if mode=='v206-leaves' else r
def run(j,mode):
    out=ROOT/'results'/j['cohort']/mode/j['id'];out.mkdir(parents=True,exist_ok=False)
    source=(PARENT if mode=='v205' else ROOT)/'lean_source'/'psolve'
    path=(ROOT if j['partition']=='fresh' else PARENT)/j['input']
    with tempfile.TemporaryDirectory(prefix='v206-') as td:
        td=Path(td);shutil.copy2(path,td/'problem.json')
        shutil.copytree(source,td/'psolve',ignore=shutil.ignore_patterns('__pycache__'))
        rows=library(mode);dump(td/'acquired.json',rows)
        inv={p.name:digest(p) for p in sorted((td/'psolve').glob('*.py'))}
        assert inv==load(ROOT/('inventory_v205.json' if mode=='v205' else 'inventory_v206.json'))
        data=sorted(p.name for p in td.iterdir() if p.is_file());assert data==['acquired.json','problem.json']
        cmd=[sys.executable,'-m','psolve.lean_engine','problem.json','--library','acquired.json','--out','answer.json','--cap',str(j['cap']),'--seconds',str(j.get('seconds',6))]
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
        dump(out/'process.json',dict(command=cmd,wall=time.monotonic()-start,cpu=usage.ru_utime+usage.ru_stime,rss_kib=usage.ru_maxrss,watchdog=watch,exit=p.returncode,inventory=inv,data_files=data,acquired_count=len(rows),acquired_hash=digest(td/'acquired.json'),input_sha=digest(td/'problem.json')))
        if (td/'answer.json').exists():shutil.copy2(td/'answer.json',out/'answer.json')
    r=load(out/'answer.json') if (out/'answer.json').exists() else {}
    print(j['cohort'],j['id'],mode,r.get('status','process_failure'),r.get('answer'),round(time.monotonic()-start,3),flush=True)
def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(lambda x:run(*x),matrix()))
if __name__=='__main__':main()
