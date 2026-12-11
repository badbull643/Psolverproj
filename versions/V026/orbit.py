import json,itertools as it,math,time,resource
from fractions import Fraction as Q
def run(M,p,q,k):
 A=list(it.combinations_with_replacement(range(len(p)),k))
 def lift(x):return [math.prod(x[i] for i in a) for a in A]
 B={};states=[];peak=0;elims=0
 def reduce(z):
  nonlocal peak,elims
  for i,u in B.items():
   if z[i]:
    a,b=u[i],z[i];z=[a*x-b*y for x,y in zip(z,u)];g=math.gcd(*z)
    if g>1:z=[x//g for x in z]
    elims+=1
  peak=max(peak,max(x.bit_length() for x in z))
  return z
 todo=[p];goal=lift(q);num=0
 for x in todo:
  num+=1;v=reduce(lift(x))
  if not any(v):continue
  i=next(i for i,a in enumerate(v) if a);B[i]=v;states.append(x)
  goal=reduce(goal)
  if not any(goal):break
  for m in M:todo.append([sum(a*b for a,b in zip(row,x)) for row in m])
 proof=[]
 if any(goal):
  j=next(i for i,a in enumerate(goal) if a);z={j:Q(1)}
  for i,u in reversed(B.items()):
   c=-sum(u[l]*v for l,v in z.items())/u[i]
   if c:z[i]=c
  proof=[[A[i],str(v)] for i,v in z.items()]
  assert sum(lift(q)[i]*v for i,v in z.items()) and all(not sum(u[i]*v for i,v in z.items()) for u in B.values())
 return dict(states=states,proof=proof,processed=num,generated=len(todo),bits=peak,elim=elims,entries=len(B)*len(A))
C=json.load(open('inputs.json'));out={}
for name,*d in C:
 t=time.perf_counter();log=[]
 for k in range(1,5):
  log.append(run(*d,k))
  if log[-1]['proof']:break
 out[name]=[log,time.perf_counter()-t]
 print(name,len(log),bool(log[-1]['proof']),len(log[-1]['states']),out[name][1],flush=True)
json.dump(out,open('orbit.json','w'));print('KiB',resource.getrusage(0).ru_maxrss)
