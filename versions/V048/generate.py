from random import Random
from itertools import combinations
import json
r=Random(480012)
with open('tasks.jsonl','w') as o:
 for k in ('path','threshold','lookup','tree'):
  for i in range(40):
   n=6+i%3
   w=[1 if i%2==0 else r.randint(1,5) for _ in range(n)]
   P=r.sample(range(n),n)
   if k=='path':
    E=r.sample(list(combinations(range(5),2)),n)
    def f(x):
     S={0}
     for _ in range(4):
      for j,(a,b) in enumerate(E):
       if x>>j&1 and S.intersection((a,b)):S.update((a,b))
     return 4 in S
   if k=='threshold':
    A=[r.randrange(1,8) for _ in P];t=r.randint(sum(A)//3,2*sum(A)//3)
    def f(x):return sum(a for j,a in enumerate(A) if x>>j&1)>=t
   if k=='lookup':
    def f(x):
     a=(x>>P[0]&1)+2*(x>>P[1]&1)
     return (x>>P[2+a]&1)^sum(x>>j&1 for j in P[6:])%2
   if k=='tree':
    def tree(V,d):
     if not d:return r.randrange(2)
     j=r.choice(V);W=[v for v in V if v!=j]
     return (j,tree(W,d-1),tree(W,d-1))
    a=tree(P,4+i%2)
    def f(x):
     b=a
     while type(b)==tuple:b=b[1+(x>>b[0]&1)]
     return b
   print(json.dumps(dict(id=k+str(i),w=w,f=''.join(str(int(f(x))) for x in range(1<<n)))),file=o)
