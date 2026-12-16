"""Independent exact references. Execute after primary evaluation."""
from pathlib import Path
from collections import defaultdict
from functools import lru_cache
import math,sympy as sp
from psolve import mission_engine as E
ROOT=Path(__file__).resolve().parents[1];OLD=ROOT.parent/'v188_development'
refs=E.read(OLD/'cases/references.json')
def record(i,v,method):
 c='v189_composition' if i<=8 else 'v189_breadth';refs.setdefault(c,{})[f'{i:02}']=dict(answer=v,exact=True,method=method);print(i,v,method,flush=True)
def nres(a,b,r,m):return max(0,(b-r)//m-(a-1-r)//m)
def pairs(n,a,b,s,p):
 m=a*b;weights=[nres(1,n,r,m) for r in range(m)]
 return sum(weights[x]*weights[y] for x in range(m) for y in range(m) if (x+y)%a==s and x*y%b==p)
record(1,pairs(100000,127,19,0,0)*nres(1,10**6,5,23),'independent residue product and square-root bound')
n=nres(1,10**8,3,11);sy=[y for y in range(-100,101) if y%7==1]
sx=9*n+66*n*(n-1)//2+121*n*(n-1)*(2*n-1)//6
record(2,sx*len(sy)+2*n*sum(sy),'explicit sum of squares on progression and independent y enumeration')
record(3,3,'total weight 18; capacity 7 requires >=3; three groups of weights 1,2,3 attain')
record(4,6,'capacity pigeonhole and feasible allocation for m>=3')
record(5,sum(any(y*y+y==x for y in range(1,x+1)) for x in range(1,51)),'direct nested enumeration')
record(6,sum(nres(-math.isqrt(10**10-3*y*y),math.isqrt(10**10-3*y*y),4,37) for y in range(-40,41) if y!=2),'explicit isqrt interval and residue arithmetic')
record(7,0,'translated coordinate t is multiple of 5; t=0 attains 0; t<=-5 or t>=5 makes -t^4+17t negative')
record(8,pairs(20000,17,5,3,0)*pairs(20000,13,7,2,1),'independent weighted residue pair enumerations')
edges=[(1<<a)|(1<<b)|(1<<c) for a in range(18) for b in range(a+1,18) for c in range(b+1,18) if a+c==2*b]
# Direct cardinality-descending enumeration of all subsets, no solver import.
ans=0
for mask in range(1<<18):
 if mask.bit_count()>ans and all(mask&h!=h for h in edges):ans=mask.bit_count()
record(9,ans,'direct forbidden-triple subset enumeration')
p={(0,0,-1):1}
for i in range(28):
 q=defaultdict(int)
 for (s,k,last),v in p.items():
  for a in range(4):
   if a!=last and s+a<=35 and k+(a==3)<=5:q[s+a,k+(a==3),a]+=v
 p=q
record(10,sum(v for (s,k,last),v in p.items() if s==35 and k==5),'independent previous digit and two counters DP')
@lru_cache(None)
def perm(mask,last):
 if not mask:return 1
 return sum(perm(mask^(1<<i),i) for i in range(12) if mask>>i&1 and (last==-1 or abs(i-last)>=3))
record(11,perm((1<<12)-1,-1),'Held-Karp direct subset DP')
record(12,str(2+sp.sqrt(23)),'monotonicity on active x,y<=1 and spherical upper envelope; attaining (1,1,sqrt23)')
record(13,str(3+3*sp.sqrt(23)),'substitute x=y; one-dimensional upper envelope increasing through y=1; attainment')
record(14,7,'split x<=4 (small disk upper envelope) and x>=4 (large disk upper envelope), both attain 7 at (4,3)')
record(15,sum(sum(x*x%7==2 for x in range(1,m+1))>=5 for m in range(1,21)),'direct nested enumeration')
p={0:0}
for i in range(1,91):
 q={}
 for mask,v in p.items():
  for b in (0,1):
   if b and any(mask>>(k-1)&1 for k in (2,5,7)):continue
   mm=((mask<<1)|b)&127;q[mm]=max(q.get(mm,-1),v+b*(1+i%5))
 p=q
record(16,max(p.values()),'independent seven-position weighted DP')
E.dump(ROOT/'cases/references.json',refs)
