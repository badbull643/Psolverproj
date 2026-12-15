"""Cold isolated comparisons; references absent from solver working directory."""
import concurrent.futures,os,sys,shutil,subprocess,signal,time
from pathlib import Path
from psolve import mission_engine as E
ROOT=Path(__file__).resolve().parents[1]
def run(arg):
 j,mode=arg;out=ROOT/'results'/j['cohort']/mode/j['id'];out.mkdir(parents=True,exist_ok=False)
 import tempfile
 with tempfile.TemporaryDirectory(prefix='v185-primary-') as td:
  td=Path(td);shutil.copytree(ROOT/'psolve',td/'psolve',ignore=shutil.ignore_patterns('__pycache__'))
  shutil.copy2(ROOT/j['input'],td/'problem.json')
  for f in ('policy.json','knowledge.json'):shutil.copy2(ROOT/f,td/f)
  cmd=[sys.executable,'-m','psolve.mission_engine','problem.json','--route',mode,'--seconds','6','--cap',str(j['cap']),'--policy','policy.json','--knowledge','knowledge.json','--out','answer.json']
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
 print(j['cohort'],j['id'],mode,r.get('status','process_failure'),r.get('answer'),r.get('chosen'),round(time.monotonic()-start,3),flush=True)
if __name__=='__main__':
 jobs=E.read(ROOT/'cases/jobs.json');args=[(j,m) for j in jobs for m in j['modes']]
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(run,args))
