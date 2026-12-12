from bank import *
from collections import Counter
from time import perf_counter
def enum(D):
    p,m,Y=D;N=len(Y);V=(1<<N)-1
    P=[sum((bin(x&q).count('1')%2)<<x for x in range(N)) for q in range(N)]
    bad=[sum(1<<x for x,w in enumerate(Y) if not w>>j&1) for j in range(m)]
    def opts(S):
        return [i for i,f in enumerate(bad) if not S&f]
    def child(S):
        A=[0]*m
        for v in P:
            l=S&~v;r=S&v
            a=opts(l)
            if not a:continue
            b=opts(r)
            if not b:continue
            for i in a:A[i]|=l
            for j in b:A[j]|=r
        return A
    Q=[];W=[0]*m
    for q in range(1,N):
        L=child(V^P[q])
        if any(L):
            R=child(P[q])
            if any(R):
                Q.append(q)
                W=[w|l|r for w,l,r in zip(W,L,R)]
    support=[sum(1<<i for i,w in enumerate(W) if w>>x&1) for x in range(N)]
    return [Q,support]
def check():
    I=read('inputs');F=read('support');R=read('plans');A={};K=Counter()
    for k,D in I.items():
        Q,W=A[k]=enum(D);p,m,Y=D
        assert F[k+':hall'][:2]==F[k+':flow'][:2]
        for a,b,c,d in zip(W,F[k+':hall'][0],F[k+':interval'][0],Y):
            assert a&b==a and b&c==b and c&d==c
        for arm in ('packed','screen','hybrid','interval','hall','flow','lookup'):
            h=R[k+':'+arm];z=h['plan'];K['records']+=1
            assert bool(z)==(bool(Q) or arm=='lookup')
            if z:
                if arm!='lookup':
                    q,l,r=z;assert not q or q in Q
                    assert h['reads']==max(bin(q|v[0]).count('1') for v in [l,r])
                for x,s in enumerate(Y):
                    if arm=='lookup':ans=z[x]
                    else:
                        t=(l,r)[dot(x,q)];ans=t[1+dot(x,t[0])]
                    assert s>>ans&1;K['rows']+=1
    write('exact',A);print(K)
def partitions():
    E=list(combinations(range(8),2));K=Counter();W={}
    def visit(X,L):
        if X:
            a=min(X)
            for y in sorted(X-{a}):visit(X-{a,y},L+[(a,y)])
        else:
            roots=[q for q in range(1,8) if all(dot(x^y,q)==0 for x,y in L)]
            K[len(roots)]+=1
            Y=[sum(1<<i for i,e in enumerate(L) if x in e) for x in range(8)]
            assert enum([3,4,Y])[0]==roots
            W[str(len(W))]=[L,roots]
    visit(set(range(8)),[]);write('partitions',W);print('pair partitions',K)
if __name__=='__main__':
    t=perf_counter();check();partitions();print('seconds',perf_counter()-t)
