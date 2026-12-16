"""No oracle/reference loading. Independent replay before promotion."""
import concurrent.futures,time
from pathlib import Path
from psolve import program_engine as P,mission_engine as E,mission as M
from run import run,ROOT
def main():
 jobs=[j for j in E.read(ROOT/'cases/jobs.json') if j['cohort']=='regression_exposed']
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
  results=list(pool.map(lambda j:run(j,'empty','training'),jobs))
 cat=P.empty();records=[]
 for j,r in zip(jobs,results):
  rec=dict(id=j['id'],status=r.get('status','process_failure'),paid=r.get('total_paid',0),verified=r.get('verified',False))
  if r.get('verified') and r['chosen']=='program':
   d=M.normalize(E.read(ROOT/j['input']))
   v,paid,_=P.verify(d,r['certificate'],j['cap'],time.monotonic()+30)
   assert E.norm(v)==r['answer'];rec['external_replay_paid']=paid
   cat,rec['harvest']=P.harvest(cat,r['certificate'],M.digest(d),100000)
  records.append(rec)
 E.dump(ROOT/'catalogue.json',P.prepare(cat));E.dump(ROOT/'training_summary.json',dict(records=records,entries=len(cat['entries'])))
 print('catalogue entries',len(cat['entries']),flush=True)
if __name__=='__main__':main()
