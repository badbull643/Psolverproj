"""Independent reference computations. No Psolver proof program imports."""
import json,collections,math
from pathlib import Path
import sympy as sp
ROOT=Path(__file__).resolve().parents[1]
refs=json.loads((ROOT.parent/'v189_development/cases/references.json').read_text());out={}
def save(k,val,method):out[f'{k:02}']=dict(answer=val,method=method);print(k,val,method,flush=True)
save(1,(1000000000-3)//17+1==58823530 and (1000000000-3)//17+1>50000000,'arithmetic progression count and Boolean evaluation')
n=50000;q=217
r=[(n-a)//q+1 if a else n//q for a in range(q)]
pairs=sum(r[a]*r[b] for a in range(q) for b in range(q) if (a+b)%31==0 and a*b%7==0)
zs=sum(x%11==2 for x in range(-10000,10001))
save(2,pairs*zs,'direct residues modulo 217 and finite quartic interval')
xs=range(4,1000001,29);ys=[x for x in range(-100,101) if x%7==3]
save(3,sum(x*x for x in xs)*len(ys)+len(xs)*sum(y**3 for y in ys),'separate direct sums over arithmetic progression and bounded quartic interval')
def subset(lo,hi,weights,forbid,width):
 d={0:0};mask=(1<<width)-1
 for i in range(lo,hi+1):
  z={}
  for old,val in d.items():
   for b in (0,1):
    if b and forbid(old):continue
    new=((old<<1)|b)&mask;v=val+(weights(i) if b else 0)
    z[new]=max(z.get(new,-1),v)
  d=z
 return max(d.values())
save(4,subset(0,139,lambda i:1+i%7,lambda m:any(m>>(k-1)&1 for k in (1,4,6)),6),'independent sliding-window weighted prefix DP')
save(5,subset(1,66,lambda i:1+i%4,lambda m:bool(m>>3&1) or bool(m>>1&1 and m>>2&1),4),'independent sliding-window DP for pair gap four and triple offsets 0,1,3')
def permutations(n,cycle=False):
 result=0
 for start in range(n):
  if not cycle and start%2:continue
  d={(1<<start,start):1}
  for _ in range(1,n):
   z=collections.defaultdict(int)
   for (m,last),v in d.items():
    for x in range(n):
     if not m>>x&1 and abs(x-last)>=3:z[m|1<<x,x]+=v
   d=z
  result+=sum(v for (m,last),v in d.items() if (abs(last-start)>=3 if cycle else last>=6))
 return result
save(6,permutations(12),'independent fixed-start subset recurrence with endpoint restriction')
save(7,8,'sum inequalities gives (x-3)^2+y^2<=16; witness (3,4)')
x=-4+sp.sqrt(62);y=sp.sqrt(25-x*x)
# Positive multipliers of both convex quadratics at the common boundary
# establish global support via the weighted positive definite identity.
l,u=sp.symbols('l u');mu=sp.solve([2*x*l+2*(x-4)*u-1,2*y*l+4*y*u-1],[l,u]);assert all(sp.simplify(z).is_positive for z in mu.values())
save(8,str(sp.simplify(x+y)),'solve boundary intersection, verify positive convex dual multipliers')
save(9,math.ceil(15/4),'pigeonhole lower bound and explicit grouping 4+4+4+3')
save(10,permutations(10,True),'independent fixed-start subset recurrence with final cycle edge')
refs['v190_fresh']=out
(ROOT/'cases/references.json').write_text(json.dumps(refs,indent=1,sort_keys=True)+'\n')
