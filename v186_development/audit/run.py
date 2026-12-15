"""Process-isolated, cold comparisons; no references in solver directories."""
import concurrent.futures, os, sys, shutil, subprocess, signal, time, tempfile, json
from pathlib import Path
from psolve import mission_engine as E
ROOT=Path(__file__).resolve().parents[1]
def run(j,mode,phase='results'):
 out=ROOT/phase/j['cohort']/mode/j['id'];out.mkdir(parents=True,exist_ok=False)
 with tempfile.TemporaryDirectory(prefix='v186-'+phase+'-') as td:
  td=Path(td);shutil.copytree(ROOT/'psolve',td/'psolve',ignore=shutil.ignore_patterns('__pycache__'))
  shutil.copy2(ROOT/j['input'],td/'problem.json')
  if mode=='v185':
   for f in ('policy.json','knowledge.json'):shutil.copy2(ROOT/'control'/f,td/f)
   cmd=[sys.executable,'-m','psolve.mission_engine','problem.json','--route','integrated','--policy','policy.json','--knowledge','knowledge.json']
  else:
   cmd=[sys.executable,'-m','psolve.program_engine','problem.json']
   if mode=='learned':
    shutil.copy2(ROOT/'catalogue.json',td/'catalogue.json');cmd+=['--catalogue','catalogue.json']
  cmd+=['--seconds','6','--cap',str(j['cap']),'--out','answer.json']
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
 print(phase,j['cohort'],j['id'],mode,r.get('status','process_failure'),r.get('answer'),r.get('chosen'),round(time.monotonic()-start,3),flush=True)
 return r
def primary():
 jobs=E.read(ROOT/'cases/jobs.json')
 # Interleave arms, preserve order; identical process settings.
 args=[(j,m) for j in jobs for m in j['modes']]
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(lambda a:run(*a),args))
if __name__=='__main__':primary()
