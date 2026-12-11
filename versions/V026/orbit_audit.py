from sympy import ZZ
from sympy.polys.matrices import DomainMatrix as DM
from fractions import Fraction
import itertools as it,math,json,time
from collections import Counter
start=time.perf_counter();res=json.load(open('orbit.json'));stats={};checked=0
for name,M,p,q in json.load(open('inputs.json')):
 log,t=res[name];s=stats.setdefault(name[0] if name[0].isupper() else 'dev',Counter())
 s['seconds']+=t;s['d'+str(len(log))]+=bool(log[-1]['proof'])
 for k,d in enumerate(log,1):
  X=d['states'];allowed={tuple(p)};nexts=[]
  for x in X:
   assert tuple(x) in allowed
   for m in M:
    y=tuple(sum(a*b for a,b in zip(row,x)) for row in m);allowed.add(y);nexts.append(y)
  assert X[0]==p
  A=list(it.combinations_with_replacement(range(len(p)),k))
  def lift(x):return [math.prod(x[j] for j in a) for a in A]
  w=d['proof']
  if w:
   def ev(x):return sum(Fraction(v)*math.prod(x[j] for j in a) for a,v in w)
   assert ev(q) and all(ev(x)==0 for x in X) and k==len(log)
  else:assert k< len(log) or k==4
  V=DM.from_list([lift(x) for x in X+(nexts if w else [q])],ZZ)
  assert V.rank()==len(X)
  checked+=1
  for f in ['generated','processed','elim']:s[f]+=d[f]
  for f in ['entries','bits']:s[f]=max(s[f],d[f])
print(stats,checked,'seconds',time.perf_counter()-start)
