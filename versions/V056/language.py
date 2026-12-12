"""A pattern is a sorted tuple of triples (source, label, destination)."""
import itertools as it
from functools import lru_cache
from random import Random
from time import perf_counter_ns as now
import json
def save(path,v):
    with open(path,'w') as f:json.dump(v,f,sort_keys=True,separators=(',',':'))
def load(path):
    with open(path) as f:return json.load(f)
def nv(Q):return 1+max([0]+[v for x,a,y in Q for v in (x,y)])
def show(Q):return ' '.join(str(i)+'AB'[a]+str(j) for i,a,j in Q)
def canonical(Q):
    n=nv(Q)
    return min(tuple(sorted((p[i],a,p[j]) for i,a,j in Q))
               for s in it.permutations(range(1,n)) for p in [(0,)+s])
def language(cap=4):
    pool=[()]
    result=[]
    for k in range(cap):
        new=set()
        for Q in pool:
            n=nv(Q)
            for i,a,j in it.product(range(n),range(2),range(n+1)):
                if (i,a,j) not in Q:new.add(canonical(Q+((i,a,j),)))
        pool=sorted(new);result.extend(pool)
    return result
def bits(z):
    while z:
        v=z&-z;yield v.bit_length()-1;z-=v
families=['map','sparse','permutation','affine']
def draw(f,r):
    if f=='sparse':
        return [[sum(1<<j for j in range(5) if r.random()<.23) for _ in range(5)] for _ in range(2)],None
    if f=='affine':
        spec=[[r.randrange(4) for _ in range(3)] for _ in range(2)]
        return [[1<<(b^(u if x&1 else 0)^(v if x&2 else 0)) for x in range(4)] for b,u,v in spec],spec
    assert f in families[:3]
    return [[1<<j for j in (r.choices(range(5),k=5) if f=='map' else r.sample(range(5),5))] for a in range(2)],None
def inputs(test):
    r=Random(550001+test)
    for f in families[:4 if test else 3]:
        for i in range(48 if test else 32):
            M,S=zip(*(draw(f,r) for _ in range(4 if test else 2)))
            yield f,i,M,S
def kind(mats):
    if any(z.bit_count()!=1 for M in mats for A in M for z in A):return 'other'
    return 'bij' if all(len(set(A))==len(A) for M in mats for A in M) else 'total'
def check(Q,M):
    # Independent directional backtracking, binding the most constrained endpoint first.
    values=[None]*nv(Q);values[0]=0
    def go():
        opts={}
        for i,a,j in Q:
            x,y=values[i],values[j]
            if x!=None and y!=None:
                if not M[a][x]>>y&1:return None
            elif x!=None:
                opts[j]=opts.get(j,-1)&M[a][x]
            elif y!=None:
                opts[i]=opts.get(i,-1)&sum(1<<z for z,v in enumerate(M[a]) if v>>y&1)
        if not opts:
            assert None not in values
            return values[:]
        i=min(opts,key=lambda q:opts[q].bit_count())
        for z in bits(opts[i]):
            values[i]=z
            ans=go()
            if ans is not None:return ans
        values[i]=None
        return None
    return go()
def fits(Q,M):
    h=len(M)//2
    return all((check(Q,D)!=None)==(j<h) for j,D in enumerate(M))
if __name__=='__main__':
    from collections import Counter
    L=language()
    print(Counter(map(len,L)),len(L))
