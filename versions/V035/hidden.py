from run import *
import random
from operator import xor
from functools import reduce
rng=random.Random(3507)
def make(j):
    A=[];B=[]
    for i,v in enumerate([4,7,8,10]):
        # first two pair sums require root bit 1, last two require 0
        x=16<<i
        if rng.randrange(2):x^=1
        A.extend([x,x^v])
        B.extend([x^2^(i<2),x^2^(i<2)^v])
    if j>=10:
        while True:
            C=rng.sample(range(1,128),7)
            if len(span(C))<7:continue
            C.append(reduce(xor,C))
            if not set(C)&{v>>1 for v in A}:break
        B=[2*x+rng.randrange(2) for x in C]
        B[-1]^=(reduce(xor,B)^1)
    rng.shuffle(A);rng.shuffle(B)
    return [A,B]
def recode(G):
    for _ in range(768):
        i,j=rng.sample(range(1,129),2)
        G=[[x^(((x>>i)&1)<<j) for x in A] for A in G]
    return G
def solve3(G,n,filtered):
    tested=0
    def rec(T,d):
        nonlocal tested
        R=[[reduce_row(v,T) for v in A] for A in G]
        if all(1 in A for A in R):return [A.index(1) for A in R]
        if not d:return None
        Q=candidates(R,d) if filtered else {x for x in range(1,1<<n) if reduce_row(2*x,T)>>1==x}
        if Q is None:
            # after an unbalanced trial reject by single-task depth, never enumerate the ambient space
            assert any(subset(A)[1]>1<<d for A in R)
            return None
        wins=[]
        for q in sorted(Q):
            tested+=1
            l=rec(add(T,2*q),d-1)
            if l is None:continue
            h=rec(add(T,2*q+1),d-1)
            if h is None:continue
            t=dict(q=q,zero=l,one=h)
            if T:return t
            wins.append(t)
        if not T:return [len(Q),wins,tested]
    return rec((),3)
def audit(t,G,path):
    if isinstance(t,list):
        assert all(A[i]^1 in path for i,A in zip(t,G))
        return
    for b,k in enumerate(('zero','one')):audit(t[k],G,path|{x^(2*t['q']+b) for x in path})
out=[];start=clock()
for j in range(30):
    U=make(j);G=recode(U)
    assert not set(x>>1 for x in G[0])&set(x>>1 for x in G[1])
    assert all(subset(A)[1]==8 for A in G)
    st=clock();q,w,k=solve3(G,128,True);a=clock()-st
    st=clock();_,ref,h=solve3(U,7,False);b=clock()-st
    assert len(ref)==len(w)
    for t in w:audit(t,G,{0})
    out.append([G,U,q,w,k,h,a,b])
    print(j,q,len(w),k,h,a,b,flush=True)
json.dump(out,open('hidden.json','w'))
print(clock()-start,resource.getrusage(0).ru_maxrss)
