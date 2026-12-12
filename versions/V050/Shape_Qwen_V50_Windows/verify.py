"""Independent verification from the original matrix. Zero based bit positions internally."""
from itertools import combinations,product
from functools import lru_cache
def row(t,mask):
 A=[t['A'][j] for j,v in enumerate(mask) if v=='1']
 return frozenset(i for i in range(8) if sum((a>>i)&1 for a in A)%2),sum((t['b']>>j)&1 for j,v in enumerate(mask) if v=='1')%2
def sat(t,x):
 return all(sum(int(x[j]) for j in range(8) if m>>j&1)%2==(t['b']>>i&1) for i,m in enumerate(t['A']))
def verify(t,s):
 if len(s)!=33 or set(s)-{'0','1'}:raise ValueError('bad format')
 x=s[:8];w=x.count('1');valid=sat(t,x)
 used=set();n=0;ok=True;pad=False
 for j in range(8,33,5):
  mask=s[j:j+5]
  if mask=='00000':pad=True;continue
  I,b=row(t,mask)
  if pad or not b or not I or I&used:ok=False
  used.update(I);n+=1
 return dict(feasible=valid,weight=w,rows_ok=ok,bound=n if ok else None,certificate=valid and ok and n==w)
def oracle(t):
 X=[''.join(x) for x in product('01',repeat=8) if sat(t,x)]
 rows=[row(t,''.join(m)) for m in product('01',repeat=5)]
 odd=[a for a,b in rows if b]
 @lru_cache(None)
 def best(used):
  return max([0]+[1+best(used|a) for a in odd if used.isdisjoint(a)])
 return X,min(x.count('1') for x in X),best(frozenset()),odd
