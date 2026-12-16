"""Learn only from earlier, exposed literal problems; no reference answers."""
import json,time,tempfile,os,shutil
from pathlib import Path
from psolve import mission as M,mission_engine as E,construct_unified as C,open_growth as O,growth as G
ROOT=Path(__file__).resolve().parents[1]
def write(p,v):E.dump(p,v)
def main():
 cat=E.read(ROOT/'prior_knowledge.json');O.validate_catalogue(cat);obs=[];total=0;wall=0
 out=ROOT/'training/results';out.mkdir(parents=True,exist_ok=False)
 for j in E.read(ROOT/'training/jobs.json'):
  d=M.normalize(E.read(ROOT/j['input']));folder=out/j['id'];folder.mkdir()
  before=G.digest(cat);rs=[];added=[];promotion=0
  for route in E.CAPABILITIES[d['kind']]:
   with tempfile.TemporaryDirectory(prefix='v185-train-') as td:
    td=Path(td);shutil.copytree(ROOT/'psolve',td/'psolve',ignore=shutil.ignore_patterns('__pycache__'))
    old=Path.cwd()
    try:
     os.chdir(td);r=E.invoke(d,route,3,30000 if d['kind']=='construct' else 150000,cat)
    finally:os.chdir(old)
    shutil.copytree(td/'psolve/_plans',folder/(route+'-generated-plans'))
   write(folder/(route+'.json'),r);rs.append(r)
   obs.append(dict(route=route,features=E.features(d),verified=int(r.get('verified',False)),elapsed=r['wall']))
   total+=r.get('total_paid',0);wall+=r['wall']
  if d['kind']=='construct':
   successes=[r for r in rs if r['status']=='certified_construction']
   if successes:
    r=min(successes,key=lambda q:q['paid']);cat,added,promotion=C.promote(d,r,cat,30000,3);total+=promotion
  write(folder/'catalogue.json',cat);write(folder/'transition.json',dict(before=before,after=G.digest(cat),added=added,promotion_paid=promotion))
  print(j['id'],[(r['route'],r['status'],r.get('total_paid')) for r in rs],len(added),len(cat['entries']),flush=True)
 write(ROOT/'knowledge.json',cat);write(ROOT/'policy.json',dict(kind='v185_observed_capability_returns',capabilities=E.OBJECTS,observations=obs))
 write(ROOT/'training/summary.json',dict(tasks=len(obs)//2,observations=len(obs),known_paid=total,worker_wall=wall,definitions=len(cat['entries']),catalogue_digest=G.digest(cat)))
if __name__=='__main__':main()
