"""Post-primary independent references for the 16 new literal queries.
Does not import any solver module or read solver outputs."""
import itertools,math,json,collections
from fractions import Fraction
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
r={}
def put(i,a,method):r[f'{i:02}']=dict(answer=a,method=method,exact=True)
put(1,sum(x*x%13==4 for x in range(-150,221)),'integer enumeration')
put(2,min(x for x in range(40,1001) if x%17==5 and x%19==9),'integer enumeration')
put(3,sum(a+b+c==4 and a*a+b*b+c*c<=30 for a,b,c in itertools.product(range(-3,6),repeat=3)),'triple enumeration')
put(4,sum(x*y for x in range(1,15) for y in range(1,x+1)),'nested integer enumeration')
states={'':1}
for _ in range(22):
 nxt=collections.Counter()
 for suffix,c in states.items():
  for b in ('0','1'):
   s=suffix+b
   if not(s.endswith('00') or s.endswith('111')):nxt[s[-2:]]+=c
 states=nxt
put(5,sum(states.values()),'independent suffix recurrence')
put(6,sum(all(1<=w.count(a)<=3 for a in range(3)) for w in itertools.product(range(3),repeat=7)),'explicit function enumeration')
put(7,sum(all(abs(a-b)>=3 for a,b in zip(w,w[1:])) for w in itertools.permutations(range(1,8))),'permutation enumeration')
put(8,max(sum(x*x for x in c) for k in range(17) for c in itertools.combinations(range(1,17),k) if sum(c)<=36),'explicit subset enumeration')
put(9,sum(sum(c)==29 for c in itertools.combinations(range(1,15),4)),'combination enumeration')
put(10,max(mask.bit_count() for mask in range(1<<18) if not(mask&(mask<<2) or mask&(mask<<5))),'independent bitmask subset enumeration')
put(11,sum(all(w[i]!=w[(i+1)%9] for i in range(9)) for w in itertools.product(range(3),repeat=9)),'cycle coloring enumeration')
edges=[(i,j) for i in range(16) for j in range(i+1,16) if abs(i//4-j//4)+abs(i%4-j%4)==1]
put(12,max(m.bit_count() for m in range(1<<16) if all(not(m>>i&1 and m>>j&1) for i,j in edges)),'independent cell subset enumeration')
put(13,str(sum(Fraction(1,x) for x in range(1,9))),'exact rational sum')
put(14,any(x*x==3*x+1 for x in range(2,21)),'integer enumeration')
put(15,False,'rational counterexample x=0')
put(16,2,'complete square (x²-3)²+2, equality at ±sqrt(3) within interval')
old=json.loads((ROOT.parent/'v178/regression/references.json').read_text())
out={'regression_exposed':old['exposed'],'regression_fresh':old['fresh'],'new_evaluate':r}
(ROOT/'cases/references.json').write_text(json.dumps(out,indent=1,sort_keys=True)+'\n')
print(json.dumps(r,indent=1));print('S6 independent multinomial',sum(math.factorial(25)//(math.factorial(a)*math.factorial(b)*math.factorial(c)) for a,b,c in itertools.product(range(10),repeat=3) if a+b+c==25))
