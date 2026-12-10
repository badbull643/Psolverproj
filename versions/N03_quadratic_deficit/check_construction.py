"""Independent exhaustive verification of anchor/probe construction on small graphs.
All graphs for M<=6, all extreme P/Q witnesses for larger listed cases.
Standard library only. Graphs encoded by edge bitmasks.
"""
from itertools import combinations


def partitions(n):
    def visit(a,b):
        if len(a)==n:
            yield tuple(a);return
        for x in range(b+1):
            yield from visit(a+[x],max(b,x+1))
    yield from visit([],0)


def check(M,a,b,full=False):
    h=a*b; assert M>=a+b+h
    V=range(M); X=set(range(a));Y=set(range(a,a+b));F=set(range(a+b,a+b+h))
    E=list(combinations(V,2)); eid={e:i for i,e in enumerate(E)};m=len(E);fullmask=(1<<m)-1
    def mask(es):return sum(1<<eid[tuple(sorted(e))] for e in es)
    A=[mask((x,f) for f in F) for x in sorted(X)]
    S=[mask((x,y) for x in X for y in Y)]+[mask((y,f) for f in F) for y in sorted(Y)]
    assert all(x.bit_count()==h for x in A+S)
    Qs={k:[] for k in range(2,M+1)}
    for p in partitions(M):
        k=len(set(p))+1
        if k<=M:Qs[k].append(mask(e for e in E if p[e[0]]!=p[e[1]]))
    countP=countQ=cube=0
    for k in range(2,M+1):
        Cs=[(set(C),mask(combinations(C,2))) for C in combinations(V,k)]
        K=[c for _,c in Cs];KX=[c for C,c in Cs if X<=C]
        Pmsgs=[[c&~s for c in KX] for s in S]
        def contains(z,terms):return any(z&c==c for c in terms)
        def Qmsg(z,s):return not contains(z&~s,K)
        def Pmsg(z,terms):return contains(z,terms)
        for z in K:
            H=all(Qmsg(z,s) for s in A)
            if H:assert all(Pmsg(z,L) for L in Pmsgs)
            countP+=1
        for z in Qs[k]:
            assert all(Qmsg(z,s) for s in A)
            assert not all(Pmsg(z,L) for L in Pmsgs)
            countQ+=1
        if full:
            # Compute all Q graphs via submask enumeration of maximal witnesses.
            Q=bytearray(1<<m)
            for q in Qs[k]:
                z=q
                while True:
                    Q[z]=1
                    if not z:break
                    z=(z-1)&q
            for z in range(1<<m):
                p=contains(z,K);q=bool(Q[z]);assert not(p and q)
                H=True
                for s in A:
                    v=Qmsg(z,s)
                    if H and q:assert v
                    H=H and v
                for L in Pmsgs:
                    v=Pmsg(z,L)
                    if H and p:assert v
                    H=H and v
                if H:assert not q # terminal Q:0
                cube+=1
    print(f'M={M}, a={a}, b={b}, h={h}, messages={a+b+2}: P extremes {countP}, Q extremes {countQ}, full-cube graph/k checks {cube}; PASS')

if __name__=='__main__':
    for M,a,b in [(3,1,1),(4,1,1),(5,1,2),(5,2,1),(6,1,2),(6,2,1),(7,1,3),(7,3,1),(8,2,2)]:
        check(M,a,b,full=M<=6)
