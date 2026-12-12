from engine import *
def first(C,b,w):
    # raw states indexed by assignments, valid[i] holds all x violating row i
    n=len(C);m=max(C).bit_length();N=1<<n;U=(1<<N)-1
    V=[0]*m;Q=[0]*n
    for x in range(N):
        y=b
        for j,v in enumerate(C):
            if x>>j&1:Q[j]|=1<<x;y^=v
        for i in range(m):
            if y>>i&1:V[i]|=1<<x
    @cache
    def rec(X,I):
        if any(I>>i&1 and X&v==X for i,v in enumerate(V)):return 0
        return min(w[j]+max(rec(X&q,I),rec(X&~q,I)) for j,q in enumerate(Q) if X&q and X&~q)
    allrows=(1<<m)-1
    v=rec(U,allrows);results=[]
    for I in range(1,1<<(m-1)):
        H=[j for j,c in enumerate(C) if (I&c).bit_count()%2];price=sum(w[j] for j in H)
        groups=[(b&I).bit_count()%2,U]
        states=[groups]
        for j in H:states=[(z^a,X&mask) for z,X in states for a,mask in enumerate((~Q[j],Q[j]))]
        keep=price+max(rec(X,allrows) for z,X in states)
        drop=price+max(rec(X,I if z else I^allrows) for z,X in states)
        results.append([I,H,keep,drop])
    assert min(r[2] for r in results)==v
    rec.cache_clear()
    return [v,min(r[3] for r in results),results]
