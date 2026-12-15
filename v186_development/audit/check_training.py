"""Verify the frozen catalogue can be rebuilt only from checked earlier traces."""
import time,json
from pathlib import Path
from psolve import program_engine as P,mission_engine as E,mission as M
ROOT=Path(__file__).resolve().parents[1]
cat=P.empty();records=[]
for j in E.read(ROOT/'cases/jobs.json'):
 if j['cohort']!='regression_exposed':continue
 r=E.read(ROOT/'training'/j['cohort']/'empty'/j['id']/'answer.json')
 if r.get('verified') and r['chosen']=='program':
  d=M.normalize(E.read(ROOT/j['input']))
  v,paid,_=P.verify(d,r['certificate'],j['cap'],time.monotonic()+30)
  assert E.norm(v)==r['answer']
  cat,stats=P.harvest(cat,r['certificate'],M.digest(d),100000);records.append((j['id'],stats))
assert P.prepare(cat)==E.read(ROOT/'catalogue.json')
print('replayed origins',len(records),'exact catalogue entries',len(cat['entries']))
print(json.dumps(records,indent=1))
