"""Independent references for new authored inputs. Run only post-primary."""
import collections,itertools,math,json,functools
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def mass(l,h,m,r):return (h-r)//m-((l-1-r)//m)
def periodic(l,h,m,f):return sum(mass(l,h,m,r)*f(r) for r in range(m))
def strings(n,k,s):
 d={(None,0):1}
 for i in range(n):
  e=collections.Counter()
  for (p,z),v in d.items():
   for a in range(k):
    if a!=p and z+a<=s:e[a,z+a]+=v
  d=e
 return sum(v for (p,z),v in d.items() if z==s)
def subset(n,dist):
 d={0:0};w=max(dist)
 for i in range(1,n+1):
  e={}
  for mask,z in d.items():
   for a in (0,1):
    if a and any(mask>>(b-1)&1 for b in dist):continue
    q=((mask<<1)|a)&((1<<w)-1);e[q]=max(e.get(q,-1),z+a*(i%6+1))
  d=e
 return max(d.values())
@functools.lru_cache(None)
def perm(mask,last):
 if mask==(1<<10)-1:return 1
 return sum(perm(mask|(1<<i),i) for i in range(10) if not mask>>i&1 and (last<0 or abs(i-last)>=2))
vals=[
 periodic(1,10**12,101,lambda x:(x*x+3*x+2)%101==0),
 periodic(-10**10,10**10,300,lambda x:x%12==5 and (x*x+1)%25==10),
 sum(mass(1,250000,77,x)*mass(1,250000,77,y) for x in range(77) for y in range(77) if (x+y)%7==0 and x*y%11==3),
 next(x for x in range(-10**12,-10**12+17*23) if x%17==4 and x%23==19),
 periodic(-10**8,10**8,17*13,lambda x:((x**3+1)%17)*(x%13==2)),
 5, # +/- sqrt(3), +/- sqrt(5), 1
 9, # non-positive negative square; attained at sqrt(5)
 True, # (x+y)^2 <= 2(x^2+y^2) <= 32 <36
 sum(mass(0,min(1500,(1200-x)//2,1600-3*x),7,(-x)%7) for x in range(1501) if min(1500,(1200-x)//2,1600-3*x)>=0),
 strings(28,3,23),
 subset(35,(2,6)),
 perm(0,-1),
 sum(x*y for x in range(1,71) for y in range(1,x+1) if (x-y)%9==0),
 min(a*a+2*b*b+3*c*c for a,b in itertools.product(range(81),repeat=2) for c in (73-a-b,) if 0<=c<=80),
 math.factorial(6),
 True # x=y=z=17/10: sum=51/10>5, squared norm=867/100<9
]
refs=json.loads((ROOT.parent/'v186_development/cases/references.json').read_text())
for i,v in enumerate(vals,1):
 c='v187_symbolic' if i<=8 else 'v187_breadth';refs.setdefault(c,{})[f'{i:02}']={'answer':v};print(c,i,v)
(ROOT/'cases/references.json').write_text(json.dumps(refs,indent=1,sort_keys=True)+'\n')
