"""Finite binary relations. Each integer row is the mask of its destinations."""
from itertools import combinations
from functools import lru_cache
from random import Random
N=16
I=tuple(1<<i for i in range(N))
FULL=(1<<120)-1
pairs=list(combinations(range(N),2))
def ones(x):
    while x:
        v=x&-x
        yield v.bit_length()-1
        x-=v
@lru_cache(None)
def cuts(x):
    return sum(1<<k for k,(a,b) in enumerate(pairs) if (x>>a^x>>b)&1)
def diag(A):
    return sum(x&b for x,b in zip(A,I))
def calc(op,A,B=None):
    if op=='&':return tuple(x&y for x,y in zip(A,B))
    if op=='~':
        out=[0]*N
        for i,x in enumerate(A):
            for j in ones(x):out[j]|=I[i]
        return tuple(out)
    assert op=='*'
    def row(x):
        ans=0
        while x:
            v=x&-x
            ans|=B[v.bit_length()-1]
            x-=v
        return ans
    return tuple(map(row,A))
def grammar(cap=4):
    nodes=[('I',),('R',),('S',)]
    levels=[[0,1,2]]
    for k in range(1,cap+1):
        start=len(nodes)
        for a in levels[k-1]:
            if a and nodes[a][0]!='~':nodes.append(('~',a))
        for j in range(k):
            for a in levels[j]:
                for b in levels[k-1-j]:
                    if a<b:nodes.append(('&',a,b))
                    if a and b and nodes[a][0]!='*':nodes.append(('*',a,b))
        levels.append(list(range(start,len(nodes))))
    return nodes,levels
nodes,levels=grammar()
order=list(range(3,len(nodes)))
def name(t):
    op,*args=nodes[t]
    if not args:return op
    if len(args)==1:return '~'+name(args[0])
    return '('+name(args[0])+op+name(args[1])+')'
def evalone(t,V):
    op,*args=nodes[t]
    return calc(op,*(V[i] for i in args))
@lru_cache(None)
def deps(t):
    if t<3:return ()
    return tuple(dict.fromkeys([j for a in nodes[t][1:] for j in deps(a)]+[t]))
def classify(data):
    if any(x.bit_count()!=1 for A in data[1:] for x in A):return 'other'
    return 'bijection' if all(len(set(A))==N for A in data[1:]) else 'function'
def vector(cols,x):
    y=0
    for i in ones(x):y^=cols[i]
    return y
def left(A,F,d):
    m=(1<<d)-1
    return sum(vector(A,(F>>(d*j))&m)<<(d*j) for j in range(d))
def right(B,F,d):
    cols=[(F>>(d*i))&((1<<d)-1) for i in range(d)]
    return sum(vector(cols,x)<<(d*j) for j,x in enumerate(B))
families=['permutation','map','directed','subsets','hom','grid']
def draw(f,r):
    def fun(L):return tuple(1<<j for j in L)
    if f=='directed':
        return [I]+[tuple(sum(b for b in I if r.randrange(8)==0) for _ in I) for _ in range(2)],None
    if f=='grid':
        cells=r.sample(range(25),16)
        return [I]+[tuple(sum(I[j] for j,y in enumerate(cells) if x!=y and g(x)==g(y)) for x in cells) for g in (lambda x:x//5,lambda x:x%5)],cells
    if f=='hom':
        A,B=[[r.randrange(4) for _ in range(2)] for _ in range(2)]
        return [I,fun(left(A,x,2) for x in range(N)),fun(right(B,x,2) for x in range(N))],[A,B]
    if f=='subsets':
        maps=[[r.randrange(4) for _ in range(4)] for _ in range(2)]
        return [I]+[fun(sum(set(1<<M[j] for j in ones(x))) for x in range(N)) for M in maps],maps
    assert f in families[:2]
    return [I]+[fun(r.sample(range(N),N) if f=='permutation' else r.choices(range(N),k=N)) for _ in range(2)],None
def inputs(test):
    r=Random(530001+test)
    for f in families[:6 if test else 3]:
        for i in range(24):
            V,spec=draw(f,r)
            yield f,i,V,spec
