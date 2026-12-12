"""Exploratory. Which of the 512 stress systems can benefit from tie selection?"""
from pathlib import Path
import sys,json,collections
sys.path.insert(0,'kit')
from repair51 import symbolic
from policy51 import Policy
from verify import verify,sat
from tasks51 import draw
from offline import assess
def analyse(t):
 p=Policy(t,'T')
 def explore(s,n):
  if len(s)==n:
   yield s
   return
  opts=p.options(s)
  best=max(x for w,x in opts if not w)
  for i,(w,x) in enumerate(opts):
   if not w and x==best:yield from explore(s+str(i),n)
 # After 8 digits the score depends solely on mask bits. Take a Cartesian product.
 X=list(explore('',8));assert all(sat(t,x) for x in X)
 masks=[y[8:] for y in explore(X[0],33)]
 cx=collections.Counter(x.count('1') for x in X)
 cm=collections.Counter()
 for m in masks:
  v=verify(t,X[0]+m);assert v['rows_ok'];cm[v['bound']]+=1
 wins=sum(cx[w]*cm[w] for w in cx)
 return dict(task=t['id'],weight=cx,bound=cm,win=wins,total=len(X)*len(masks),
             example_assignments={w:next(x for x in X if x.count('1')==w) for w in cx},
             example_masks={b:next(m for m in masks if verify(t,X[0]+m)['bound']==b) for b in cm})
rows=[analyse(t) for t in draw(510073,512,'Z')]
print('All succeed / mixed / all fail',sum(r['win']==r['total'] for r in rows),sum(0<r['win']<r['total'] for r in rows),sum(not r['win'] for r in rows))
print('Variable cost / variable lower bound',*[sum(len(r[k])>1 for r in rows) for k in ['weight','bound']])
print('Total drafts',sum(r['total'] for r in rows))
for r in rows:
 if r['win']!=r['total']:print(r['task'],r['weight'],r['bound'],r['win'],r['total'])
Path('sensitivity.json').write_text(json.dumps(rows,sort_keys=True))
