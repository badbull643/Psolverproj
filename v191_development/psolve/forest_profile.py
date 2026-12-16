"""Exact signed profile for forced undirected adjacency events.

For a permutation, all selected adjacency events can hold iff their
simple undirected graph is a linear forest. Each nontrivial component
is a contiguous ordered block with two orientations. Isolated vertices
contribute one orientation. Thus the number of compatible permutations
is 2**components * (n - edges)!; inclusion-exclusion gives the desired
avoidance count. Profile computes its coefficients without enumerating
all edge subsets, by frontier connectivity and degree constraints.
"""
import math,collections,itertools
from . import residual_unified as U,program_kernel as K

def validate(n,edges,order):
    if type(n)is not int or n<1 or any(type(v)is not int for v in order) or sorted(order)!=list(range(n)):raise K.Invalid('forest carrier/order')
    if any(type(a)is not int or type(b)is not int or not 0<=a<b<n for a,b in edges) or len(set(edges))!=len(edges):raise K.Invalid('forest edges')

def brute(n,edges,m):
    """Alternate exact profile using the same increment/union law."""
    out=[0]*n
    for mask in range(1<<len(edges)):
        m.pay('forest_subset')
        parent=list(range(n));deg=[0]*n;k=0
        def root(v):
            while parent[v]!=v:v=parent[v]
            return v
        ok=True
        for i,(a,b) in enumerate(edges):
            if not mask>>i&1:continue
            m.pay('forest_subset_edge');ra,rb=root(a),root(b)
            if ra==rb or deg[a]==2 or deg[b]==2:ok=False;break
            deg[a]+=1;deg[b]+=1;parent[ra]=rb;k+=1
        if ok:out[k]+=2**len({root(v) for v in range(n) if deg[v]})
    return out

def recurrence(n,edges,order,m):
    validate(n,edges,order);rank={v:i for i,v in enumerate(order)}
    es=sorted(edges,key=lambda ab:(max(rank[v] for v in ab),min(rank[v] for v in ab)))
    last={}
    for i,(u,v) in enumerate(es):
        m.pay('forest_edge_descriptor');last[u]=i;last[v]=i
    # State: (degrees, canonical component labels, edge count).
    # A degree-zero vertex is an isolated component, and forgotten
    # nontrivial components multiply coefficient by two exactly once.
    frontier=[];table={((),(),0):1};peak=1
    for i,(a,b) in enumerate(es):
        active=sorted(set(frontier)|{a,b});old={v:j for j,v in enumerate(frontier)}
        pos={v:j for j,v in enumerate(active)};ia,ib=pos[a],pos[b]
        keep=[j for j,v in enumerate(active) if last[v]>i];out=collections.defaultdict(int)
        for (dg,lab,k),mass in table.items():
            m.pay('forest_state')
            ds=[dg[old[v]] if v in old else 0 for v in active]
            ls=[lab[old[v]] if v in old else len(frontier)+j for j,v in enumerate(active)]
            def emit(ds,ls,k):
                m.pay('forest_transition')
                live={ls[j] for j in keep};closed={ls[j] for j,d in enumerate(ds) if d and ls[j] not in live}
                canon={};l=tuple(canon.setdefault(ls[j],len(canon)) for j in keep)
                out[(tuple(ds[j] for j in keep),l,k)]+=mass*(1<<len(closed))
            emit(ds,ls,k)
            if ds[ia]<2 and ds[ib]<2 and ls[ia]!=ls[ib]:
                ca,cb=ls[ia],ls[ib];ds[ia]+=1;ds[ib]+=1;ls=[ca if z==cb else z for z in ls];emit(ds,ls,k+1)
        frontier=[active[j] for j in keep];table=out;peak=max(peak,len(table))
    out=[0]*n
    for (ds,ls,k),v in table.items():
        m.pay('forest_final')
        if ds or ls or not 0<=k<n:raise K.Invalid('forest open state')
        out[k]+=v
    return out,peak

def evaluate(n,profile,m):
    if len(profile)!=n or any(type(x)is not int or x<0 for x in profile):raise K.Invalid('invalid profile')
    z=0
    for k,v in enumerate(profile):m.pay('factorial_pairing');z+=(-1)**k*v*math.factorial(n-k)
    return z
