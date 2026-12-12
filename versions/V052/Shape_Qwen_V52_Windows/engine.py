"""Construct fixed finite observations from total answer relations. No model or answer key."""
from itertools import combinations
from functools import lru_cache,reduce
from operator import and_
from collections import Counter
FULL=(1<<16)-1
OPS=('xor','and','or','andnot','revandnot')
def require(test,why='invalid'):
 if not test:raise ValueError(why)
def check_input(A):
 require(len(A)==16 and all(type(a)==int and 0<a<16 for a in A),'need 16 nonempty subsets of four answers')
def merge(x,y,k):
 return (x^y,x&y,x|y,x&~y,y&~x)[k]
def grammar(kind='pair'):
 require(kind in ('raw','xor2','affine','pair','deep'))
 raw={str(i)*2+'0':sum(((v>>(3-i))&1)<<v for v in range(16)) for i in range(4)}
 if kind=='raw':return raw
 G=raw.copy()
 for i,j in combinations(range(4),2):
  for k in range(5 if kind in ('pair','deep') else 1):
   G[f'{i}{j}{k}']=merge(raw[f'{i}{i}0'],raw[f'{j}{j}0'],k)
 if kind=='affine':
  for n in (3,4):
   for I in combinations(range(4),n):
    G['L'+''.join(map(str,I))]=reduce(int.__xor__,(raw[f'{i}{i}0'] for i in I))
 if kind=='deep':
  seen=set(G.values())
  for code,x in list(G.items())[4:]:
   for j,y in raw.items():
    if j[0] in code[:2]:continue
    for k in range(5):
     z=merge(x,y,k)
     if z not in seen:G[code+j[0]+str(k)]=z;seen.add(z)
 return G
def expr(c):
 if c.startswith('L'):return '('+' XOR '.join('x'+i for i in c[1:])+')'
 def form(a,b,k):return '('+(a+' XOR '+b,a+' AND '+b,a+' OR '+b,a+' AND NOT '+b,b+' AND NOT '+a)[int(k)]+')'
 if c[0]==c[1]:return 'x'+c[0]
 s=form('x'+c[0],'x'+c[1],c[2])
 return s if len(c)==3 else form(s,'x'+c[3],c[4])
def size(c):return len(c)-1 if c.startswith('L') else 3 if len(c)==5 else 1+int(c[0]!=c[1])
def costs(code):
 return dict(signals=len(code),uses=sum(map(size,code)),distinct=len({i for c in code for i in (c[1:] if c.startswith('L') else c[:2]+c[3:4])}),gates=sum(size(c)-1 for c in code))
def bits(b):
 while b:
  v=b&-b;yield v.bit_length()-1;b-=v
def common(A,cell):return reduce(and_,(A[i] for i in bits(cell)),15)
def conflict(A,cell):
 require(not common(A,cell))
 for i in list(bits(cell)):
  smaller=cell^(1<<i)
  if not common(A,smaller):cell=smaller
 return cell
def splits(g,c):return 0<(g&c)<c
def frontier(A,chosen):
 cells=[FULL]
 for g in chosen:cells=[x for b in cells for x in (b&~g,b&g) if x]
 return tuple(sorted(b for b in cells if not common(A,b)))
def decode(A,G,code):
 groups={}
 for i,a in enumerate(A):
  s=''.join(str((G[c]>>i)&1) for c in code)
  groups[s]=groups.get(s,15)&a
 if not all(groups.values()):return None
 return {s:(x&-x).bit_length()-1 for s,x in groups.items()}
def exact(A,kind='pair',cap=None):
 """Threshold recursion on a minimal obstruction. Omit already certified fibres."""
 check_input(A);G=grammar(kind);stats=Counter()
 if cap is None:cap=2 if kind=='deep' else 4
 @lru_cache(None)
 def terminal(cell):return bool(common(A,cell))
 @lru_cache(None)
 def branching(cell):
  d=conflict(A,cell)
  return d,tuple((c,g) for c,g in G.items() if splits(g,d))
 @lru_cache(None)
 def visit(cells,k):
  stats['nodes']+=1
  if not cells:return ()
  if not k:return None
  d,options=branching(cells[0])
  seen=set()
  for c,g in options:
   stats['tries']+=1
   sub=[]
   for b in cells:
    for z in (b&~g,b&g):
     if z and not terminal(z):sub.append(z)
    if k==1 and sub:break
   if k==1 and sub:continue
   key=tuple(sorted(sub))
   if key in seen:continue
   seen.add(key)
   tail=visit(key,k-1)
   if tail is not None:return (c,)+tail
  return None
 start=frontier(A,[])
 for k in range(cap+1):
  ans=visit(start,k)
  if ans is not None:break
 stats.update(pool=len(G),conflicts=branching.cache_info().misses,cell_checks=terminal.cache_info().misses)
 return ans,dict(stats)
def options(A,G,chosen,guided):
 cells=frontier(A,[G[c] for c in chosen])
 if not cells:return [],0
 d=conflict(A,cells[0]) if guided else 0
 possible=[c for c,g in G.items() if c not in chosen and (not d or splits(g,d))]
 require(possible,'empty action set')
 return possible,d
def explain(A,code,kind='pair'):
 check_input(A);G=grammar(kind)
 require(len(set(code))==len(code) and all(c in G for c in code))
 D=decode(A,G,code);require(D is not None,'insufficient')
 chosen=[];steps=[]
 for c in code:
  before=frontier(A,chosen)
  group=next((b for b in before if splits(G[c],conflict(A,b))),None)
  steps.append(dict(code=c,operation=expr(c),split=[format(i,'04b') for i in bits(conflict(A,group))] if group else []))
  chosen.append(G[c])
 return dict(steps=steps,decoder=D,cost=costs(code))
