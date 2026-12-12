from bank import *
from collections import Counter
def bits(w):
    while w:
        a=w&-w;yield a.bit_length()-1;w-=a
def low(w):return (w&-w).bit_length()-1
def compile_rows(D):
    b,p,m,r=D;N=len(r);V=(1<<N)-1
    A=[sum(1<<x for x,z in enumerate(r) if z>>i&1) for i in range(m)]
    return p,V,A
def catalogue(D):
    b,p,_,R=D
    if b==2:
        P=[0]
        for i in range(p):
            t=sum(1<<x for x in range(len(R)) if x>>i&1)
            P.extend([v^t for v in P])
        return P,list(range(len(P)))
    X=trits(p);P=[0];U=[0]
    for i,j,s,t in questions(p):
        P.append(sum(1<<k for k,x in enumerate(X) if x[i]+s*x[j]>=t));U.append((1<<i)|(1<<j))
    return P,U
def algebra(S,i,j,A,p):
    if S&~(A[i]|A[j]):return
    B={}
    for x in bits(S&(A[i]^A[j])):
        w=x|(1<<p);y=1-(A[i]>>x&1)
        while w:
            h=w.bit_length()-1
            if h not in B:B[h]=w,y;break
            a,b=B[h];w^=a;y^=b
        else:
            if y:return
    z=0
    for h in sorted(B):
        a,b=B[h]
        if parity(a,z)!=b:z|=1<<h
    return [z&((1<<p)-1),j,i] if z>>p else [z,i,j]
def scan(S,A,P,tests,K):
    for q in tests:
        K['child_tests']+=1
        L=S&~P[q];R=S&P[q]
        a=next((i for i,z in enumerate(A) if not L&~z),None)
        if a is not None:
            b=next((i for i,z in enumerate(A) if not R&~z),None)
            if b is not None:return [q,a,b]
def branch(D,M,P,U,arm):
    p,V,A=M;K=Counter();log=[]
    def done(a):return dict(plan=a,cost=dict(K),log=log)
    H=len(P);tests=range(H)
    if arm=='ordinary':tests=[q for q,w in enumerate(U) if w.bit_count()<=1]
    f=scan(V,A,P,tests,K)
    if f:return done([0,f,f])
    pairs=list(combinations(range(len(A)),2))
    if arm in ('packed','ordinary'):
        for q in tests:
            if not q:continue
            K['roots']+=1
            a=scan(V^P[q],A,P,tests,K)
            if a:
                b=scan(P[q],A,P,tests,K)
                if b:return done([q,a,b])
        return done(None)
    R=(1<<H)-2;allq=R+1
    T=P if D[0]==2 else [sum(1<<q for q,z in enumerate(P) if z>>x&1) for x in range(len(D[3]))]
    B=[t|((allq^t)<<H) for t in T];both=(1<<(2*H))-1
    learn=arm in ('learn','hybrid')
    active=[[R]*len(pairs) for _ in range(2)]
    if arm in ('screen','hybrid'):
        for k,(i,j) in enumerate(pairs):
            left=right=R
            for x in bits(V&~(A[i]|A[j])):
                K['coverage_rows']+=1
                left&=T[x];right&=~T[x]
                if not (left|right):break
            active[0][k]=left;active[1][k]=right
    def fit(S,k,q,b):
        i,j=pairs[k];K['fits']+=1
        if arm=='algebra' and D[0]==2:return algebra(S,i,j,A,p)
        fail=S&~(A[i]|A[j])
        if fail:
            if not learn:return
            tag=fail&-fail
        else:
            avail=both;tag=0
            for x in bits(S&(A[i]^A[j])):
                K['rows']+=1
                new=avail&(B[x] if A[j]>>x&1 else ~B[x])
                if learn and new!=avail:tag|=1<<x
                avail=new
                if not new:break
            if avail:
                z=low(avail)
                return [z,i,j] if z<H else [z-H,j,i]
            if not learn:return
        # The same bad subset rules out every side containing it.
        z=o=R
        for x in bits(tag):z&=~T[x];o&=T[x]
        assert (z,o)[b]>>q&1
        K['conflicts']+=1
        K['future']+=sum((active[d][k]&s&~((2<<q)-1)).bit_count() for d,s in enumerate((z,o)))
        log.append([q,b,k,tag,z,o])
        active[0][k]&=~z;active[1][k]&=~o
    def domain():
        l=r=0
        for a in active[0]:l|=a
        for a in active[1]:r|=a
        return l&r
    remaining=domain()
    while remaining:
        q=low(remaining);remaining-=1<<q;K['roots']+=1
        if arm=='common':
            for k in range(len(pairs)):
                l=fit(V^P[q],k,q,0)
                if l:
                    r=fit(P[q],k,q,1)
                    if r:return done([q,l,r])
        else:
            children=[]
            for b,S in enumerate((V^P[q],P[q])):
                a=None
                for k,w in enumerate(active[b]):
                    if w>>q&1:
                        a=fit(S,k,q,b)
                        if a:break
                if not a:break
                children.append(a)
            if len(children)==2:return done([q]+children)
        if learn:remaining&=domain()
    return done(None)
