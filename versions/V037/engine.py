from functools import lru_cache,cache
from itertools import combinations
from time import perf_counter as clock
from operator import xor
from functools import reduce
import random,json,resource
def span(L):
    T=()
    for v in L:
        for x in T:v=min(v,v^x)
        if v:T=tuple(sorted([min(x,x^v) for x in T]+[v],reverse=True))
    return T
def mod(x,T):
    for v in T:x=min(x,x^v)
    return x
def sums(T):
    Z=[0]
    for x in T:Z+=[x^z for z in Z]
    return Z
@lru_cache(maxsize=100000)
def space(C):return span(C)
@lru_cache(maxsize=50000)
def cuts(C):
    # support of each nonzero functional on span(C); retain inclusion-minimal ones
    B=space(C);F=[1<<(x.bit_length()-1) for x in B]
    L=[]
    for f in sums(F)[1:]:
        q=sum(1<<i for i,v in enumerate(C) if (v&f).bit_count()%2)
        L.append((q.bit_count(),q,f))
    out=[]
    for _,q,f in sorted(L):
        if any(q&r==r for r,h in out):continue
        out.append((q,f))
    return tuple(out)
def encode(G,n):
    A=sum(G,[]);b=sum((v&1)<<i for i,v in enumerate(A))
    C=[sum(((v>>(j+1))&1)<<i for i,v in enumerate(A)) for j in range(n)]
    I=[];j=0
    for L in G:I.append(((1<<len(L))-1)<<j);j+=len(L)
    return C,b,I
def answers(b,T,I):
    if isinstance(I,list):
        v=b
        for x in T:v&=~x
        return tuple((v&i & -(v&i)).bit_length()-1 for i in I) if all(v&i for i in I) else None
    mask=7
    for z in sums(T):
        y=b^z;loads=[(y&g).bit_count() for g in I['bins']]
        mask&=sum(1<<i for i,l in enumerate(loads) if l==min(loads))
        if not mask:return None
    return (mask&-mask).bit_length()-1
def solve(C,b,I,w,mode='rank',policy=False):
    start=clock();vis=steps=0;choices={}
    def call(J,z):return go(J,mod(z,space(tuple(C[i] for i in J))))
    @cache
    def go(J,z):
        nonlocal vis,steps
        vis+=1
        if vis%128==0 and clock()-start>10:raise TimeoutError
        L=tuple(C[i] for i in J);T=space(L);a=answers(z,T,I)
        if a is not None:
            if policy:choices[J,z]=('leaf',a)
            return 0
        best=10**30
        if mode=='rank':Q=cuts(L)
        else:Q=((1<<i,None) for i in range(len(J)))
        for q,f in Q:
            K=tuple(v for i,v in enumerate(J) if not q>>i&1)
            H=tuple(v for i,v in enumerate(J) if q>>i&1)
            price=sum(w[i] for i in H)
            if price>=best:continue
            steps+=1
            a=call(K,z)
            if price+a>=best:continue
            c=call(K,z^C[H[0]])
            if price+max(a,c)<best:
                best=price+max(a,c)
                if policy:choices[J,z]=(H,K,f)
        return best
    def emit(J,z):
        # z is the actual offset for this decision path
        t=choices[J,mod(z,space(tuple(C[i] for i in J)))]
        if t[0]=='leaf':return {'out':t[1]}
        H,K,f=t
        canonical=mod(z,space(tuple(C[i] for i in J)))
        previous=sum(1<<i for i,v in enumerate(C) if i not in J and (v&f).bit_count()%2)
        shift=((b^canonical)&f).bit_count()%2
        return [H,f,emit(K,canonical),emit(K,canonical^C[H[0]]),previous,shift]
    J=tuple(i for i,x in enumerate(C) if x)
    try:
        value=call(J,b);dt=clock()-start
        result=[value,vis,steps,dt]
        if policy:result.extend([emit(J,b),clock()-start-dt])
    except TimeoutError:result=[None,vis,steps,clock()-start]
    go.cache_clear()
    return result
def discard(C,w,graph=False):
    # active projected columns have rank |I|-1. Normalise equal columns by summing weights.
    start=clock();states=0
    def call(M):
        W={}
        for v,p in M:
            if v:W[v]=W.get(v,0)+p
        return go(tuple(sorted(W.items())))
    @cache
    def go(M):
        nonlocal states
        states+=1
        if states%128==0 and clock()-start>10:raise TimeoutError
        if not M:return 0
        A=tuple(x for x,p in M);best=10**30
        for q,f in cuts(A):
            cost=sum(p for i,(x,p) in enumerate(M) if q>>i&1)
            if cost>=best:continue
            R=[(x,p) for i,(x,p) in enumerate(M) if not q>>i&1]
            if graph:assert all(not x&f or not x&~f for x,p in R)
            a=call((x&f,p) for x,p in R)
            if cost+a>=best:continue
            h=call((x&~f,p) for x,p in R)
            best=min(best,cost+max(a,h))
        return best
    try:v=call(zip(C,w))
    except TimeoutError:v=None
    go.cache_clear()
    return [v,states,clock()-start]
def raw(C,b,I,w):
    t=clock();n=len(C);X=(1<<(1<<n))-1
    Q=[sum(1<<x for x in range(1<<n) if x>>j&1) for j in range(n)]
    V=[0]*(max([b]+C).bit_length() if type(I)==list else 3)
    if type(I)==list:V=[0]*sum(q.bit_count() for q in I)
    for x in range(1<<n):
        y=reduce(xor,(v for j,v in enumerate(C) if x>>j&1),b)
        if type(I)!=list:
            h=[(y&g).bit_count() for g in I['bins']]
            y=sum(1<<j for j,a in enumerate(h) if a==min(h))
        for j in range(len(V)):
            if y>>j&1:V[j]|=1<<x
    @cache
    def rec(S):
        if type(I)==list:
            if all(any(g>>j&1 and S&v==S for j,v in enumerate(V)) for g in I):return 0
        elif any(S&v==S for v in V):return 0
        return min(w[j]+max(rec(S&q),rec(S&~q)) for j,q in enumerate(Q) if S&q and S&~q)
    a=rec(X);m=rec.cache_info().misses;rec.cache_clear()
    return [a,m,clock()-t]
