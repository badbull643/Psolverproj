from engine import *
import json,resource
# B low k bits. Outside decisions can precede summary acquisition.
# Once started, finish current coarsened row ID before touching outside.
def experiment(w,k):
 n=len(w);z=Counter();ex={};G=tuple(range(k))
 @cache
 def raw(f,V):
    if len(set(f))==1:return 0
    return min(w[i]+max(raw(a,V[:j]+V[j+1:]) for a in split(f,(j,))[1]) for j,i in enumerate(V))
 @cache
 def atomic(f,V):
    O,R=split(f,G)
    if len(set(R))==1:return raw(R[0],V[k:])
    @cache
    def finish(X,J):
        if len({R[x] for x in X})==1:return raw(R[X[0]],V[k:])
        return min(w[i]+max(finish(tuple(x for x in X if (x>>i&1)==a),J-{i}) for a in [0,1]) for i in J)
    buy=finish(tuple(range(1<<k)),frozenset(G))
    return min([buy]+[w[i]+max(atomic(a,V[:j]+V[j+1:]) for a in split(f,(j,))[1]) for j,i in enumerate(V) if j>=k])
 for m in range(0,1<<(1<<n),2):
    f=bytes(m>>x&1 for x in range(1<<n));V=tuple(range(n))
    a=raw(f,V);d=atomic(f,V);r=len(set(split(f,G)[1]));z['n'+str(r)]+=1
    assert a<=d and (r>2 or a==d)
    if a<d:
        z['loss'+str(r)]+=1;ex.setdefault(r,[m,a,d])
 print(w,k,z,ex,flush=True)
 raw.cache_clear();atomic.cache_clear()
t=perf_counter()
for w in [(1,1,1,1),(1,2,3,4)]:
 for k in [2,3]:experiment(w,k)
print(perf_counter()-t,resource.getrusage(0).ru_maxrss)
