"""Independent references, separate from solver implementation.
Execute only after primary experiment. Formula, direct DP, brute force.
"""
from pathlib import Path
from collections import defaultdict
from functools import lru_cache
from math import ceil
import sympy as sp
from psolve import mission_engine as E
ROOT=Path(__file__).resolve().parents[1];OLD=ROOT.parent/'v187_development'
refs=E.read(OLD/'cases/references.json')
def record(i,value,method):
 c='v188_representation' if i<=8 else 'v188_breadth'
 refs.setdefault(c,{})[f'{i:02}']=dict(answer=value,exact=True,method=method)
 print(i,value,method,flush=True)
def count_res(lo,hi,r,m):
 return max(0,(hi-r)//m-(lo-1-r)//m)
r=next(r for r in range(117) if r%13==4 and r%9==2);lo=-1234567;hi=10**9;x=lo+(r-lo)%117;n=count_res(lo,hi,r,117);q=117
s1=n*(n-1)//2;s2=n*(n-1)*(2*n-1)//6;s3=s1*s1
record(1,n*x**3+3*x*x*q*s1+3*x*q*q*s2+q**3*s3-4*(n*x+q*s1)+9*n,'explicit sum of powers on progression')
record(2,sum(count_res(-10**9,min(10**9,(123456-y)//2),r,17) for y in range(-20,21) for r in range(17) if (r*y+3)%17==4),'residue enumeration per y')
record(3,sum(count_res(max(1,2*y),min(10**9,(120000002+2*y)//3),r,11) for y in range(-500,501) for r in range(11) if (r+2*y)%11==7),'residue enumeration and explicit linear bounds')
record(4,min(7*(lo+(r-lo)%152)-4*y for y in range(1,81) for lo in [max(-10**10,-12345-2*y)] for r in range(152) if r%19==3 and (r-y)%8==1),'enumerate y and residues; first feasible x')
record(5,sum(count_res(1,min(10**8,(10000007-z)//y),(7-y*z)%23,23) for y in range(1,16) for z in range(1,16)),'direct outer double sum')
p={(0,0,-1):1}
for i in range(36):
 q=defaultdict(int)
 for (s,k,l),v in p.items():
  for a in range(4):
   if a!=l and s+a<=42 and k+(a==3)<=8:q[s+a,k+(a==3),a]+=v
 p=q
record(6,sum(v for (s,k,l),v in p.items() if s==42 and k==8),'independent digit/previous/count DP')
p={(0,-1,-1):1}
for i in range(23):
 q=defaultdict(int)
 for (s,a,b),v in p.items():
  for x in range(3):
   if x!=a and s+(1+i%2)*x<=30:q[s+(1+i%2)*x,b,x]+=v
 p=q
record(7,sum(v for (s,a,b),v in p.items() if s==30),'two-position weighted digit DP')
@lru_cache(None)
def perm(mask,last):
 if mask==0:return 1
 return sum(perm(mask^(1<<i),i) for i in range(11) if mask>>i&1 and (last==-100 or abs(i-last)>=3))
record(8,perm((1<<11)-1,-100),'Held-Karp recurrence')
p={0:0}
for i in range(1,56):
 q={}
 for mask,v in p.items():
  for b in (0,1):
   if b and any(mask>>(k-1)&1 for k in (2,5,9)):continue
   mm=((mask<<1)|b)&511;q[mm]=max(q.get(mm,-1),v+b*(1+i%7))
 p=q
record(9,max(p.values()),'nine-position weighted DP')
p={0:0}
for i in range(30):
 q={}
 for mask,v in p.items():
  for b in (0,1):
   if b and (mask&3==3 or mask&8):continue
   mm=((mask<<1)|b)&15;q[mm]=max(q.get(mm,-1),v+b*(1+i%5))
 p=q
record(10,max(p.values()),'four-position weighted DP')
p={(0,0,0):1}
for i in range(34):
 q=defaultdict(int)
 for (k,s,b),v in p.items():
  q[k,s,0]+=v
  if not b and k<11 and s+(i%3==0)<=4:q[k+1,s+(i%3==0),1]+=v
 p=q
record(11,sum(v for (k,s,b),v in p.items() if k==11 and s==4),'cardinality and selected residue DP')
record(12,str(sp.simplify(7+4*sp.sqrt(sp.Rational(164,23)))),'inverse quadratic form support, explicit rational norm')
record(13,str(sp.simplify(-5*sp.sqrt(sp.Rational(47,8)))),'inverse block quadratic form support')
record(14,str(1+2*sp.sqrt(6)),'x+sqrt(25-x^2) increasing through x<=1; attainment at x=1')
record(15,3,'pigeonhole lower bound and 5,5,2 assignment witness')
record(16,sum(x*x+y*y<=40000 and (x*y)%13==0 and (x-y)%5==0 for x in range(-300,301) for y in range(-300,301)),'direct enumeration')
E.dump(ROOT/'cases/references.json',refs)
