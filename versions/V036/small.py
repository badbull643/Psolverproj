from functools import cache
import time,json,resource
from collections import Counter
def reduce(x,T):
    for a in T:x=min(x,x^a)
    return x
def extend(T,z):
    v=reduce(z,T)
    return tuple(sorted([min(x,x^v) for x in T]+[v],reverse=True))
def lengths(A):
    L={0:0}
    for u in A:
        for v,d in list(L.items()):
            if L.get(u^v,999)>d+1:L[u^v]=d+1
    return L
def solve(G,n,depth,budget,arm,allroots=True):
    t=time.perf_counter();C=Counter()
    @cache
    def go(T,d,B):
        C['states']+=1
        if C['states']%128==0 and time.perf_counter()-t>30:raise TimeoutError()
        R=[[reduce(x,T) for x in A] for A in G]
        if all(1 in A for A in R):return [A.index(1) for A in R]
        if not d or not B:return None
        U=[A for A in R if 1 not in A];limit=1<<(d-1)
        D=[lengths(A) for A in U]
        if any(L[1]>2*limit for L in D):return None
        pool={};cost={0:0}
        for x in range(1,1<<n):
            q=reduce(2*x,T)>>1
            z=x.bit_count()
            if q and (z<cost.get(q,999)):
                pool[q]=x;cost[q]=z
        roots={}
        for q,x in sorted(pool.items(),key=lambda p:(cost[p[0]],p[1])):
            w=cost[q]
            if w>B or arm=='coord' and w>1:break
            if any(L[1]>limit and max(L.get(q*2,999),L.get(q*2+1,999))>limit for L in D):continue
            C['tries']+=1
            if not T:C['root']+=1
            if arm=='bound':
                fail=False
                for A in U:
                    F=[v for v in A if min(cost[v>>1],cost[(v>>1)^q])<=B-w]
                    if len(F)==len(A):continue
                    L=lengths(F)
                    if L.get(1,999)>limit and max(L.get(q*2,999),L.get(q*2+1,999))>limit:
                        fail=True;break
                if fail:
                    C['pruned']+=1
                    if not T:C['rootpruned']+=1
                    continue
            l=go(extend(T,x*2),d-1,B-w)
            if l is None:continue
            r=go(extend(T,2*x+1),d-1,B-w)
            if r is None:continue
            tree={'q':x,'children':[l,r]}
            if T or not allroots:return tree
            roots[x]=tree
        return roots or None
    try:ans=go((),depth,budget)
    except TimeoutError:ans='timeout'
    go.cache_clear()
    return [ans,dict(C),time.perf_counter()-t]
def optimum(G,n,d):
    log=[]
    for B in range(1,n*d+1):
        a,c,t=solve(G,n,d,B,'bound',False)
        log.append([c,t])
        if a is not None:
            assert a!='timeout'
            return [B,log]
    raise ValueError
if __name__=='__main__':
    start=time.perf_counter()
    S=json.load(open('small.json'));targets=json.load(open('targets.json'))
    print('read',time.perf_counter()-start)
    with open('decisions.jsonl','w') as f:
        for j,(s,(n,G)) in enumerate(S.items()):
            old=s in targets
            d=min(n,targets[s][3]+1) if old else (len(G[0])-1).bit_length()+1
            slack=all(lengths(A)[1]<=1<<(d-1) for A in G)
            B,log=optimum(G,n,d)
            if old:assert B==targets[s][5]
            row=dict(name=s,d=d,B=B,slack=slack,discovery=log)
            for arm in (['plain','bound','coord'] if j%2 else ['bound','plain','coord']):
                row[arm]=[solve(G,n,d,b,arm) for b in (B-1,B)]
            print(json.dumps(row),file=f,flush=True)
            if j%10==0:print(j,s,time.perf_counter()-start,flush=True)
    print('time rss',time.perf_counter()-start,resource.getrusage(0).ru_maxrss)
