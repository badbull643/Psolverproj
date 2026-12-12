"""Exploratory model-free saturation check, post pilot task audit."""
import sys,json,random,collections
sys.path.insert(0,'kit')
from controller import Controller,require
from verify import verify,oracle
from time import perf_counter_ns as now
r=random.Random(500073);results=[];counts=collections.Counter()
for i in range(256):
 A=[];span={0}
 while len(A)<5:
  m=r.randrange(1,256)
  if m in span:continue
  span|={x^m for x in span};A.append(m)
 t=dict(id='S'+str(i),A=A,b=r.randrange(1,32))
 start=now();X,m,p,_=oracle(t);rec=dict(task=t,optimum=m,ceiling=p,oracle_ns=now()-start)
 counts['possible']+=m==p
 for arm in 'HCD':
  start=now();ctrl=Controller(t,arm);s=''
  while len(s)<33:
   opts=ctrl.options(s)
   s+=str(max((i for i,(why,v) in enumerate(opts) if why is None),key=lambda i:opts[i][1]))
  obj=verify(t,s);require(obj['feasible'] and obj['rows_ok'],'incorrect')
  rec[arm]=dict(**obj,code=s,ns=now()-start)
  counts[arm+' optimal']+=obj['weight']==m
  counts[arm+' certificate']+=obj['certificate']
 results.append(rec)
print(counts)
print('ns',sum(x['oracle_ns'] for x in results),*[sum(x[a]['ns'] for x in results) for a in 'HCD'])
json.dump(results,open('stress.json','w'))
