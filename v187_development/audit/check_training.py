from psolve import mission_engine as E
from train import harvest,ROOT
jobs=[j for j in E.read(ROOT/'cases/jobs.json') if j['cohort']=='regression_exposed']
results=[E.read(ROOT/'training'/j['cohort']/'project'/j['id']/'answer.json') for j in jobs]
cat,report=harvest(jobs,results)
assert cat==E.read(ROOT/'templates.json') and report==E.read(ROOT/'training_summary.json')
print('replayed all origins; exact templates',len(cat))
