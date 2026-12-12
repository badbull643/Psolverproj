"""The miner accepts only generator rows, binary tables and an arity bound."""
from core import *
from itertools import combinations,product
from collections import Counter
names=['sets','linear','arithmetic']
def presentation(name,g):
    if name=='arithmetic':
        X=list(range(16))
        R=[[0]+[(x>>i)&1 for i in range(4)] for x in X]
        for r in R:
            if g&2:r.extend(a*b for a,b in combinations(r[1:5],2))
            if g&1:r.append(1)
        return X,R,[6]
    X,n=inputs(name)
    R=[[1]+[(x>>i)&1 for i in range(n)] for x in X]
    if g&1:
        for r in R:r.extend([1-c for c in r[1:]])
    return X,R,[8,14] if g&2 else [8]
@lru_cache(None)
def table(op,k):
    return [[sum((op>>(2*(x>>i&1)+(y>>i&1))&1)<<i for i in range(k))
            for y in range(1<<k)] for x in range(1<<k)]
@lru_cache(None)
def close(k,ops,start):
    seen=set(bits(start));todo=list(seen)
    while todo:
        a=todo.pop()
        for b in list(seen):
            for op in ops:
                T=table(op,k)
                for v in (T[a][b],T[b][a]):
                    if v not in seen:seen.add(v);todo.append(v)
    return sum(1<<i for i in seen)
def seed(R,S):
    code=0
    for col in zip(*(R[j] for j in S)):
        code|=1<<sum(x<<i for i,x in enumerate(col))
    return code
def mine(R,ops,kmax):
    old={():1};out=[];stats=[]
    for k in range(1,kmax+1):
        cur={};bad=0;before=len(out)
        for S in combinations(range(len(R)),k):
            A=close(k,tuple(ops),seed(R,S));cur[S]=A
            for v in bits(((1<<(1<<k))-1)^A):
                bad+=1
                if all(old[S[:i]+S[i+1:]]>>((v&((1<<i)-1))|((v>>(i+1))<<i))&1 for i in range(k)):
                    out.append([sum(1<<p for p in S),sum(1<<S[j] for j in bits(v))])
        stats.append([len(cur),bad,len(out)-before]);old=cur
    return out,stats
def blind(R,ops,kmax):
    # Enumerate relations, check closure then intersect all containing the primitive columns.
    ans=[];work=[]
    for k in range(1,kmax+1):
        good=[]
        for m in range(1<<(1<<k)):
            v=list(bits(m))
            if all(m>>table(op,k)[x][y]&1 for x in v for y in v for op in ops):good.append(m)
        tested=0
        for S in combinations(range(len(R)),k):
            A=seed(R,S);cap=(1<<(1<<k))-1
            for m in good:
                if A&m==A:cap&=m
            assert cap==close(k,tuple(ops),A)
            tested+=len(good)
        work.append([len(good),tested])
    return work
if __name__=='__main__':
    times={}
    for name in names:
        L=[];print(name)
        for g in range(3):
            close.cache_clear();t=now();X,R,O=presentation(name,g)
            B,S=mine(R,O,4 if name=='arithmetic' else 3);elapsed=now()-t
            t=now();b=blind(R,O,3);times[name+str(g)]=[elapsed,now()-t]
            print(g,S,'blind',b,'closures',close.cache_info().misses,flush=True)
            L.append(B)
        save(name+'_laws.json',L)
    save('mine_ns.json',times)
