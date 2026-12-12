"""Finite reference by leaf intersections. No calls to any tree fitter."""
from bank import load,save
import itertools as it, time
from collections import Counter
def indices(s):
    while s:
        a=s&-s;yield a.bit_length()-1;s^=a
def ref(D):
    b,p,n,Y=D;N=len(Y)
    X=[tuple(x//2**i%2 for i in range(p)) for x in range(N)] if b==2 else list(it.product(range(3),repeat=p))
    assert len(X)==N
    C=[sum(row[i]<<x for x,row in enumerate(X)) for i in range(p)] if b==2 else []
    P=[0];U=[0]
    if b==2:
        for q in range(1,1<<p):
            P.append(sum((bin(x&q).count('1')%2)<<x for x in range(N)));U.append(q)
    else:
        def push(rows,j):
            P.append(sum(1<<x for x in rows));U.append(j)
        for i in range(p):
            for t in [0,1]:push([x for x,r in enumerate(X) if r[i]>t],1<<i)
        for i,j in it.combinations(range(p),2):
            for f in (int.__sub__,int.__add__):
                vals=[f(r[i],r[j]) for r in X]
                for t in sorted(set(vals))[:-1]:push([x for x,z in enumerate(vals) if z>t],(1<<i)|(1<<j))
    V=(1<<N)-1
    deny=[sum(1<<x for x,z in enumerate(Y) if not (z>>i&1)) for i in range(n)]
    return V,P,U,deny
def reference(D,R,k,C):
    b,p,n,Y=D;V,P,U,F=ref(D);Q=range(len(P));m=1<<n
    pairs=list(it.combinations(range(n),2))
    def allowed(S):
        w=0
        for i,a in enumerate(F):
            if not a&S:w|=1<<i
        return w
    fixed=min((z.bit_count() for z in range(1,m) if all(z&t for t in Y)),default=None)
    costs=[p+1]*(n+1);sides=[0,0];joint=0;ordok=False
    def options(s,q):
        # Cost for each permitted label set, and single-coordinate feasibility.
        co=[p+1]*m;o=False
        for h in Q:
            a=allowed(s&~P[h])
            if not a:continue
            d=allowed(s&P[h])
            if not d:continue
            c=(U[q]|U[h]).bit_count()
            if U[h].bit_count()<=1:o=True
            for i in indices(a):
                for j in indices(d):
                    l=(1<<i)|(1<<j)
                    if co[l]>c:co[l]=c
        for mask in range(1,m):
            for i in indices(mask):
                z=co[mask^(1<<i)]
                if z<co[mask]:co[mask]=z
        return co,o
    for q in Q:
        a,ol=options(V^P[q],q);d,or_=options(P[q],q)
        if q:
            if a[-1]<=p:sides[0]|=1<<q
            if d[-1]<=p:sides[1]|=1<<q
            if a[-1]<=p and d[-1]<=p:joint|=1<<q
        if ol and or_ and U[q].bit_count()<=1:ordok=True
        for mask in range(1,m):
            l=mask.bit_count()
            costs[l]=min(costs[l],max(a[mask],d[mask]))
    assert joint==sides[0]&sides[1]
    best=next((z for z in range(1,m.bit_length()) if costs[z]<=p),None)
    for arm,r in R.items():
        a=r['plan'];C['plans']+=1
        ok=bool(fixed) if arm=='lookup' else ordok if arm=='ordinary' else bool(best and best<=2) if arm=='common' else bool(best)
        assert ok==bool(a),(k,arm,ok,a)
        if a:
            for x,row in enumerate(Y):
                if arm=='lookup':i=a[x]
                else:
                    q,l,r0=a;h,i,j=(l,r0)[P[q]>>x&1]
                    if P[h]>>x&1:i=j
                assert 0<=i<n and row>>i&1
                C['valid_rows']+=1
            if arm!='lookup':
                assert r['reads']==max((U[q]|U[l[0]]).bit_count(),(U[q]|U[r0[0]]).bit_count())
                assert r['reads']>=costs[-1]
                if arm=='common':assert len(set(l[1:]+r0[1:]))<=2
                if arm=='ordinary':assert all(U[t].bit_count()<=1 for t in (q,l[0],r0[0]))
        for q,b0,idx,tag,z,o in r['log']:
            i,j=pairs[idx]
            assert tag and tag&~(P[q] if b0 else V^P[q])==0
            assert all(((tag&~s&F[i]) or (tag&s&F[j])) and ((tag&~s&F[j]) or (tag&s&F[i])) for s in P)
            assert z==sum(1<<h for h in Q if h and not tag&P[h])
            assert o==sum(1<<h for h in Q if h and not tag&~P[h])
            C['conflicts']+=1
    return dict(cover=fixed,minimum=best,reads=[a if a<=p else None for a in costs[1:]],sides=sides,joint=joint,ordinary=ordok)
def checkgate(k,D,G,C):
    p,m,Y=D;N=1<<p
    X=[x for x,z in enumerate(Y) if z!=3]
    L=[sum((bin((x|N)&a).count('1')%2)<<x for x in X) for a in range(2*N)]
    y=sum(1<<x for x in X if Y[x]==2)
    aff=set(L);prod=[a&b for a,b in it.combinations(L[:N],2)]
    gate=y in aff or any((y^z) in aff for z in prod)
    basis={}
    def reduce(v):
        while v and v&-v in basis:v^=basis[v&-v]
        return v
    E=L[:0]+[L[N]]+[L[1<<i] for i in range(p)]+[L[1<<i]&L[1<<j] for i,j in it.combinations(range(p),2)]
    for w in E:
        v=reduce(w)
        if v:basis[v&-v]=v
    for arm,r in G.items():
        a=r['answer'];C['gates']+=1
        assert bool(a)==(not reduce(y) if arm=='quad' else gate)
        if a:
            if a[0]=='const':assert all(z>>a[1]&1 for z in Y)
            else:
                t,i,j,c,u,v=a;val=L[c%(2*N)]^(L[u]&L[v])
                if t=='quad':
                    for h,s in enumerate(E[1+p:],1+p):
                        if c>>h&1:val^=s
                assert i==0 and j==1 and val==y
    for i,j,why,v,*_ in G['first']['proof']:
        if why=='blocked':assert all((v&e).bit_count()%2==0 for e in E) and (v&y).bit_count()%2==1
        else:
            z=0
            for h,col in enumerate(E[1:1+p]+E[:1]+E[1+p:]):
                if v>>h&1:z^=col
            assert z==y
            if why=='unique':assert len(basis)==len(E)
if __name__=='__main__':
    from run import regression,gate
    t=time.perf_counter();C=Counter()
    for name,I in [('trial',load('tasks')),('old',dict(regression()))]:
        R=load(name);arms=set(h.split(':')[1] for h in R)
        Z={k:reference(D,{a:R[k+':'+a] for a in arms},k,C) for k,D in I.items()}
        if name=='old':
            for k,h in load('inherited/audit').items():
                assert h['tree']==bool(Z[k]['minimum'])
                assert (h['category'] in ['one','constant','affine'])==bool(Z[k]['minimum'] and Z[k]['minimum']<=2)
        save('check_'+name,Z)
    R=load('gate')
    for k,D in load('partial').items():checkgate(k,D,{h:R[k+':'+h] for h in ['first','direct','guided','quad']},C)
    D=load('inherited/exception')['D'];g={h:gate(D,h)[0] for h in ['first','direct','guided','quad']}
    checkgate('old_exception',D,g,C);assert g['first']['answer'] and g['first']['proof'][0][2]=='fallback'
    print(C,'seconds',time.perf_counter()-t)
