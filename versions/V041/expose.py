from engine import *
import json,resource
@cache
def good(g,k):
    return any(a!=i.bit_count()%2 for i,a in enumerate(g)) and len(prune(g,tuple(range(k)))[1])==k
@cache
def covers(edges):
    if not edges:return (0,)
    edge=min(edges,key=int.bit_count);answers=set()
    while edge:
        bit=edge&-edge;edge-=bit
        for s in covers(tuple(e for e in edges if not e&bit)):answers.add(s|bit)
    return tuple(sorted(s for s in answers if not any(t!=s and t&s==t for t in answers)))
def candidates(F,method):
    result=set();count=0
    for k in (2,3):
      for G in combinations(range(7),k):
        O,R=split(F,G)
        if len(set(R))<=2:continue
        n=len(O)
        def emit(mask,y,g):
            nonlocal count
            count+=1
            A=tuple(j for j in range(n) if mask>>j&1)
            X=tuple(O[j] for j in A)
            Y=tuple(y>>j&1 for j in A)
            V=tuple(O[j] for j in range(n) if j not in A)
            if len(V)<2:return
            # relevant outside variables across both representatives
            used=set()
            for r in (R[0],R[g.index(1)]):
                h=bytes(a for i,a in enumerate(r) if (i^y)&mask==0)
                used.update(prune(h,V)[1])
            if len(used)>=2:result.add((G,X,Y,g))
        if method=='cover':
            colors=[bytes(a^c[0] for a in c) for c in zip(*R)]
            for y,g in enumerate(colors):
                if not good(g,k):continue
                edges=tuple(sorted(y^i for i,h in enumerate(colors) if any(h) and h!=g))
                for mask in covers(edges):emit(mask,y,g)
        else:
            for mask in range(1,1<<n):
                if mask.bit_count()>n-2:continue
                for y in range(1<<n):
                    if y&~mask:continue
                    count+=1
                    cols=[i for i in range(1<<n) if (i^y)&mask==0]
                    A=[bytes(r[i] for i in cols) for r in R]
                    if len(set(A))==2:
                        g=bytes(a!=A[0] for a in A)
                        if good(g,k):emit(mask,y,g)
    return result,count
def choose(A,w):
    return min(((sum(w[i] for i in X),G,X,Y,g) for G,X,Y,g in A),default=None)
def policy(F,w,q):
    _,G,X,Y,g=q
    def raw(a,V):return solve(a,tuple(w[i] for i in V),'raw')[0]
    V=tuple(range(7));a=F;penalty=0
    for j,(i,y) in enumerate(zip(X,Y)):
        O,R=split(a,(V.index(i),));V=tuple(V[k] for k in O)
        if not j:first=w[i]+max(raw(b,V) for b in R)
        penalty=max(penalty,sum(w[t] for t in X[:j+1])+raw(R[1-y],V))
        a=R[y]
    O,R=split(a,tuple(V.index(i) for i in G));V=tuple(V[k] for k in O)
    assert len(set(R))==2 and bytes(x!=R[0] for x in R)==g
    return first,max(penalty,q[0]+raw(g,G)+max(raw(r,V) for r in set(R)))
if __name__=='__main__':
 t=perf_counter();tables=json.load(open('tables.json'))
 opt={(s,sum(w)):R[0][0] for s,w,b,R,*_ in map(json.loads,open('results.jsonl'))}
 z={};out={}
 for s,T in tables.items():
    F=bytes(T);a=perf_counter();A,ca=candidates(F,'cover');b=perf_counter();B,cb=candidates(F,'direct');c=perf_counter()
    out[s]=[b-a,c-b,len(A),len(B),ca,cb,[]]
    for w in [(1,)*7,(1,2,3,4,1,2,3)]:
        H=z.setdefault((s[:3],sum(w)),Counter());H['cover']+=b-a;H['direct']+=c-b
        q=choose(A,w);assert q==choose(B,w)
        if q:
            start=perf_counter();u,v=policy(F,w,q);dt=perf_counter()-start;d=opt[s,sum(w)]
            assert d<=u<=v
            H['found']+=1;H['firstOK']+=u==d;H['policyOK']+=v==d;H['policyTime']+=dt
            H['fix'+str(len(q[1+1]))]+=1
            out[s][-1].append([list(q[:-1])+[list(q[-1])],d,u,v,dt])
        else:out[s][-1].append(None)
 for k,v in z.items():print(k,v)
 json.dump(out,open('expose.json','w'));print(covers.cache_info(),perf_counter()-t,resource.getrusage(0).ru_maxrss)
