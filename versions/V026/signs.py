import json,time,itertools as it,math
from sympy import Matrix
from collections import Counter
def subgroups(n):
 D={frozenset([0]):[]}
 for v in range(1,2**n):
  for h,b in list(D.items()):
   if v not in h:D.setdefault(h|{x^v for x in h},b+[v])
 return D
def rank(rows):
 piv={}
 for x in rows:
  v=list(x)
  for j,u in piv.items():
   if v[j]:
    a,b=u[j],v[j];v=[a*s-b*t for s,t in zip(v,u)];g=math.gcd(*v)
    if g:v=[s//g for s in v]
  if any(v):piv[next(i for i,t in enumerate(v) if t)]=v
 return piv
def solve(n,h,b):
 X=range(2**n);sign=lambda a,x:(-1)**((a&x).bit_count())
 P={x:min((a.bit_count() for a in X if sign(a,x)<0 and all(sign(a,v)==1 for v in b)),default=0) for x in X}
 F={};G={}
 for k in range(1,n+1):
  E=[[sign(a,x) for a in X if a.bit_count()<=k] for x in X]
  rows=[[s-t for s,t in zip(E[x],E[x^v])] for v in b for x in X]
  for d,U,Q in [(F,rows,[[s-t for s,t in zip(e,E[0])] for e in E]),(G,[E[v] for v in h],E)]:
   B=list(rank(U).values())
   for x in X:
    if x not in d and len(rank(B+[Q[x]]))>len(B):d[x]=k
 assert all(F.get(x,0)==P[x] and G.get(x,0)==(P[x]+1)//2 and (P[x]==0)==(x in h) for x in X)
 return [n,b,list(P.values()),F,G]
start=time.perf_counter();out=[solve(n,h,b) for n in range(1,5) for h,b in subgroups(n).items()]
print(len(out),Counter(x for _,_,z,_,_ in out for x in z),time.perf_counter()-start)
json.dump(out,open('signs.json','w'))
def bfs(m,p,q):
 states=[tuple(p)];seen=set(states)
 for x in states:
  for A in m:
   z=tuple(sum(i*j for i,j in zip(row,x)) for row in A)
   if z not in seen:seen.add(z);states.append(z)
 assert tuple(q) not in seen
 return len(seen)
for name,*args in json.load(open('inputs.json'))[13:]:
 t=time.perf_counter();num=bfs(*args);print(name,num,time.perf_counter()-t)
