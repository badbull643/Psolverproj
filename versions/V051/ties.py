"""Enumerate all trajectories compatible with strict controller priority."""
import sys,collections,json
sys.path.insert(0,'kit')
from policy51 import Policy
from verify import verify
from tasks51 import tasks
from cases import cases
from repair51 import repair
from proofcheck import check
report={}
for t in [*tasks(),*cases()]:
 ctrl=Policy(t,'T')
 c=collections.Counter();examples={}
 def visit(s):
  if len(s)==33:
   obj=verify(t,s);r=repair(t,s);check(t,r)
   key=str((obj['weight'],obj['bound'],obj['certificate'],r['complete']))
   c[key]+=1;examples.setdefault(key,s)
   return
  opts=ctrl.options(s)
  best=max(x for why,x in opts if why is None)
  for j,(why,x) in enumerate(opts):
   if why is None and x==best:visit(s+str(j))
 visit('')
 report[t['id']]=dict(counts=c,examples=examples)
 print(t['id'],sum(c.values()),dict(c))
json.dump(report,open('ties.json','w'))
