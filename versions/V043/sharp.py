from generator import *
import json,resource,time
def tree(N):
 def flags(side,skip,tail):
    for i in range(side,2*N,2):
        if i!=skip:tail=(3*i+1,0,tail)
    return tail
 def active(s):
    p=0
    for i in reversed(range(s,2*N,2)):
        p=(3*i,p,(3*i+1,(3*i+2,0,1),0))
    return p
 j=2*N-2
 p=(3*j+1,(3*j,0,(3*j+2,0,flags(1,-1,1))),flags(0,j,active(j-1)))
 for i in reversed(range(2*N-3)):
    p=(3*i,p,(3*i+1,(3*i+2,0,flags(1-i%2,-1,1)),flags(i%2,i,active(i+1))))
 return p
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
 assert Z==[1<<(6*N),5*N+4,N-2]
 return Z
t=time.perf_counter()
for N in [2,3,4]:
 f,w=create(N);p=tree(N);print(N,check(f,w,N,p),flush=True)
 json.dump(p,open('plan'+str(N)+'.json','w'))
print(time.perf_counter()-t,resource.getrusage(0).ru_maxrss)
