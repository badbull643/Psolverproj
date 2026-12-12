import itertools,heapq
from collections import Counter
from functools import lru_cache
from time import perf_counter_ns as ns
from cases import bank,stress,Random,relabel,bits
from engine import Solver,solve
from run import check,dump
def more():
    for name,(k,n,p,R) in stress():
        m=p//3
        if name.startswith('noise') or m not in (3,4,5):continue
        s=Solver([k,n,p,R])
        groups=[I for I in itertools.combinations(range(len(R)),3) if not s.obj(sum(1<<i for i in I))]
        assert len(groups)==m
        for mode in ['double','index']:
            entries=[((7^(1<<j))<<(3*g) | ((g<<p) if mode=='index' else 0),R[i][1]) for g,I in enumerate(groups) for j,i in enumerate(I)]
            yield mode+'_'+name,relabel(k,n,p+((m-1).bit_length() if mode=='index' else 0),entries,Random(71300+n+m))
def costed(s,cols):
    W=s.rows;n=s.n
    if any((1<<i) not in cols for i in range(len(W))):return
    U=0
    for x,a in W:U|=a
    if s.kind=='pick':
        return max((1<<i for i in bits(U)),key=lambda w:sum(bool(w&a) for x,a in W))
    if any((U^a).bit_count()>1 for _,a in W):return
    weight=Counter(U^a for _,a in W)
    if s.kind=='match':
        @lru_cache(None)
        def go(used):
            i=used.bit_count()
            if i==n:return (0,0)
            best=None
            for j in bits(((U>>(i*n))&((1<<n)-1))&~used):
                sub=go(used|(1<<j))
                if sub is not None:
                    w=1<<(i*n+j);z=(weight[w]+sub[0],w|sub[1])
                    if best is None or z<best:best=z
            return best
        return go(0)[1]
    Q=[(0,0,0)];done=set()
    while Q:
        cost,i,w=heapq.heappop(Q)
        if i in done:continue
        done.add(i)
        if i==n-1:return w
        for j in bits((U>>(i*n))&((1<<n)-1)):
            e=1<<(i*n+j)
            heapq.heappush(Q,(cost+weight[e],j,w|e))
def columns(s):return [sum(1<<i for i,(x,_) in enumerate(s.rows) if x>>j&1) for j in range(s.p)]
def improved(s):
    col=columns(s);fail={};ok={}
    def rec(B,r):
        if fail.get(B,-1)>=r:return
        if B in ok and ok[B][0]<=r:return ok[B][1]
        a=s.obj(B)
        if a:return [a]
        seen=set()
        if r:
            for _,j,x,y in sorted((abs((B&c).bit_count()*2-B.bit_count()),j,B&~c,B&c) for j,c in enumerate(col) if B&c and B&~c):
                if min(x,y) in seen:continue
                seen.add(min(x,y))
                rev=x.bit_count()<y.bit_count()
                L=rec(y if rev else x,r-1)
                if not L:continue
                H=rec(x if rev else y,r-1)
                if H:
                    a=[j,H,L] if rev else [j,L,H]
                    ok[B]=r,a
                    return a
        fail[B]=r
    for r in range(s.p+1):
        a=rec(s.full,r)
        if a:return a
def decide(s,arm):
    if arm=='enhanced':return improved(s),'enhanced'
    V=s.full
    if s.obj(V):return [s.obj(V)],'constant'
    off=[];sign=[]
    for a in columns(s):
        b=V^a;flip=False
        if a.bit_count()>b.bit_count():a,b=b,a;flip=True
        if a and not s.obj(a):
            if not s.obj(b):return improved(s),'fallback'
            a=b;flip=not flip
        off.append(a);sign.append(flip)
    def tree(L,w):
        a=[w]
        for j in reversed(L):
            f=[s.obj(off[j])]
            a=[j,f,a] if sign[j] else [j,a,f]
        return a
    if arm=='cost' and all(not c or c.bit_count()==1 for c in off):
        w=costed(s,off)
        if w:
            L=[off.index(1<<i) for i,(x,a) in enumerate(s.rows) if w&~a]
            return tree(L,w),'special'
    @lru_cache(None)
    def cover(B):
        if not B:return ([],s.obj(1))
        w=s.obj(B)
        if w:return ([],w)
        C=s.shrink(B);best=None
        for j,a in enumerate(off):
            if C&a:
                L,w=cover(B&~a)
                if best is None or len(L)+1<len(best[0]):best=[j]+L,w
        return best
    return tree(*cover(V)),'cover'
def run(D,arm):
    if arm in ('dp','recursive'):return solve(D,arm)[0],arm
    s=Solver(D);b=s.initial()
    if b:return ['no',b],'impossible'
    r,h=decide(s,arm)
    return ['tree',r],h
if __name__=='__main__':
    G=[('main',dict(bank())),('stress',dict(stress())),('further',dict(more()))]
    dump('further',G[2][1]);out={};times={}
    for g,tasks in G:
        for i,(name,D) in enumerate(tasks.items()):
            score=set()
            for rep in range(3):
                a=['dp','enhanced','recursive','reduce','cost'];j=(i+2*rep)%5
                for arm in a[j:]+a[:j]:
                    key=name+':'+arm
                    t=ns();r,h=run(D,arm);u=ns();k=check(D,r);v=ns()
                    score.add(k)
                    times.setdefault(key,[]).append([u-t,v-u])
                    item=[g,h,k,r]
                    assert out.setdefault(key,item)==item
            assert len(score)==1
        print(g,'done',flush=True)
    dump('second',out);dump('second_time',times)
