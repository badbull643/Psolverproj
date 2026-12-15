"""Repeat all V187 arms and compatibility after typed-literal cache
correction. Earlier V185/V186 controls have byte-identical code/inputs
and are retained from the initial unscored run, not re-executed."""
import concurrent.futures,shutil
from run import ROOT,run
from psolve import mission_engine as E
jobs=E.read(ROOT/'cases/jobs.json')
args=[]
for j in jobs:
 for m in j['modes']:
  if m in ('v185','v186'):
   src=ROOT/'superseded/results'/j['cohort']/m/j['id'];dst=ROOT/'results'/j['cohort']/m/j['id']
   shutil.copytree(src,dst)
  else:args.append((j,m))
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(lambda a:run(*a),args))
