"""External timing and a graph-specific sufficient-condition comparator."""
from time import perf_counter_ns as now
from engine import ids
from check64 import final
def tutte(n,A):
    if not all(a.bit_count()==2 for a in A):return None
    # Inspect candidate cut sets formed by equal open neighbourhoods.
    L=[0]*n
    for a in A:
        i,j=ids(a);L[i]|=1<<j;L[j]|=1<<i
    groups={}
    for i,x in enumerate(L):groups[x]=groups.get(x,0)|(1<<i)
    for X in [0]+list(groups.values()):
        R=((1<<n)-1)^X;odd=0
        while R:
            Q=R&-R;S=0
            while Q:
                a=Q&-Q;Q-=a;S|=a
                Q|=L[a.bit_length()-1]&R&~S
            R^=S;odd+=S.bit_count()%2
        if odd>X.bit_count():
            # Independent union-find on the original graph.
            d=list(range(n))
            def rep(i):
                while i!=d[i]:i=d[i]
                return i
            for a in A:
                if a&X:continue
                i,j=ids(a);d[rep(i)]=rep(j)
            parity=set()
            for i in range(n):
                if not X>>i&1:parity.symmetric_difference_update([rep(i)])
            assert len(parity)>X.bit_count()
            return X
def external(n,A):
    from scipy.optimize import milp,Bounds,LinearConstraint
    import numpy as np
    a=now();t=tutte(n,A);b=now()
    M=np.array([[int(x>>i&1) for x in A] for i in range(n)],dtype=float)
    r=milp(np.zeros(len(A)),integrality=1,bounds=Bounds(0,1),constraints=LinearConstraint(M,1,1),
           options=dict(presolve=True,time_limit=5.0,node_limit=10000))
    x=None
    if r.x is not None:
        x=[j for j,w in enumerate(r.x) if w>0.5]
        final(n,A,['yes',x]);assert t is None
    return dict(tutte=t,highs=int(r.status),selection=x,message=r.message),[b-a,now()-b]
