import json,itertools as it,time,math
from collections import Counter
start=time.perf_counter()
def orbit(X):
 # fix target first row and vary target column order, recover symbols then row sort
 n=len(X)
 for row in X:
  for J in it.permutations(range(n)):
   f={row[x]:i for i,x in enumerate(J)}
   yield tuple(sorted(tuple(f[r[j]] for j in J) for r in X))
def count(X,p):
 # free assignments of rows and columns, derive symbols
 R=sorted(set(p[::3]));C=sorted(set(p[1::3]));K=len(R)+len(C)
 cells=[(R.index(i),len(R)+C.index(j)) for i,j in zip(p[::3],p[1::3])]
 test=[(cells[i],cells[j]) for i,j in it.combinations(range(len(cells)),2) if p[3*i+2]==p[3*j+2]]
 return sum(all(X[x[i]][x[j]]==X[x[k]][x[h]] for (i,j),(k,h) in test) for x in it.product(range(len(X)),repeat=K))
def label(p,order):
 d={};return tuple(d.setdefault(x,len(d)) for i in order for x in p[3*i:3*i+3])
def classes(k,L):
 # at most floor(k/2) blocks of each sort. exhaust all partitions without singletons
 def blocks(B):
  if not B:yield [];return
  i=min(B)
  for r in range(1,len(B)):
   for w in it.combinations(sorted(B-{i}),r):
    u={i,*w}
    for rest in blocks(B-u):yield [u]+rest
 V=[]
 for P in blocks(set(range(k))):
  V.append((tuple(next(j for j,U in enumerate(P) if i in U) for i in range(k)),{(i,j) for U in P for i,j in it.combinations(sorted(U),2)}))
 def pack(t):return sum(([a,b+k,c+2*k] for a,b,c in zip(*t)),[])
 W=set()
 for a,A in V:
  for b,B in V:
   if A&B:continue
   for c,C in V:
    if not C&(A|B):W.add(label(pack([a,b,c]),range(k)))
 seen=set()
 for p in L:
  assert tuple(p) not in seen
  seen.update(label(p,o) for o in it.permutations(range(k)))
 assert W==seen
 print('patterns',k,len(W),len(L),flush=True)
inv=json.load(open('inverse.json'));p4=inv['latin'][2][-1][-1][0][0];ext=json.load(open('extend.json'))
for k in range(1,7):classes(k,([p4] if k==4 else ext[str(k)][0] if k>4 else []))
for n,total in [(4,4),(5,56),(6,9408)]:
 D=json.load(open('latin%d.json'%n))[3];allX=set();V=[]
 for i,(X,size,y,w) in enumerate(D):
  assert all(sorted(r)==list(range(n)) for r in X+list(zip(*X)))
  H=set(orbit(X));assert len(H)==size and H.isdisjoint(allX);allX.update(H)
  assert count(X,p4)==y==n*n+4*w
  if n==6:
   z=[count(X,p) for p in ext['6'][0]];assert z==ext['6'][4][i];V.append([y]+z)
 assert len(allX)==total
 if n==6:assert [[i,j] for i,j in it.combinations(range(22),2) if V[i]==V[j]]==ext['6'][-1]
 print('squares',n,len(allX),len(D),flush=True)
print(time.perf_counter()-start)
