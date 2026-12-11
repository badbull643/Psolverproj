"""Exploratory analytic counterexample after the frozen n<=6 diagnostic."""
import itertools as it, functools, json
from pathlib import Path
n=8
A=frozenset([(0,1),(1,2),(2,3),(0,3),(4,5),(4,6),(4,7)]) # C4 + star
B=frozenset([(0,1),(0,2),(1,2),(0,3),(4,5),(5,6),(6,7)]) # triangle with pendant + path

def sig(g):
 d=[sum(v in e for e in g) for v in range(n)];seen=set();sizes=[]
 for i in range(n):
  if i in seen:continue
  comp={i};todo=[i];seen.add(i)
  while todo:
   v=todo.pop()
   for e in g:
    if v in e:
     w=e[0] if e[1]==v else e[1]
     if w not in seen:seen.add(w);comp.add(w);todo.append(w)
  sizes.append(len(comp))
 return (sorted(d),sorted(sizes))
@functools.lru_cache(None)
def reachable(g):
 if max(sum(i in e for e in g) for i in range(n))<=1:return True
 for a in range(n):
  nbr=[b for b in range(n) if tuple(sorted((a,b))) in g]
  for b,c in it.combinations(nbr,2):
   if (b,c) not in g and reachable((g-{tuple(sorted((a,b))),tuple(sorted((a,c)))})|{(b,c)}):return True
 return False
assert sig(A)==sig(B) and not reachable(A) and reachable(B)
out={'same_signature':sig(A),'unreachable_edges':sorted(A),'reachable_edges':sorted(B),'search_cache':str(reachable.cache_info())}
Path(__file__).with_name('extended_collision.json').write_text(json.dumps(out,indent=2));print(out)
