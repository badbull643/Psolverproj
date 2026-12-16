"""Cold full benchmark: exact V208, elementary scalar foundation, generic literal foundation."""
import concurrent.futures,os,sys,shutil,subprocess,signal,time,tempfile,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; PARENT=ROOT.parent/'v205_development'; V206=ROOT.parent/'v206_development'; V207=ROOT.parent/'v207_development'; V208=ROOT.parent/'v208_development'
MODES=('scalar-core','literal-foundation','v208-baseline')
def load(p):return json.loads(p.read_text())
def dump(p,v):p.write_text(json.dumps(v,indent=1,sort_keys=True,default=str)+'\n')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def jobs():
    old=load(PARENT/'cases/jobs.json')+sum((load(PARENT/f'cases/v{v}_jobs.json') for v in (194,195,196,197,199,200,201,202,203,204,205)),[])
    prior=load(V206/'cases/jobs.json')+load(V207/'cases/jobs.json')+load(V208/'cases/jobs.json')
    return old+prior
def input_path(j):
    return ({'v206_fresh':V206,'v207_fresh':V207,'v208_fresh':V208}.get(j['cohort'],PARENT))/j['input']
def matrix():
    for j in jobs():
        for mode in MODES:yield j,mode
def inventory(mode):return load(ROOT/{'scalar-core':'scalar_inventory.json','literal-foundation':'literal_inventory.json','v208-baseline':'baseline_inventory.json'}[mode])
def source(mode):return {'scalar-core':ROOT/'scalar_source','literal-foundation':ROOT/'literal_source','v208-baseline':V208/'lean_source'}[mode]/'psolve'
def run(j,mode,hashes):
    out=ROOT/'results'/j['cohort']/mode/j['id'];out.mkdir(parents=True,exist_ok=False)
    path=input_path(j)
    with tempfile.TemporaryDirectory(prefix='foundation-') as td:
        td=Path(td);shutil.copy2(path,td/'problem.json')
        shutil.copytree(source(mode),td/'psolve',ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copy2(ROOT/'catalogue.json',td/'acquired.json')
        inv={p.name:digest(p) for p in sorted((td/'psolve').glob('*.py'))}
        assert inv==inventory(mode)
        assert digest(td/'problem.json')==hashes[j['cohort']+'/'+j['id']]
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
        dump(out/'process.json',dict(command=cmd,wall=time.monotonic()-start,cpu=usage.ru_utime+usage.ru_stime,rss_kib=usage.ru_maxrss,watchdog=watch,exit=p.returncode,inventory=inv,data_files=data,acquired_count=len(load(td/'acquired.json')),acquired_hash=digest(td/'acquired.json'),input_sha=digest(td/'problem.json')))
        if (td/'answer.json').exists():shutil.copy2(td/'answer.json',out/'answer.json')
    r=load(out/'answer.json') if (out/'answer.json').exists() else {}
    print(j['cohort'],j['id'],mode,r.get('status','process_failure'),r.get('answer'),round(time.monotonic()-start,3),flush=True)
def main():
    h=load(ROOT/'input_hashes.json');assert len(jobs())==416 and len(h)==416
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(lambda x:run(*x,h),matrix()))
if __name__=='__main__':main()
