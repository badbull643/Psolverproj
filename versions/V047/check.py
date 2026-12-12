from collections import defaultdict
from itertools import product
from menu import last,sig
import json
graphs=defaultdict(dict)
for row in open('graphs.txt'):
 name,i,j,s,b,k=row.split()
 graphs[name,int(i),int(j)][int(s),int(b)]=int(k)
def wanted(name,i):return name.startswith('pair') or (name=='sweep5' and i in (4,403,925))
def sample(file):
 for row in open(file):
    name,i,*a=row.split()
    if wanted(name,int(i)):yield (name,int(i)),a
results=dict(sample('results.txt'))
data=dict(sample('input.txt'))
def digits(s,n):return [s//3**j%3 for j in range(n)]
def subsets(I):return [sum(x<<i for i,x in zip(I,t)) for t in product((0,1),repeat=len(I))]
def degree(base,I,w,f):
 d=0
 for M in subsets(I):
    J=[i for i in I if M>>i&1]
    if sum((-1)**x.bit_count()*int(f[base+x]) for x in subsets(J)):
        d=max(d,sum(w[i] for i in J))
 return d
expected={(a,i,j) for (a,i),row in sample('target.txt') for j in range(4) if int(row[3*j])}
assert set(graphs)==expected
out={}
for (name,i),row in data.items():
 m,n=map(int,row[:2]);w=list(map(int,row[2:-3]));f=row[-3];T=int(row[-1])
 U=[];edges=[];bad=[]
 for s in range(3**n):
    z=digits(s,n);I=[j for j,x in enumerate(z) if x==2];base=sum(1<<j for j,x in enumerate(z) if x==1)
    for j in range(4):
        for (q,b),k in graphs.get((name,i,j),{}).items():
            if s!=q:continue
            assert b>0 and len({f[base+x] for x in subsets(I)})>1
            if k==256:assert degree(base,I,w,f)>=b
            else:
                for h in I:
                    if w[h]<b:assert (s-(2-(k>>h&1))*3**h,b-w[h]) in graphs[name,i,j]
    X=[j for j in I if j<m];Y=[j for j in I if j>=m]
    rows=[tuple(int(f[base+x+y]) for y in subsets(Y)) for x in subsets(X)]
    A=sorted(set(rows));assert len(A)<=3
    g=bytes(A.index(r) for r in rows)
    h=bytes(sum(v<<j for j,v in enumerate(col)) for col in zip(*A))
    a=last(sig(g,tuple(w[j] for j in X)),h,tuple(w[j] for j in Y))
    U.append(a)
    for j in I:
        b=max(U[s-3**j],U[s-2*3**j]);edges.append((a,b,w[j]))
        if a>b+w[j]:bad.append([s,j,a,b,w[j]])
 for j in range(4):
    if (name,i,j) in graphs:assert (s,T) in graphs[name,i,j]
 d=[[0 if a<=b else 999 for b in range(T+1)] for a in range(T+1)]
 for a,b,c in edges:d[a][b]=min(d[a][b],c)
 for k in range(T+1):
    for a in range(T+1):
        for b in range(T+1):d[a][b]=min(d[a][b],d[a][k]+d[k][b])
 L=[r[0] for r in d];r=list(map(int,results[name,i]))
 assert U[-1]==T==r[0] and L[-1]==r[4] and len(bad)==r[6] and sum(t[0]==s for t in bad)==r[7]
 out[name+' '+str(i)]=dict(U=U,L=L,violations=bad)
print(len(graphs),sum(map(len,graphs.values())),sum(len(a['U']) for a in out.values()))
json.dump(out,open('audit.json','w'),sort_keys=True)
