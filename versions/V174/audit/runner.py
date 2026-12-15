"""Frozen audit harness, no problem-specific logic and no references."""
import os,sys,json,time,subprocess,signal,concurrent.futures
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; WS=ROOT.parent
CASES=ROOT/'cases'; OUT=ROOT/'results'
SEED=17401
def write(p,z):
    p.write_text(json.dumps(z,indent=1,sort_keys=True,default=str)+'\n')
def execute(args,cwd,d,limit,extra=None):
    d.mkdir(parents=True,exist_ok=False)
    env=dict(os.environ,PYTHONHASHSEED=str(SEED),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
    if extra:env.update(extra)
    t=time.monotonic()
    with open(d/'stdout.log','w') as o,open(d/'stderr.log','w') as e:
        ru=None
        try:
            p=subprocess.Popen(args,cwd=cwd,env=env,stdout=o,stderr=e,start_new_session=True)
            status='returned'
            while True:
                pid,raw,ru0=os.wait4(p.pid,os.WNOHANG)
                if pid:
                    ru=ru0;code=os.waitstatus_to_exitcode(raw);p.returncode=code;break
                if time.monotonic()-t>=limit:
                    os.killpg(p.pid,signal.SIGKILL);_,raw,ru=os.wait4(p.pid,0);code=os.waitstatus_to_exitcode(raw);p.returncode=code;status='external_timeout';break
                time.sleep(.05)
        except Exception as ex:code=None;status='launch_error';e.write(repr(ex))
    # Kill any leftover descendants, not other process groups.
    try:os.killpg(p.pid,signal.SIGKILL)
    except (ProcessLookupError,UnboundLocalError):pass
    z=dict(status=status,exit_code=code,seconds=time.monotonic()-t,limit=limit,command=args)
    if ru is not None:z.update(cpu_user=ru.ru_utime,cpu_system=ru.ru_stime,max_rss_kib=ru.ru_maxrss)
    write(d/'process.json',z);return z
def general(case,arm):
    d=OUT/case/arm; path=CASES/(case+'.py')
    return execute([sys.executable,'-m','psolve.run',str(path),'--budget','6','--seed',str(SEED),'--out',str(d/'answer.json'),'--library',str(d/'library.json')],WS/arm.lower(),d,12)
def native(case):
    d=OUT/case/'native'
    return execute([sys.executable,str(ROOT/'audit/native.py'),str(CASES/(case+'.py')),str(d/'native.json')],WS/'v173',d,30,{'PYTHONPATH':str(WS/'v173')+':'+str(WS/'v173/tests')})
def main():
    cases=json.loads((CASES/'index.json').read_text()); ids=[c['id'] for c in cases];assert len(ids)==len(set(ids))==48
    jobs=[(case,arm) for case in ids for arm in ('V171','V172','V173','native')]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        futures={ex.submit(native,case) if arm=='native' else ex.submit(general,case,arm):(case,arm) for case,arm in jobs}
        for f in concurrent.futures.as_completed(futures):
            case,arm=futures[f]
            try:z=f.result();print(case,arm,z['status'],z['exit_code'],round(z['seconds'],2),flush=True)
            except Exception as err:print(case,arm,'HARNESS_ERROR',repr(err),flush=True)
if __name__=='__main__':main()
