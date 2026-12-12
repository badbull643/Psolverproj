from bank import load,save
from itertools import combinations,permutations
from time import perf_counter
from collections import Counter
def scores(x):
    v={}
    for i,a in enumerate(x):
        v['raw',i,0]=a
        for j in range(2,5):v['mod',i,j]=a%j
    for i,j in combinations(range(len(x)),2):
        a=x[i];b=x[j]
        for op,y in zip(('add','sub','mul','distance','min','max'),(a+b,a-b,a*b,abs(b-a),sorted((a,b))[0],sorted((a,b))[1])):
            v[op,i,j]=y
        v['rem',i,j]=a-b*(a//b);v['rem',j,i]=b-a*(b//a)
    return v
def refs(X):
    D=[scores(x) for x in X];Q={}
    for f in D[0]:
        Q[f]=[(t,sum(1<<i for i,z in enumerate(D) if z[f]<=t)) for t in sorted({z[f] for z in D})[:-1]]
    return D,Q
def verify(k,D,R,ref,C):
    X,m,Y=D;L,Q=ref;V=(1<<len(X))-1;A=[sum(1<<x for x,z in enumerate(Y) if z>>i&1) for i in range(m)]
    def oracle(free):
        zones=set(A)
        for f,r in Q.items():
            if free or f[0]=='raw':
                for t,P in r:
                    for a,b in permutations(A,2):zones.add((a&P)|(b&~P))
        Z=sorted(zones,key=int.bit_count,reverse=True);cache={}
        def fit(S):
            if S not in cache:
                size=S.bit_count();cache[S]=False
                for w in Z:
                    if w.bit_count()<size:break
                    if not S&~w:cache[S]=True;break
            return cache[S]
        return fit
    fit=oracle(False);roots={};joint=False;sep=[]
    for f,r in Q.items():
        good=[t for t,s in r if fit(s) and fit(V^s)]
        if good:
            assert good==[t for t,s in r if good[0]<=t<=good[-1]]
            roots[str(f)]=good
            if f[0]=='raw':joint=True
        elif any(fit(s) for t,s in r) and any(fit(V^s) for t,s in r):
            sep.append(f)
    raw=joint or fit(V);ordinary=bool(roots) or fit(V)
    richer=oracle(True)
    free=richer(V) or any(richer(s) and richer(V^s) for r in Q.values() for t,s in r)
    for a in 'raw packed exhaust bisect coverage learn free lookup'.split():
        h=R[k+':'+a];plan=h['plan'];C['records']+=1
        assert bool(plan)==dict(raw=raw,free=free,lookup=True).get(a,ordinary),(k,a)
        if plan:
            if a!='lookup':
                q,l,r=plan
                for i,b in enumerate([q,l[0],r[0]]):
                    if b:
                        f=tuple(b[0]);assert f in Q and b[1] in dict(Q[f])
                        if a=='raw' or (i and a!='free'):assert f[0]=='raw'
                def holds(z,x):return not z or L[x][tuple(z[0])]<=z[1]
            for x,z in enumerate(Y):
                if a=='lookup':out=plan[x]
                else:
                    v,i,j=l if holds(q,x) else r;out=i if holds(v,x) else j
                assert 0<=out<m and z>>out&1
                C['checked_rows']+=1
        for f,t,b,w in h.get('cuts',[]):
            S=dict(Q[tuple(f)])[t]
            if b:S=V^S
            assert w and w&S==w and not fit(w)
            if a=='coverage':assert all(w&~(i|j) for i,j in combinations(A,2))
            C['cuts']+=1
    return dict(roots=roots,raw=raw,ordinary=ordinary,free=free,separate=sep)
if __name__=='__main__':
    I=load('inputs');R=load('plans');C=Counter();H={};Z={};t=perf_counter()
    for k,D in I.items():
        v=(len(D[0]),len(D[0][0]))
        if v not in H:H[v]=refs(D[0])
        Z[k]=verify(k,D,R,H[v],C)
    save('exact',Z);print(C,perf_counter()-t)
