"""Reconstruct a tuple from a required relation. The target representation is withheld."""
from syntax import *
from collections import Counter,deque
def separate(cols,L,C):
    X=rows([c for w,c in cols],len(L));same={};B={};tag={}
    def eliminate(z,t):
        for p in sorted(B,reverse=True):
            if z>>p&1:z^=B[p];t^=tag[p];C['row_xor']+=1
        return z,t
    for i,a in enumerate(L):
        if a in same:
            j=same[a];z,t=eliminate(X[i]^X[j],(1<<i)^(1<<j))
            if z:
                p=z.bit_length()-1;B[p]=z;tag[p]=t
        else:same[a]=i
    out={}
    for i in same.values():
        z,t=eliminate(X[i],1<<i)
        if z in out:
            j,u=out[z]
            return (t^u,i,j),None
        out[z]=i,t
    R=[eliminate(1<<i,0)[0] for i in range(len(cols))]
    codes=[];used={}
    for p in range(len(cols)):
        v=sum(((r>>p)&1)<<i for i,r in enumerate(R))
        if extend(v,used):codes.append(v)
    return None,codes
def repair(A,b,t,C):
    seen={};extend(t,seen);Q=deque([(t,())]);v=packed(b)
    while Q:
        z,w=Q.popleft()
        C['dual_tests']+=1
        if (z&v).bit_count()%2:
            col=v
            for i in reversed(w):col=pull(A[i],col);C['reconstruct']+=1
            return w,col
        for i,a in enumerate(A):
            h=push(a,z);C['moves']+=1;C['push_entries']+=z.bit_count()
            if extend(h,seen):Q.append((h,w+(i,)))
    return None
def solve(A,b,L,arm,ready=None):
    C=Counter();log=[];c=packed(b)
    cols=[((),c)] if c else [];seen={c};B={};extend(c,B)
    if arm=='reuse':cols=list(ready)
    if arm=='saturate':
        cols,_,m=forward(A,b);C['moves']=m
    def finish(status,expr=None):
        return dict(status=status,words=[list(w) for w,c in cols],tuple=expr,log=log,cost=dict(C))
    def test():
        C['checks']+=1
        hit,expr=separate(cols,L,C)
        if hit is None:return None,finish('solved',expr)
        log.append(dict(mask=hit[0],pair=hit[1:],available=len(cols)))
        return hit[0],None
    hit,r=test()
    if r:return r
    if arm in ('reuse','saturate'):return finish('impossible')
    if arm=='repair':
        while hit:
            item=repair(A,b,hit,C)
            if item is None:return finish('impossible')
            w,v=item
            if C['moves']+C['reconstruct']>4096 or len(w)>len(b):return finish('cap')
            assert extend(v,B)
            log[-1]['chosen']=w
            cols.append(item)
            hit,r=test()
            if r:return r
    else:
        for w,v in cols:
            for i,a in enumerate(A):
                if C['moves']>=4096 or len(w)>=len(b):return finish('cap')
                h=pull(a,v);C['moves']+=1
                if arm=='generic':
                    if h in seen:continue
                    seen.add(h)
                elif not extend(h,B):continue
                cols.append(((i,)+w,h))
                hit,r=test()
                if r:return r
        return finish('impossible')
