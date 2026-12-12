# Conventional decision tree feasibility with degree lower bound and residual caching
from tight import create,np
import json,time,resource
from functools import cache
def decide(n,budget,k):
 start=time.perf_counter();f,w,I=create(n);B={j for v in I[::2] for j in v};t=time.perf_counter()
 states=tests=0
 @cache
 def rec(data,V,b,h,k):
    nonlocal states,tests
    states+=1
    if b<0:return False
    f=np.frombuffer(data,dtype=np.uint8)
    if not f.any() or f.all():return True
    p=f.copy()
    for j,i in enumerate(V):
        v=p.reshape(-1,2,1<<j)
        v[:,1]^=v[:,0]
    M=np.flatnonzero(p);W=np.zeros(len(M),dtype=int)
    for j,i in enumerate(V):W+=((M>>j)&1)*w[i]
    if W.max()>b:return False
    relevant=int(np.bitwise_or.reduce(M))
    if sum(w[i] for j,i in enumerate(V) if relevant>>j&1)<=b:return True
    if not any(i in B and relevant>>j&1 for j,i in enumerate(V)):h=0
    for j,i in enumerate(V):
        if (relevant>>j)&1==0:continue
        inside=i in B
        pay=int(h and not inside)
        if k<pay:continue
        tests+=1
        if all(rec(a.tobytes(),V[:j]+V[j+1:],b-w[i],inside,k-pay) for a in f.reshape(-1,2,1<<j).transpose(1,0,2)):return True
    return False
 r=rec(f.tobytes(),tuple(range(len(w))),budget,False,k)
 rec.cache_clear()
 return [n,budget,k,r,states,tests,t-start,time.perf_counter()-t]
for n in (1,2):
 for k in range(n+1):
    for d in range(5*n+7,5*n+12):
        row=decide(n,d,k)
        print(row,flush=True)
        if row[3]:break
print(resource.getrusage(0).ru_maxrss)
