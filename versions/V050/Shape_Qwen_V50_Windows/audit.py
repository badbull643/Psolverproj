from controller import *
from verify import verify,oracle
from cases import cases
from time import perf_counter_ns as now
from itertools import product
def audit():
 for t in cases():
  start=now();X,m,p,odd=oracle(t);base=now()-start
  require(len(X)==8 and p<=m,'oracle')
  ctrl=Controller(t,'H')
  checks=0
  for k in range(8):
   for x in {v[:k] for v in X}:
    for j,(why,_) in enumerate(ctrl.options(x)):
     require((why is None)==any(v.startswith(x+str(j)) for v in X),'assignment');checks+=1
  # Independently enumerate disjoint row options for every reachable union.
  seen=set()
  def visit(s,U):
   nonlocal checks
   key=len(s),U
   if key in seen or len(s)==33:return
   seen.add(key)
   from verify import row
   legal={}
   for z in product('01',repeat=5):
    z=''.join(z);I,b=row(t,z)
    if b and U.isdisjoint(I):legal[z]=I
   if not legal:legal={'00000':frozenset()}
   for h in range(5):
    for y in {v[:h] for v in legal}:
     for j,(why,_) in enumerate(ctrl.options(s+y)):
      require((why is None)==any(v.startswith(y+str(j)) for v in legal),'mask');checks+=1
   for z,I in legal.items():visit(s+z,U|I)
  visit(X[0],frozenset())
  methods={}
  for arm in 'HCD':
   # Model-free tie-breaking policies, never model results.
   tick=now();ctrl=Controller(t,arm);s=''
   while len(s)<33:
    opts=ctrl.options(s)
    s+=str(max((i for i,(why,v) in enumerate(opts) if why is None),key=lambda i:opts[i][1]))
   v=verify(t,s);require(v['feasible'] and v['rows_ok'],'invalid symbolic result')
   methods[arm]=(v['weight'],v['bound'],now()-tick)
  print(t['id'],m,p,checks,base,methods)
if __name__=='__main__':audit()
