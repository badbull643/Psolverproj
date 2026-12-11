import itertools as it, time,json,statistics
from fractions import Fraction as Q
from sympy import symbols,Poly
from sympy.polys.numberfields import galois_group
def setup(r):
 n=8 if r==2 else 4
 def unit(i,v=1):return tuple(v*int(i==j) for j in range(n))
 def mul(x,y):
  out=[0]*n
  for i,a in enumerate(x):
   if a:
    for j,b in enumerate(y):
     if b:
      h=i%4+j%4;l=i//4+j//4
      out[h%4+4*(l%2)]+=a*b*r**(h//4)*(-1)**(l//2)
  return tuple(out)
 i=5 if r==2 else 3
 return unit(0),[unit(1),unit(i),unit(1,-1),unit(i,-1)],mul
def check(r,perm,close):
 one,R,mul=setup(r);basis={};accepted=[];count=0
 work=[(one,one,())]+[(x,R[perm[j]],(j,)) for j,x in enumerate(R)]
 for x,y,name in work:
  a=list(x);b=list(y);rel={name:1};count+=1
  for j,(u,v,w) in basis.items():
   if a[j]:
    c=a[j];a=[i-c*k for i,k in zip(a,u)];b=[i-c*k for i,k in zip(b,v)]
    for k,t in w.items():rel[k]=rel.get(k,0)-c*t
  if not any(a):
   if any(b):return False,count,[[k,str(t)] for k,t in rel.items() if t]
   continue
  j=next(i for i,t in enumerate(a) if t);c=Q(1,a[j])
  basis[j]=([c*t for t in a],[c*t for t in b],{k:c*t for k,t in rel.items()})
  accepted.append(name)
  if close:
   for k,z in enumerate(R):work.append((mul(x,z),mul(y,R[perm[k]]),name+(k,)))
 return True,count,accepted
out={}
for r in [2,-1]:
 for mode in ['linear','closure','sympy']:
  times=[]
  for rep in range(3):
   t=time.perf_counter()
   if mode=='sympy':
    X=symbols('X');res=int(galois_group(Poly(X**4-r,X))[0].order())
   else:
    res={''.join(map(str,p)):check(r,p,mode=='closure') for p in it.product(range(4),repeat=4) if len(set(p))==4}
   times.append(time.perf_counter()-t)
  out[str(r)+mode]=[res,times]
  print(r,mode,res if mode=='sympy' else (sum(t[0] for t in res.values()),sum(t[1] for t in res.values())),statistics.median(times)*1000)
json.dump(out,open('roots.json','w'))
