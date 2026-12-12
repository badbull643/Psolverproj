from study import *
def det_check(E,M):
    # Determine the images of all reachable vertices. Multivalued inputs unsupported.
    V={0:0};again=True
    while again:
        again=False
        for x,a,y in E:
            if x not in V:continue
            z=M[a][V[x]].bit_length()-1
            if y not in V:V[y]=z;again=True
            elif V[y]!=z:return False
    assert len(V)==len({0}|{y for x,a,y in E})
    return True
def extended(r):
    E=r['U']['edges'];neg=r['M'][2:]
    assert all(t.bit_count()==1 for M in neg for A in M for t in A)
    pool=[()];tried=0
    for k in range(1,11):
        visited=set()
        for g in pool:
            reach={0}|{E[t][2] for t in g}
            for j,(x,a,y) in enumerate(E):
                if x not in reach or j in g:continue
                key=tuple(sorted(g+(j,)))
                if key in visited:continue
                visited.add(key);tried+=1
                H=[E[t] for t in key]
                if all(not det_check(H,D) for D in neg):
                    assert all(not eliminate(H,D) for D in neg)
                    return H,tried
                if tried>=10**6:return None,tried
        pool=sorted(visited)
    return None,tried
def apply(A,u):
    z=0
    for i in bits(u):z|=A[i]
    return z
def walktest(r):
    # Prefix is shared, then two suffixes go to the same product state.
    neg=r['M'][2];assert all(t>0 for row in neg for t in row)
    E=r['U']['edges'];n=len(r['U']['states'])
    adj=[[] for _ in range(n)]
    for x,a,y in E:adj[x].append((a,y))
    root=(0,1);P={root:''};q=[root]
    for x,u in q:
        for a,y in adj[x]:
            key=(y,apply(neg[a],u))
            if key not in P:P[key]=P[x,u]+'AB'[a];q.append(key)
    S={};identity=tuple(1<<i for i in range(len(neg[0])))
    for x in range(n):
        start=(x,identity);D={start:''};q=[start]
        for z,C in q:
            for a,y in adj[z]:
                K=tuple(apply(neg[a],t) for t in C)
                if (y,K) not in D:D[y,K]=D[z,C]+'AB'[a];q.append((y,K))
        S[x]=[[(A,w) for (z,A),w in D.items() if z==j] for j in range(n)]
    trials=0;best=None
    for (x,u),p in P.items():
        for z,bucket in enumerate(S[x]):
            for (A,a),(B,b) in it.combinations(bucket,2):
                trials+=1
                if not any(A[i]&B[i] for i in bits(u)):
                    v=[len(p)+len(a)+len(b),p,a,b,x,z]
                    if best is None or v<best:best=v
    return dict(prefixes=len(P),suffixes=sum(len(v) for D in S.values() for v in D),checks=trials,best=best)
if __name__=='__main__':
    X=load('test.json');out=[]
    t=now()
    for r in X:
        if not r['ok'] and all(h is None for h in r['U']['hom']):
            Q,c=extended(r);out.append([r['family'],r['index'],Q,c])
            print(r['family'],r['index'],len(Q) if Q else None,c)
    s=now()
    w=walktest(X[67]);print(w)
    save('extension_ns.json',[s-t,now()-s]);save('extension.json',[out,w])
