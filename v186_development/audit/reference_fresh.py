"""Independent closed-form/DP/exhaustion references; not imported by engine."""
import collections,itertools,math,json
from fractions import Fraction
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def seq(n,k,allowed,weight=None,target=None):
 # Transfer matrix / ordinary recurrence. Carry only last symbol and sum.
 d={(None,0):(1,0)}
 for i in range(n):
  out=collections.defaultdict(lambda:[0,0])
  for (p,s),(num,total) in d.items():
   for a in range(k):
    if p is not None and not allowed(p,a):continue
    q=(a,s+a if target is not None else 0);e=out[q];e[0]+=num;e[1]+=total+num*(weight(a) if weight else 0)
  d=out
 return sum((total if weight else num) for (p,s),(num,total) in d.items() if target is None or s==target)
def bits(n,dist,weight=None):
 w=max(dist);d={0:0 if weight else 1}
 for i in range(n):
  out={}
  for mask,v in d.items():
   for a in (0,1):
    if a and any(mask>>(j-1)&1 for j in dist):continue
    key=((mask<<1)|a)&((1<<w)-1)
    x=v+(weight(i) if a else 0) if weight else v
    out[key]=max(out.get(key,-1),x) if weight else out.get(key,0)+x
  d=out
 return max(d.values()) if weight else sum(d.values())
def subset_sum(n,k,total):
 d={(0,0):1}
 for i in range(1,n+1):
  out=dict(d)
  for (a,b),v in d.items():
   if a<k and b+i<=total:out[a+1,b+i]=out.get((a+1,b+i),0)+v
  d=out
 return d.get((k,total),0)
vals=[
 seq(45,3,lambda a,b:abs(a-b)==1),
 bits(40,(1,3)),
 seq(24,3,lambda a,b:a!=b,lambda a:a*a),
 bits(38,(1,4),lambda i:i%7+1),
 seq(16,3,lambda a,b:a!=b,target=16),
 math.factorial(30)//(math.factorial(8)*math.factorial(10)*math.factorial(12)),
 6**12, # 5 pairs with a zero, plus (1,1)
 3**15,
 6*3**13, # each ordered distinct-colour rung has 3 allowed successors
 bits(28,(3,7),lambda i:(i+1)%5+1),
 sum(x*y for x in range(1,36) for y in range(1,x+1) if (x+y)%4==1),
 str(sum((Fraction(x+1,x*x+1) for x in range(1,16)),Fraction(0))),
 sum(x*x+2*y*y==162 and (x-y)%3==1 for x in range(-70,71) for y in range(-70,71)),
 sum(all((a+b)%3!=0 for a,b in zip(p,p[1:])) for p in itertools.permutations(range(7))),
 math.factorial(5),
 min((a-b)**2+(c-d)**2+a*a+d*d for a,b,c,d in itertools.product(range(14),repeat=4) if a+b+c+d==25),
 subset_sum(24,11,130),
 4, # squared real expression nonnegative; sqrt(7) in the interval
 4, # (x^2-1)(x^2-4)
 2000000//37+(2000000+1)//37 # residues 0 and -1
]
refs=json.loads((ROOT.parent/'v185_development/cases/references.json').read_text())
for i,v in enumerate(vals,1):
 c='fresh_transfer' if i<=10 else 'fresh_breadth'
 refs.setdefault(c,{})[f'{i:02}']={'answer':v}
 print(c,i,v)
(ROOT/'cases/references.json').write_text(json.dumps(refs,indent=1,sort_keys=True)+'\n')
