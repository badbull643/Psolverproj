from bank import *
from functools import lru_cache
from collections import Counter
from time import perf_counter_ns as ns
def trees(k,H):
    p=k+2;N=1<<p;W=1<<k;V=(1<<N)-1
    def allowed(t):
        a=t&1;c=t>>1&1;x=t>>2
        if not a:return 1<<(x&1)
        if not c:return 1
        return (1<<int(x==W-1))|(0 if H>>x&1 else 4)
    deny=[sum(1<<x for x in range(N) if not (allowed(x)>>j&1)) for j in range(3)]
    Q=[sum(parity(x,y)<<x for x in range(N)) for y in range(1,N)]
    @lru_cache(None)
    def splits(S):
        low=S&-S
        return sorted({S&t for t in Q if not t&low and t&S}|{S&~t for t in Q if t&low and S&~t})
    @lru_cache(None)
    def dp(S,d):
        if any(not w&S for w in deny):return True
        if not d:return False
        return any(dp(L,d-1) and dp(S^L,d-1) for L in splits(S))
    return next(d for d in range(p+1) if dp(V,d)),dp.cache_info().misses
@lru_cache(None)
def spaces(k):
    # Generate all linear subspaces by adjoining a vector to an existing span.
    L={(0,)};Z=[]
    for dim in range(k+1):
        for S in L:Z.append((k-dim,sum(1<<((1<<k)-1-x) for x in S)))
        L={tuple(sorted(S+tuple(y^x for y in S))) for S in L for x in range(1,1<<k) if x not in S}
    return sorted(Z)
def formula(k,H):
    return 2+next((t for t,S in spaces(k) if not S&H),k)
def chromatic(k,E):
    back=[[u for u,v in E if v==i] for i in range(k)]
    def colour(A,n):
        i=len(A)
        if i==k:return True
        return any(colour(A+[j],n) for j in range(n) if all(A[u]!=j for u in back[i]))
    return next(n for n in range(1,k+1) if colour([],n))
if __name__=='__main__':
    Z={};G={};C=Counter();t=ns()
    for k in [2,3]:
        for H in range(1<<(1<<k)):
            d,n=trees(k,H);assert d==formula(k,H)
            Z[f'{k}_{H}']=[d,n];C[k,d]+=1
    print(C,'tree states',sum(n for d,n in Z.values()),'ms',(ns()-t)/1e6,flush=True)
    t=ns()
    for k in [2,3,4,5]:
        L=list(combinations(range(k),2))
        for m in range(1<<len(L)):
            E=[e for i,e in enumerate(L) if m>>i&1]
            H=sum(1<<(((1<<k)-1)^(1<<u)^(1<<v)) for u,v in E)
            n=chromatic(k,E);d=formula(k,H)
            assert d==2+(n-1).bit_length()
            if k<=4:
                q,r=Z[f'{k}_{H}'] if k<=3 else trees(k,H)
                assert q==d
            G[f'{k}_{m}']=[H,n,d]
        print('graphs through',k,len(G),'ms',(ns()-t)/1e6,flush=True)
    save('hole_results',Z);save('graph_results',G)
