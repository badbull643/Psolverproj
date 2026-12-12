from generator import *
from batch import *
import json,resource,time
def check(f,w,N,p):
 # An exit is live iff outputs vary with the even block for some fixed odd assignment.
 M=sum(7<<(6*i) for i in range(N));Z=[0,0,0]
 def rec(X,p,seen,c,h,k):
    if isinstance(p,int):
        assert (f[X]==p).all()
        Z[0]+=len(X);Z[1]=max(Z[1],c);Z[2]=max(Z[2],k);return
    i,l,r=p;assert not seen>>i&1
    inside=(M>>i)&1
    if h and not inside:
        # all input coordinates of this path are fixed, use the free even bits as tensor axes
        free=[j for j in reversed(range(6*N)) if not seen>>j&1]
        axes=tuple(z for z,j in enumerate(free) if M>>j&1)
        a=f[X].reshape((2,)*len(free))
        if axes and np.any(a.max(axis=axes)!=a.min(axis=axes)):k+=1
    b=X>>i&1
    for v,q in enumerate((l,r)):rec(X[b==v],q,seen|1<<i,c+w[i],inside,k)
 rec(np.arange(len(f),dtype=np.uint32),p,0,0,False,0)

 return Z
t=time.perf_counter()
for n in range(2,5):
 f,w=create(n)
 for k in range(n-1):
    p=plan(n,k);r=check(f,w,n,p)
    print(n,k,r,flush=True)
    assert r[0]==len(f) and r[1]==5*n+4+extra(n,k) and r[2]<=k
    json.dump(p,open(f'plan{n}_{k}.json','w'))
print(time.perf_counter()-t,resource.getrusage(0).ru_maxrss)
