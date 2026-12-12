# Independent checker using sets of compatible assignments, no engine imports.
from functools import cache
from time import perf_counter
import json,resource
t=perf_counter()
def audit(F,w,B,vals,q,plans,l):
 n=len(w);X=tuple(range(1<<n));mask=sum(1<<i for i in B)
 @cache
 def labels(S):
    R={}
    for x in S:R.setdefault(x&mask,[]).append(F[x])
    return len(set(map(tuple,R.values())))
 assert labels(X)==l
 @cache
 def branches(S,i):
    return tuple(tuple(x for x in S if (x>>i&1)==b) for b in (0,1))
 def step(S,h,k,i):
    if i in B:return h or labels(S),k
    if h and labels(S)>1:
        if k==0 or (k==-1 and labels(S)>=h):return None
        if k>0:k-=1
    return 0,k
 @cache
 def solve(S,h,k):
    if all(F[x]==F[S[0]] for x in S):return 0
    best=sum(w)+1
    for i in range(n):
        A=branches(S,i);st=step(S,h,k,i)
        if st and all(A):
            best=min(best,w[i]+max(solve(a,*st) for a in A))
    return best
 def walk(S,h,k,T):
    i=T[0]
    if i==-1:
        assert all(F[x]==T[1] for x in S);return 0
    if i==-2:
        if len(T)==1:
            assert len({F[x] for x in S})==1;return 0
        i=T[1];T=[i,[-2,*T[2:]],[-2,*T[2:]]]
    A=branches(S,i);st=step(S,h,k,i);assert st and all(A)
    return w[i]+max(walk(a,*st,p) for a,p in zip(A,T[1:]))
 for k,d,P in zip([*range(len(vals)),-1],vals+[q],plans):
    assert walk(X,0,k,P)==d==solve(X,0,k),(s,w,B,k,d,walk(X,0,k,P),solve(X,0,k),P)
 for f in (solve,labels,branches):f.cache_clear()
for p in ['sweep5','sweep15','stress']:
 num=0;gap=0;times=[0.0]*3
 for record in map(json.loads,open(p+'.jsonl')):
    if p=='stress':
        g,h,w,d,E,T=record;F=[y>>j&1 for y in h for j in g]
    else:
        g,r,d,E,T=record;w=[1]*5 if p=='sweep5' else list(range(1,6))
        F=[r[j]>>y&1 for y in range(4) for j in g]
    assert len({tuple(F[i::len(g)]) for i in range(len(g))})==3
    for ex in E:audit(F,w,*ex);gap+=1
    num+=1
    for i,u in enumerate(T):times[i]+=u
 print(p,num,gap,times,flush=True)
print(perf_counter()-t,resource.getrusage(0).ru_maxrss)
