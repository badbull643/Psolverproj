"""Conventional explicit test cover, ablations and policy controls."""
from itertools import combinations
from functools import lru_cache
from random import Random
from engine import grammar,options,size,decode
def conflicts(A,limit=4):
 # Each item of a minimal obstruction has a private excluded label.
 edges=[]
 for k in range(2,limit+1):
  for U in combinations(range(16),k):
   v=15
   for i in U:v&=A[i]
   if v:continue
   for j in U:
    v=15
    for i in U:
     if i!=j:v&=A[i]
    if not v:break
   else:edges.append(U)
 return edges
def cover(A,limit=4):
 edges=conflicts(A,limit);G=grammar()
 hit={c:sum(1<<j for j,e in enumerate(edges) if len({(g>>i)&1 for i in e})>1) for c,g in G.items()}
 full=(1<<len(edges))-1
 @lru_cache(None)
 def search(left,k):
  if not left:return ()
  if k==0:return None
  groups={}
  for c,h in hit.items():groups.setdefault(h&left,c)
  best=max(map(int.bit_count,groups))
  if best*k<left.bit_count():return None
  candidates=sorted(groups,key=int.bit_count,reverse=True)
  pivot=left&-left
  keep=[]
  for z in candidates:
   if not z&pivot or any(z&v==z for v in keep):continue
   keep.append(z)
   sub=search(left^z,k-1)
   if sub is not None:return (groups[z],)+sub
  return None
 for k in range(5):
  ans=search(full,k)
  if ans is not None:break
 return ans,search.cache_info().misses,edges,hit,full,search
def room(A):
 ans,n,E,H,F,solve=cover(A)
 if not ans:return dict(total=0,keeps=0,guided=0,gkeeps=0)
 options0,_=options(A,grammar(),[],True)
 good={c for c,m in H.items() if solve(F&~m,len(ans)-1)!=None}
 return dict(total=len(H),keeps=len(good),guided=len(options0),gkeeps=len(good.intersection(options0)))
def policy(A,mode,guided,r=None):
 G=grammar();chosen=[]
 if mode=='greedy':
  E=conflicts(A)
  H={c:sum(1<<j for j,e in enumerate(E) if len({(g>>i)&1 for i in e})>1) for c,g in G.items()}
  left=(1<<len(E))-1
 for step in range(4):
  opts,_=options(A,G,chosen,guided)
  if not opts:break
  if mode=='greedy':
   c=max(opts,key=lambda p:(H[p]&left).bit_count());left&=~H[c]
  elif mode=='random':c=r.choice(opts)
  else:c=min(opts,key=lambda p:(size(p),p))
  chosen.append(c)
 return chosen,decode(A,G,chosen)
def controls(A,seed):
 out={}
 for g in (False,True):
  for method in ['short','greedy','random']:
   r=Random(seed)
   vals=[]
   for _ in range(64 if method=='random' else 1):
    code,D=policy(A,method,g,r)
    vals.append((code,D))
   out[method+('_guided' if g else '')]=vals
 return out
