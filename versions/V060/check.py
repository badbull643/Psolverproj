"""Score conventional root choices directly with world sets, without row-span reasoning."""
from data import *
from audit import exhaustive
def check(a,P):
    X,_=exhaustive(a);n=a['n'];m=len(X);Y=sum(X,[]);N=len(Y);U=(1<<N)-1
    B=[sum(1<<j for j,x in enumerate(Y) if x>>k&1) for k in range(n)]
    masks={1<<i:b for i,b in enumerate(B)}
    masks.update({(1<<i)|(1<<j):B[i]^B[j] for i,j in combinations(range(n),2)})
    I=[((1<<len(L))-1)<<(i*len(L)) for i,L in enumerate(X)]
    def loss(W):return W.bit_count()*sum(bool(W&v) for v in I)
    def key(q):
        A=masks[q];D=A^U;b=loss(A)+loss(D)
        c=min(loss(A&L)+loss(A&~L) for L in masks.values())+min(loss(D&L)+loss(D&~L) for L in masks.values())
        return abs(2*A.bit_count()-N),b,c
    K={q:key(q) for q in masks}
    for arm,ix in [('full',(0,)),('site',(1,)),('plan2',(2,1))]:
        q=min(K,key=lambda q:(tuple(K[q][i] for i in ix),q.bit_count(),q))
        assert P[arm]['sites'][0]['path'][0][0]==q
    return len(K)**2
if __name__=='__main__':
    t=now()
    print('root first/second masks',sum(check(a,p) for a,p in zip(read('inputs.json'),read('policies.json'),strict=True)))
    write('check_ns.json',now()-t)
