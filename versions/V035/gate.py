from run import *
import random
from functools import reduce
from operator import xor
rng=random.Random(3506)
def create(d,opposite):
    k=2**d-1
    groups=[]
    for j in range(2):
        a=[2+int(opposite and j==1)]+[4<<(k*j+i) for i in range(k)]
        a.append(reduce(xor,a)^1);groups.append(a)
    for _ in range(768):
        i,j=rng.sample(range(1,129),2)
        groups=[[x^(((x>>i)&1)<<j) for x in A] for A in groups]
    secret=groups[0][0]>>1
    for a in groups:rng.shuffle(a)
    return groups,secret
def search(G,d,T=()):
    R=[[reduce_row(v,T) for v in A] for A in G]
    if all(1 in A for A in R):return [A.index(1) for A in R]
    if not d:return None
    Q=candidates(R,d)
    assert Q is not None
    for q in sorted(Q):
        z=lift(q,T)
        l=search(G,d-1,add(T,2*z))
        if l is None:continue
        h=search(G,d-1,add(T,2*z+1))
        if h is not None:return dict(q=z,zero=l,one=h)
    return None
def audit(G,P,S={0}):
    if isinstance(P,list):
        assert all((A[i]^1) in S for A,i in zip(G,P))
        return 0
    return 1+max(audit(G,P[k],S|{x^(2*P['q']+b) for x in S}) for b,k in enumerate(('zero','one')))
out=[];t=clock()
for d in [2,3,4]:
    for opposite in (True,False):
        G,z=create(d,opposite);st=clock();Q=candidates(G,d+1);P=search(G,d+1);dt=clock()-st
        assert Q=={z} and bool(P)==opposite
        if P:assert audit(G,P)==d+1
        print(d,opposite,len(Q),bool(P),dt)
        out.append([G,z,P,dt])
json.dump(out,open('gate.json','w'))
print(clock()-t,resource.getrusage(0).ru_maxrss)
