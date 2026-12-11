import json,time,resource,itertools
from functools import cache
from time import perf_counter as clock
from collections import Counter
def reduce_row(x,T):
    for y in T:x=min(x,x^y)
    return x
def add(T,x):
    x=reduce_row(x,T)
    if not x:return T
    return tuple(sorted([min(y,y^x) for y in T]+[x],reverse=True))
def span(A):
    t=()
    for a in A:t=add(t,a)
    return t
def subset(A):
    D={0:0}
    for x in A:
        for y,k in list(D.items()):
            z=x^y
            if D.get(z,10**9)>k+1:D[z]=k+1
    return D
def fixed(G):
    choices=[];first=[];short=[]
    for A in G:
        L=[]
        for k in range(1,len(A)+1):
            for I in itertools.combinations(range(len(A)),k):
                x=0
                for i in I:x^=A[i]
                if x==1:
                    T=span([A[i]>>1 for i in I])
                    if len(T)==k-1:L.append((T,I))
        choices.append(L);first+=list(L[0][0]);short.append([e for e in L if len(e[0])==len(L[0][0])])
    def best(C):
        return min((len(T),T,[I for B,I in P]) for P in itertools.product(*C) for T in [span([v for B,I in P for v in B])])
    return dict(individual=[len(L[0][0]) for L in choices],first=len(span(first)),local=best(short),joint=best(choices),counts=list(map(len,choices)))
def candidates(R,d):
    ok=None;lim=1<<(d-1)
    for A in R:
        D=subset(A)
        if D.get(1,10**9)<=lim:continue
        Q={x>>1 for x,k in D.items() if x%2==0 and x and k<=lim and D.get(x^1,10**9)<=lim}
        ok=Q if ok is None else ok&Q
        if not ok:break
    return ok
def lift(q,T):
    vals=[q]
    for v in T:vals += [w^(v>>1) for w in vals]
    return min(vals,key=lambda v:(v.bit_count(),v))
def solve(n,G,filtered,limit=None):
    start=clock();cnt=Counter();roots={};inf=10**9
    @cache
    def go(T,d):
        cnt['states']+=1
        if cnt['states']%512==0 and clock()-start>30:raise TimeoutError
        R=[[reduce_row(v,T) for v in A] for A in G]
        if all(1 in A for A in R):return 0,[A.index(1) for A in R]
        if not d:return inf,None
        ok=candidates(R,d) if filtered else None
        if ok is None:
            assert n<=6
            ok={x for x in range(1,1<<n) if reduce_row(2*x,T)>>1==x}
        if not T:roots[d]=len(ok)
        cnt['allowed']+=len(ok)
        best=inf;tree=None
        for q in sorted(ok):
            v=lift(q,T);w=v.bit_count()
            if w>=best:continue
            cnt['tested']+=1
            a,l=go(add(T,2*v),d-1)
            if a+w>=best:continue
            b,r=go(add(T,2*v+1),d-1)
            if w+max(a,b)<best:best=w+max(a,b);tree=dict(q=v,zero=l,one=r)
        return best,tree
    result={}
    try:
        for d in ([limit] if limit else range(n+1)):
            a,p=go((),d)
            if p is not None:
                result.update(depth=d,cost=a,tree=p)
                if d<n and not limit:
                    b,u=go((),d+1);result.update(extra=b,extra_tree=u)
                break
    except TimeoutError:result['timeout']=True
    result.update(roots=roots,counts=dict(cnt),seconds=clock()-start)
    go.cache_clear()
    return result
if __name__=='__main__':
    start=clock();D=json.load(open('inputs.json'));print('read',clock()-start)
    with open('raw.jsonl','w') as f:
        for j,(s,(n,G)) in enumerate(D.items()):
            t=clock();r={'name':s,'fixed':fixed(G)};r['fixed_t']=clock()-t
            for flag in ([True] if n>6 else [bool(j%2),not bool(j%2)]):
                r['filter' if flag else 'plain']=solve(n,G,flag,4 if n>6 else None)
            print(s,r['filter'].get('depth'),r['filter']['seconds'],r.get('plain',{}).get('seconds'),flush=True)
            print(json.dumps(r),file=f,flush=True)
    print('wall/rss',clock()-start,resource.getrusage(0).ru_maxrss)
