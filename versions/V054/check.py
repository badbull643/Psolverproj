"""Independent languages, simulation and witness audit."""
from collections import deque
from itertools import combinations
from functools import lru_cache
def unpack(M):
    return [[[j for j in range(len(A)) if x&(1<<j)] for x in A] for A in M]
def trace_family(M):
    X=unpack(M);T=frozenset(range(len(X[0])))
    V={T:''};q=deque([T])
    while q:
        U=q.popleft()
        for op,A in zip('AB',X):
            B=frozenset(i for i,targets in enumerate(A) if any(x in U for x in targets))
            if B not in V:V[B]=op+V[U];q.append(B)
    return {sum(1<<j for j in key):w for key,w in V.items()}
def simulation(M):
    X=unpack(M);N=range(len(X[0]))
    P={(i,j) for i in N for j in N}
    while True:
        Q={(i,j) for i,j in P if all(any((u,v) in P for v in A[j]) for A in X for u in A[i])}
        if P==Q:return P
        P=Q
def colours(M):
    X=unpack(M);n=len(M[0]);c=[0]*n
    while True:
        d={};l=[]
        for i in range(n):
            k=c[i],tuple(tuple(sorted(c[j] for j in A[i])) for A in X)
            l.append(d.setdefault(k,len(d)))
        if l==c:return c
        c=l
@lru_cache(None)
def cuts(n,x):
    return sum(1<<k for k,(i,j) in enumerate(combinations(range(n),2)) if (x>>i^x>>j)&1)
def reference(M):
    n=len(M[0]);edges=list(combinations(range(n),2))
    return edges
def audit(M,D,P=None):
    X=unpack(M);N=range(len(X[0]));V=[set(N)];cost=[0]
    for op,a,b,z in D.steps:
        if op=='&':U=V[a]&V[b]
        else:
            A=X['AB'.index(op)]
            U={i for i in N if any(v in V[a] for v in A[i])}
        assert sum(1<<i for i in U)==z
        V.append(U);cost.append(1+cost[a]+(cost[b] if b is not None else 0))
    if P is not None:
        assert P=={(i,j) for i in N for j in N if all(i not in u or j in u for u in V)}
    return cost
def text(steps,i):
    if not i:return 'T'
    op,a,b,_=steps[i-1]
    if op=='&':return '('+text(steps,a)+' & '+text(steps,b)+')'
    return op+text(steps,a)
