"""Postprimary diagnostic: all learned-arm paid-cap failures at 4x cap,
same wall allowance, unchanged frozen source and templates; not primary."""
import concurrent.futures
from psolve import mission_engine as E
from run import ROOT,run
jobs=[]
for j in E.read(ROOT/'cases/jobs.json'):
 p=ROOT/'results'/j['cohort']/'learned'/j['id']/'answer.json'
 if p.exists():
  r=E.read(p)
  if r.get('status')=='unresolved' and r.get('reason')=='paid cap':jobs.append(dict(j,cap=4*j['cap']))
E.dump(ROOT/'budget_jobs.json',jobs)
print('diagnostic jobs',len(jobs),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(lambda j:run(j,'learned','budget_diagnostic'),jobs))
