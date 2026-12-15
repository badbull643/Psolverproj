"""Cold statement-only and formal regression runs. No reference available
to the child. Inputs copied exactly, temporary empty runtime/cache per case.
Raw process metrics, outputs, proof objects, stdout/stderr retained.
"""
import sys,os,json,time,subprocess,tempfile,shutil,concurrent.futures,resource
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def run(job):
 cohort,case,mode,budget,path=job;out=ROOT/'results'/cohort/case/mode;out.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(prefix='v177-audit-') as td:
  td=Path(td);shutil.copytree(ROOT/'psolve',td/'psolve',ignore=shutil.ignore_patterns('__pycache__'))
  target=td/('problem'+path.suffix);shutil.copy2(path,target)
  env=dict(os.environ,PYTHONPATH=str(td),PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(td),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
  cmd=[sys.executable,'-m','psolve.run',str(target),'--mode',mode,'--budget',str(budget),'--seed','17701','--out',str(out/'answer.json'),'--library',str(out/'library.json')]
  start=time.monotonic();p=subprocess.Popen(cmd,cwd=td,env=env,stdout=(out/'stdout.log').open('w'),stderr=(out/'stderr.log').open('w'),start_new_session=True)
  status='returned'
  try:
   pid,stat,usage=os.wait4(p.pid,os.WNOHANG)
   while not pid:
    if time.monotonic()-start>budget+6:
     import signal
     os.killpg(p.pid,signal.SIGKILL);status='external_timeout';pid,stat,usage=os.wait4(p.pid,0);break
    time.sleep(.02);pid,stat,usage=os.wait4(p.pid,os.WNOHANG)
   rc=os.waitstatus_to_exitcode(stat);p.returncode=rc
  except Exception as e:raise
  rec=dict(cohort=cohort,case=case,mode=mode,budget=budget,input_filename=path.name,elapsed=time.monotonic()-start,cpu_user=usage.ru_utime,cpu_system=usage.ru_stime,max_rss_kib=usage.ru_maxrss,exit_code=rc,status=status,command=cmd)
  (out/'process.json').write_text(json.dumps(rec,indent=1))
  try:r=json.loads((out/'answer.json').read_text())
  except Exception:r={}
 return cohort,case,mode,r.get('interpretation'),r.get('evidence_status'),r.get('answer'),round(rec['elapsed'],3)
def main():
 jobs=[]
 for cohort in ('controlled','prose'):
  for p in sorted((ROOT/'cases'/cohort).glob('*.txt')):
   for mode in ('full','search'):jobs.append((cohort,p.stem,mode,10,p))
 for group in ('exposed','fresh'):
  for p in sorted((ROOT/'cases'/'archived'/group).glob('*.txt')):jobs.append(('original_'+group,p.stem,'full',6,p))
  for p in sorted((ROOT/'cases'/'archived'/group).glob('*.py')):jobs.append(('formal_'+group,p.stem,'full',6,p))
 # Alternate full/search and interleave cohort sizes; deterministic job list.
 (ROOT/'jobs.json').write_text(json.dumps([[a,b,c,d,str(p.relative_to(ROOT))] for a,b,c,d,p in jobs],indent=1))
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
  for re in pool.map(run,jobs):print(re,flush=True)
if __name__=='__main__':main()
