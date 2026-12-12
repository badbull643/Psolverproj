from bank import grammar,value
from collections import Counter
from itertools import combinations
def low(v):return (v&-v).bit_length()-1
def bits(v):
    while v:
        b=v&-v;yield b.bit_length()-1;v-=b
def column(f,X):
    Y=[value(f,x) for x in X];G={}
    for x,v in enumerate(Y):G[v]=G.get(v,0)|(1<<x)
    Z=[];a=0
    for t in sorted(G)[:-1]:
        a|=G[t];Z.append((t,a))
    return Y,Z
def compile_all(X):
    return {f:column(f,X) for f in grammar(len(X[0]))}
def build(D,arm,pre=None):
    X,m,R=D;d=len(X[0]);V=(1<<len(X))-1
    A=[sum(1<<x for x,y in enumerate(R) if y>>i&1) for i in range(m)]
    K=Counter();fs=list(grammar(d))
    if arm=='raw':fs=fs[:d]
    G=pre if pre is not None else {}
    child=fs if arm=='free' else fs[:d]
    P=[0];F=[None]
    for f in child:
        if f not in G:G[f]=column(f,X);K['eval']+=len(X)
        for t,s in G[f][1]:P.append(s);F.append((f,t))
    n=len(P);M=(1<<n)-1;both=(1<<(2*n))-1
    if arm!='packed':
        U=[sum(1<<q for q,s in enumerate(P) if s>>x&1) for x in range(len(X))]
        B=[w|((M^w)<<n) for w in U]
    else:B=[]
    return X,A,V,K,fs,G,P,F,B,both
def solve(D,arm,pre=None):
    X,A,V,K,fs,G,P,F,B,both=D
    n=len(P);pairs=list(combinations(range(len(A)),2));learn=arm in ['learn','coverage'];cuts=[]
    def done(a):return dict(plan=a,cost=dict(K),cuts=cuts)
    def child(S,record=False):
        K['children']+=1
        for i,w in enumerate(A):
            if not S&~w:return [None,i,i],0
        if arm=='packed':
            for q,w in enumerate(P[1:],1):
                K['scans']+=1
                l=S&w;r=S&~w
                i=next((a for a,u in enumerate(A) if not l&~u),None)
                if i is not None:
                    j=next((a for a,u in enumerate(A) if not r&~u),None)
                    if j is not None:return [F[q],i,j],0
            return None,0
        W=0;complete=True
        for i,j in pairs:
            K['pairs']+=1
            deny=S&~(A[i]|A[j])
            if deny:
                if record:W|=deny&-deny
                continue
            if record and arm=='coverage':complete=False
            L=both;tag=0
            for x in bits(S&(A[i]^A[j])):
                K['rows']+=1
                z=L&(B[x] if A[i]>>x&1 else ~B[x])
                if record and arm=='learn' and z!=L:tag|=1<<x
                L=z
                if not L:break
            if L:
                q=low(L)
                return ([F[q],i,j] if q<n else [F[q-n],j,i]),0
            W|=tag
        return None,W if complete else 0
    a,_=child(V)
    if a:return done([None,a,a])
    for f in fs:
        K['features']+=1
        if f not in G and cuts:
            lo=None;hi=None;tmp={}
            for rec in cuts:
                K['projection_calls']+=1
                for x in bits(rec[-1]):
                    if x not in tmp:tmp[x]=value(f,X[x])
                vals=[tmp[x] for x in bits(rec[-1])]
                lo=max(lo,min(vals)) if lo is not None else min(vals)
                hi=min(hi,max(vals)) if hi is not None else max(vals)
                if lo>=hi:break
            if lo>=hi:
                K['lazy_pruned']+=1;K['eval']+=len(tmp);continue
            Y=[tmp[x] if x in tmp else value(f,row) for x,row in enumerate(X)]
            K['eval']+=len(X);bucket={}
            for x,v in enumerate(Y):bucket[v]=bucket.get(v,0)|(1<<x)
            acc=0;Z=[]
            for v in sorted(bucket)[:-1]:
                acc|=bucket[v]
                if lo<=v<hi:Z.append((v,acc))
            if not Z:continue
            l=0;r=len(Z)-1
        else:
            if f not in G:G[f]=column(f,X);K['eval']+=len(X)
            Y,Z=G[f]
            l=0;r=len(Z)-1
        if learn and f[0]=='raw' and l<=r:
            lo=Z[0][0];hi=max(Y)
            for rec in cuts:
                K['reuse']+=1
                vals=[Y[x] for x in bits(rec[-1])];K['projected']+=len(vals)
                lo=max(lo,min(vals));hi=min(hi,max(vals))
                if lo>=hi:break
            if lo>=hi:K['pruned']+=1;continue
            while Z[l][0]<lo:l+=1
            while Z[r][0]>=hi:r-=1
        while l<=r:
            j=l if arm in ['packed','exhaust'] else (l+r)//2
            t,S=Z[j];K['roots']+=1
            a,W=child(S,learn)
            if a:
                b,W=child(V^S,learn)
                if b:return done([(f,t),a,b])
            if W:
                cuts.append([f,t,int(bool(a)),W]);K['conflicts']+=1
            if arm in ['packed','exhaust']:l+=1
            elif a:
                l=j+1
                if W:
                    v=min(Y[x] for x in bits(W))
                    while l<=r and Z[l][0]<v:l+=1
            else:
                r=j-1
                if W:
                    v=max(Y[x] for x in bits(W))
                    while l<=r and Z[r][0]>=v:r-=1
    return done(None)
def check(D,a):
    X,m,R=D
    if not a:return -1,-1
    q,L,H=a
    def side(q,x):return q is None or value(q[0],x)<=q[1]
    for x,y in zip(X,R):
        h,i,j=L if side(q,x) else H
        assert y>>(i if side(h,x) else j)&1
    def price(t):
        C=set();z=0
        for a in (q,t):
            if a:
                op,i,j=a[0];C.add(i)
                if op not in ('raw','mod'):C.add(j)
                z+=int(op!='raw')
        return len(C),z
    return list(map(max,zip(price(L[0]),price(H[0]))))
