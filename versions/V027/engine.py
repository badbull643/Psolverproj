from collections import Counter
from math import gcd
import itertools as it
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def mul(a,b):return [x*y for x,y in zip(a,b)]
def sparse(A):return [[[(i,x) for i,x in enumerate(r) if x] for r in m] for m in A]
def apply(m,x):return [sum(a*x[i] for i,a in r) for r in m]
def trans(A):return sparse([list(zip(*a)) for a in A])
def independent(B,v,S):
 z=list(v)
 for j,u in B.items():
  if z[j]:
   a,b=u[j],z[j];z=[a*x-b*y for x,y in zip(z,u)]
   d=gcd(*z)
   if d>1:z=[x//d for x in z]
   S['elim']+=1
 for i,x in enumerate(z):
  if x:
   B[i]=z;S['pivot_bits']=max(S['pivot_bits'],max(t.bit_length() for t in z));return True
 return False
def evaltree(e,F,M):
 if e[0]=='f':return F[e[1]]
 if e[0]=='a':return apply(M[e[1]],evaltree(e[2],F,M))
 return mul(evaltree(e[1],F,M),evaltree(e[2],F,M))
def solve(data,guide):
 g,F,A=data;n=len(g);F=[[1]*n]+F;M=sparse(A);S=Counter();V=[];E=[];B={};layers=[];T=None
 def finish(e=None):
  if e is not None:
   value=dot(g,evaltree(e,F,M));assert value
   return dict(expr=e,value=value,depth=k,stats=dict(S),layers=layers)
  return dict(basis=E,depth=None,stats=dict(S),layers=layers)
 def push(v,e):
  S['forward']+=1
  if dot(g,v):return True
  if independent(B,v,S):V.append(v);E.append(e)
  return False
 k=0
 for i,f in enumerate(F):
  e=['f',i]
  if push(f,e):return finish(e)
 head=0
 while True:
  while head<len(V):
   i=head;head+=1
   for a,m in enumerate(M):
    e=['a',a,E[i]]
    if push(apply(m,V[i]),e):return finish(e)
  r=len(V);layers.append(r);k+=1
  if guide:
   if T is None:T=trans(A)
   C={};Q=[]
   if independent(C,g,S):Q.append((g,[]))
   for h,path in Q:
    S['contexts']+=1
    for i,x in enumerate(V):
     hx=mul(h,x)
     for j in range(i,r):
      S['pair_tests']+=1
      if dot(hx,V[j]):
       e=['p',E[i],E[j]]
       for a in reversed(path):e=['a',a,e]
       S['suffix']=len(path);return finish(e)
    for a,m in enumerate(T):
     z=apply(m,h);S['reverse']+=1
     if independent(C,z,S):Q.append((z,path+[a]))
  # A failed context test rules out this entire depth, never deeper products.
  for i,j in it.combinations_with_replacement(range(r),2):
   S['products']+=1;e=['p',E[i],E[j]]
   if push(mul(V[i],V[j]),e):return finish(e)
  if len(V)==r:return finish()
def refine(data):
 g,F,A=data;n=len(g);M=sparse(A);H=[tuple(f[i] for f in F) for i in range(n)];log=[];last=0
 while True:
  ids={};c=[ids.setdefault(x,len(ids)) for x in H];log.append(c)
  U=[[int(x==j) for x in c] for j in range(len(ids))]
  d=[dot(g,u) for u in U]
  if any(d) or last==len(ids):
   return dict(proved=any(d),log=log)
  last=len(ids);L=[apply(m,u) for m in M for u in U];H=[(c[i],*(x[i] for x in L)) for i in range(n)]
def iso(A,B):
 n=len(A)
 for j,p in enumerate(it.permutations(range(n)),1):
  if all(A[i][k]==B[p[i]][p[k]] for i in range(n) for k in range(i)):return [p,j]
 return [None,j]
