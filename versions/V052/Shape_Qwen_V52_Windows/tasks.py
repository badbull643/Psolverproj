"""Only the 16-entry table reaches the search. x0 is the left digit."""
from random import Random
from itertools import combinations,product
STATES=tuple(product((0,1),repeat=4))
GROUPS=('network','choice','vote','exclude')
def make(group,r):
 if group=='network':
  return dict(edges=r.sample(list(combinations(range(4),2)),4),terminals=r.sample(range(4),2))
 if group=='choice':return dict(costs=[[r.randint(-2,2) for _ in range(5)] for _ in range(3)])
 if group=='vote':return dict(weights=[r.randint(1,6) for _ in range(4)])
 return dict(exclude=[r.randrange(3) for _ in STATES])
def table(spec):
 def one(i,x):
  if 'edges' in spec:
   a,b=spec['terminals'];seen={a}
   for _ in range(3):
    for (u,v),on in zip(spec['edges'],x):
     if on and (u in seen or v in seen):seen.update((u,v))
   return 1<<int(b in seen)
  if 'costs' in spec:
   prices=[sum(j*k for j,k in zip((1,)+x,row)) for row in spec['costs']]
   return sum(1<<a for a,c in enumerate(prices) if c==min(prices))
  if 'weights' in spec:
   vote=int(sum((2*j-1)*k for j,k in zip(x,spec['weights']))>=0)
   return sum(1<<a for a,j in enumerate(x) if j==vote)
  return 7^(1<<spec['exclude'][i])
 return tuple(one(i,x) for i,x in enumerate(STATES))
def draw(seed):
 r=Random(seed)
 for group in GROUPS:
  for j in range(32):
   s=make(group,r)
   yield dict(id=group+str(j+1).zfill(2),family=group,spec=s,answers=list(table(s)))
