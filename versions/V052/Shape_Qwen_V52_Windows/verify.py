"""Independent scalar semantics and direct exhaustive test. Does not import search."""
from itertools import product,combinations
from functools import reduce
import operator
X=list(product([0,1],repeat=4))
def need(ok):
 if not ok:raise ValueError('certificate check failed')
def bv(a,b,k):
 if k=='0':return int(a!=b)
 if k=='1':return min(a,b)
 if k=='2':return max(a,b)
 if k=='3':return int(a>b)
 if k=='4':return int(a<b)
 raise ValueError('bad operator')
def value(x,c):
 if c[0]=='L':return sum(x[int(i)] for i in c[1:])%2
 a,b=map(int,c[:2]);u=x[a] if a==b else bv(x[a],x[b],c[2])
 return u if len(c)==3 else bv(u,x[int(c[3])],c[4])
def language(kind):
 G={}
 def add(c):
  y=tuple(value(x,c) for x in X)
  if y not in G:G[y]=c
 for i in '0123':add(i+i+'0')
 if kind!='raw':
  for i,j in combinations('0123',2):
   for k in ('01234' if kind in ('pair','deep') else '0'):add(i+j+k)
 if kind=='affine':
  for n in (3,4):
   for ids in combinations('0123',n):add('L'+''.join(ids))
 if kind=='deep':
  for c in list(G.values())[4:]:
   for j in '0123':
    if j not in c[:2]:
     for k in '01234':add(c+j+k)
 return {c:y for y,c in G.items()}
def valid(A,g,code):
 buckets={}
 for i,a in enumerate(A):
  label=tuple(g[c][i] for c in code)
  mask=buckets.get(label,15)&a
  if not mask:return False
  buckets[label]=mask
 return True
def direct(A,kind='pair',cap=4):
 g=language(kind);count=0
 for k in range(cap+1):
  for code in combinations(g,k):
   count+=1
   if valid(A,g,code):return code,count
 return None,count
def check(A,kind,code,decoder):
 need(len(A)==16 and all(type(a)==int and 0<a<16 for a in A))
 g=language(kind)
 need(len(set(code))==len(code) and set(code)<=set(g))
 keys=set()
 for i,x in enumerate(X):
  s=''.join(str(g[c][i]) for c in code);keys.add(s)
  y=decoder.get(s)
  need(type(y)==int and 0<=y<4 and (A[i]>>y)&1)
 need(keys==set(decoder))
def source(spec):
 out=[]
 for i,x in enumerate(X):
  if 'edges' in spec:
   reach=[[int(a==b) for a in range(4)] for b in range(4)]
   for (a,b),flag in zip(spec['edges'],x):reach[a][b]=reach[b][a]=flag
   for k,a,b in product(range(4),repeat=3):reach[a][b]|=reach[a][k]&reach[k][b]
   a,b=spec['terminals'];v=1<<reach[a][b]
  elif 'costs' in spec:
   p=[c[0]+sum(c[j+1] for j in range(4) if x[j]) for c in spec['costs']]
   v=sum(2**j for j in range(3) if p[j]<=min(p))
  elif 'weights' in spec:
   a=sum(w for j,w in enumerate(spec['weights']) if x[j])
   b=sum(spec['weights'])-a
   v=sum(2**j for j in range(4) if x[j]==int(a>=b))
  else:v=7-(1<<spec['exclude'][i])
  out.append(v)
 return out
