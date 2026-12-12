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
t=clock();cases=json.load(open('cases.json'));D={};stats=[]
for (s,C,b,I,w),line in zip(cases,open('initial.jsonl')):
    r=json.loads(line)
    if 'discard' not in r or r['rank'][0]==r['discard'][0]:continue
    D[s]=first(C,b,w);print(s,D[s][:2],r['discard'][0],flush=True)
rng=random.Random(3703)
for m in (6,7,8):
    L=[x for x in range(1,1<<m) if x.bit_count()%2==0]
    for j in range(400):
        while True:
            C=rng.sample(L,m-1)
            if len(span(C))==m-1:break
        w=[1]*len(C);a=solve(C,1,[(1<<m)-1],w)[0];d=discard(C,w)[0]
        stats.append([m,C,a,d])
        if a!=d:D['base'+str(len(stats)-1)]=first(C,1,w)
    print(m,sum(z[2]!=z[3] for z in stats if z[0]==m),flush=True)
print('strict',[(k,x[:2]) for k,x in D.items() if x[0]<x[1]][:15])
json.dump([D,stats],open('challenge.json','w'))
print(clock()-t,resource.getrusage(0).ru_maxrss)
