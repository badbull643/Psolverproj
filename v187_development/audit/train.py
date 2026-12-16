"""Train only on publicly exposed earlier questions, no answer data."""
import concurrent.futures,time
from psolve import mission_engine as E,mission as M,lazy_engine as P,program_kernel as K
from run import ROOT,run
def harvest(jobs,results):
 cat={};origins={};records=[]
 for j,r in zip(jobs,results):
  rec=dict(id=j['id'],status=r.get('status'),paid=r.get('total_paid',0),verified=r.get('verified',False),new=0)
  if r.get('verified') and r.get('chosen')=='lazy':
   d=M.normalize(E.read(ROOT/j['input']));v,p=P.verify(d,r['certificate'],j['cap'],time.monotonic()+30);assert E.norm(v)==r['answer'];rec['audit_paid']=p
   for name,template in r['certificate']['templates'].items():
    assert K.digest(template)==name
    if name not in cat:rec['new']+=1
    cat[name]=template;origins.setdefault(name,[]).append(j['id'])
  records.append(rec)
 return cat,dict(records=records,origins=origins,templates=len(cat))
def main():
 jobs=[j for j in E.read(ROOT/'cases/jobs.json') if j['cohort']=='regression_exposed']
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(lambda j:run(j,'project','training'),jobs))
 cat,report=harvest(jobs,results);E.dump(ROOT/'templates.json',cat);E.dump(ROOT/'training_summary.json',report)
 print('templates',len(cat),flush=True)
if __name__=='__main__':main()
