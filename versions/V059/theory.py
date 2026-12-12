"""Exploratory checks for exact separations and transfer arguments."""
from core import *
from itertools import combinations,product
from fractions import Fraction as Q
from collections import Counter
def label(i,x):
    return int(x==3*i or x>3*i+1)
def chain():
    for d in range(11):
        m=2**d;lengths=[]
        for i in range(m):
            lo=0;hi=m;probes=[]
            while hi-lo>1:
                mid=(lo+hi)//2;x=3*mid-1
                probes.append(x)
                if label(i,x):hi=mid
                else:lo=mid
            probes.extend((3*lo,3*lo+1))
            assert lo==i and label(i,probes[-2])==1 and label(i,probes[-1])==0
            lengths.append(len(probes))
        assert min(lengths)==max(lengths)==d+2
        if d<4:
            for i in range(m):
                assert [(a,b) for a,b in combinations(range(3*m-1),2) if label(i,a)>label(i,b)]==[(3*i,3*i+1)]
        if d<=2:
            def wins(t):return sum(any(label(i,x)>label(i,y) for x,y in combinations(t,2)) for i in range(m))
            for h in range(2*m+1):
                assert max(wins(t) for t in combinations(range(3*m-1),h))==h//2
            @lru_cache(None)
            def value(H,S,k):
                won=sum(1 for i in H if 3*i in S and 3*i+1 in S)
                if not k or won==len(H):return won
                return max([won]+[sum(value(tuple(i for i in H if label(i,x)==a),tuple(sorted(S+(x,))),k-1) for a in (0,1))
                                    for x in range(3*m-1) if x not in S])
            assert value(tuple(range(m)),(),d+1)<m
            assert value(tuple(range(m)),(),d+2)==m if m>1 else True
        print('chain',m,d+2,2*m)
    targets=[(1,0,1),(0,1,0)]
    assert all(sum(v[i]>v[j] for v in targets)<=1 for i,j in combinations(range(3),2))
    assert all(v[1]>v[2] if v[1] else v[0]>v[1] for v in targets)
    print('tight two-step example passed')
def geometry():
    # Sample of legitimate parameters, including a vertical tangent.
    count=0
    for p,q in product([Q(i,10) for i in range(1,31)],repeat=2):
        if p*q>=1:continue
        u=p*q-1;ax,ay=(p-q)/u,2*p*q/u;fx,fy=p/u,p*q/u;gx,gy=-q/u,p*q/u
        for t in (-p,q):
            assert (1-t*t)*ay==2*t*(ax-t)
            x=2*t/(1+t*t);y=2*t*t/(1+t*t)
            assert x*x+(y-1)**2==1 and x*(x-t)+(y-1)*y==0
        assert fy==q*fx==1+fx/p and gy==-p*gx==1-gx/q
        assert 2*fy==2*gy==ay and 2*fx-ax==ax-2*gx
        count+=1
    print('geometry',count,'exact rational checks')
def game(k):
    size=2**k+1
    @lru_cache(None)
    def run(d,s):
        if s[0]>k:return (1,d)
        assert d<2*k+1
        if d<k or s[1]==k:split=size+1
        else:
            i=d-k+1;split=2**(k-i+1)+1
            assert s[0]==k and s[split-1]>=i-1
        groups=[(j%2)^(j>=split-1) for j in range(size)]
        assert all(abs(2*sum(groups[:j])-j)<=1 for j in range(size+1))
        out=[run(d+1,tuple(sorted((v+1 if a!=g else 0 for v,g in zip(s,groups)),reverse=True))) for a in [0,1]]
        return sum(v for v,j in out),max(j for v,j in out)
    result=run(0,(0,)*size)
    print('game',k,'terminal paths',result[0],'worst',result[1],'states',run.cache_info().currsize)
if __name__=='__main__':
    t=now();chain();geometry()
    for k in range(1,11):game(k)
    save('theory_ns.json',now()-t)
