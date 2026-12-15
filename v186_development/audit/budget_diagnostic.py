"""Post-primary diagnostic, not preregistered performance evidence.
Every learned-arm paid-cap failure receives 4x nominal paid budget,
same 6s wall ceiling, unchanged source and catalogue. No case selection
from reference answers."""
import concurrent.futures
from psolve import mission_engine as E
from run import ROOT,run
jobs=[]
for j in E.read(ROOT/'cases/jobs.json'):
 p=ROOT/'results'/j['cohort']/'learned'/j['id']/'answer.json'
 if not p.exists():continue
 r=E.read(p)
 if r.get('status')=='unresolved' and r.get('reason')=='paid cap':
  jobs.append(dict(j,cap=4*j['cap']))
E.dump(ROOT/'budget_jobs.json',jobs)
print('diagnostic jobs',len(jobs),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(lambda j:run(j,'learned','budget_diagnostic'),jobs))
