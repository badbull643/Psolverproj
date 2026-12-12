from bank import *
from audit import refs
from time import perf_counter
from collections import Counter
from fractions import Fraction
def base(D):
    X,m,R=D;L,Q=refs(X);V=(1<<len(X))-1
    A=[sum(1<<x for x,w in enumerate(R) if w>>i&1) for i in range(m)]
    zones=set(A)
    for f,rs in Q.items():
        if f[0]=='raw':
            for t,s in rs:
                for a,b in product(A,repeat=2):zones.add((s&a)|(b&~s))
    Z=sorted(zones,key=int.bit_count,reverse=True)
    def ok(S):
        for w in Z:
            if w.bit_count()<S.bit_count():return False
            if S&w==S:return True
        return False
    return L,Q,V,ok
def affine(D,r):
    X,m,R=D;L,Q,V,ok=base(D);n=max(x for x,y in X)
    # Independent projection reference via mediants of sorted slopes of actual point pairs.
    B=sorted({Fraction(v-x,y-w) for (x,y),(v,w) in combinations(X,2) if y!=w})
    S=[Fraction(-n)]+[Fraction(i.numerator+j.numerator,i.denominator+j.denominator) for i,j in zip(B,B[1:])]+[Fraction(n)]
    found=ok(V)
    for s in S:
        if found:break
        a,b=s.denominator,s.numerator
        ordered=sorted(range(len(X)),key=lambda i:a*X[i][0]+b*X[i][1])
        U=0
        for i in ordered[:-1]:
            U|=1<<i
            if not ok(U):break
            if ok(V^U):found=True;break
    assert found==bool(r['plan'])
    bound=None
    for a,b,w,z,h in r['trace']:
        assert w and z and not ok(w) and not ok(z)
        assert bound is None and Fraction(b,a)<B[0] or bound is not None and Fraction(b,a)>bound and not any(bound<s<=Fraction(b,a) for s in B)
        lo=[X[i] for i in range(len(X)) if w>>i&1];hi=[X[i] for i in range(len(X)) if z>>i&1]
        assert max(a*x+b*y for x,y in lo)<=min(a*x+b*y for x,y in hi)
        if bound is None:assert all(y>=v for x,y in lo for u,v in hi)
        else:assert max(x+bound*y for x,y in lo)<=min(x+bound*y for x,y in hi)
        if h is None:assert all(y<=v for x,y in lo for u,v in hi)
        else:
            bound=Fraction(*h)
            assert max(x+bound*y for x,y in lo)<=min(x+bound*y for x,y in hi)
            assert any(y>v and x+bound*y==u+bound*v for x,y in lo for u,v in hi)
    if not found:assert r['trace'][-1][-1] is None
    else:
        q,l,h=r['plan']
        for x,w in enumerate(R):
            t,i,j=l if not q or X[x][0]*q[0]+X[x][1]*q[1]<=q[2] else h
            assert w>>(i if not t or L[x][tuple(t[0])]<=t[1] else j)&1
def fresh(D,A,C):
    X,m,Y=D;L,Q,V,ok=base(D)
    feasible=ok(V) or any(ok(u) and ok(V^u) for vals in Q.values() for t,u in vals)
    for r in A:
        assert bool(r['plan'])==feasible
        if feasible:
            q,l,h=r['plan']
            for x,w in enumerate(Y):
                v,i,j=l if not q or L[x][tuple(q[0])]<=q[1] else h
                assert w>>(i if not v or L[x][tuple(v[0])]<=v[1] else j)&1
        for f,t,b,w in r['cuts']:
            s=dict(Q[tuple(f)])[t]
            assert w and w&(s if not b else V^s)==w and not ok(w)
            C['fresh_cuts']+=1
        C['fresh_records']+=1
if __name__=='__main__':
    t=perf_counter();C=Counter();R=load('confirm_results')
    for k,D in load('confirm_inputs').items():fresh(D,[R[k+':'+a] for a in ['bisect','learn','lazy']],C)
    R=load('coefficients')
    for k,D in load('inputs').items():
        if len(D[0][0])==2:
            r=R[k+':skip'];affine(D,r);C['affine']+=1;C['proofs']+=len(r['trace'])
    print(C,perf_counter()-t)
