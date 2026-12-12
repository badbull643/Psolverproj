from functools import cache
from itertools import combinations
from time import perf_counter
from collections import Counter
@cache
def idx(n,G):
    O=tuple(i for i in range(n) if i not in G)
    def parts(S):return [sum(((a>>k)&1)<<i for k,i in enumerate(S)) for a in range(1<<len(S))]
    return O,tuple(tuple(a+b for b in parts(O)) for a in parts(G))
def split(f,G):
    O,M=idx(len(f).bit_length()-1,G)
    return O,tuple(bytes(f[i] for i in row) for row in M)
def prune(f,V):
    for j in reversed(range(len(V))):
        if f[:1<<j]==f[1<<j:2<<j]:
            O,(l,h)=split(f,(j,))
            if l==h:f=l;V=V[:j]+V[j+1:]
    return f,V
def full(f):
    # Top coefficient of real multilinear polynomial
    return sum(a if i.bit_count()%2 else -a for i,a in enumerate(f))!=0
def block(f,n,stats):
    for k in (2,3):
        if n<k+2:continue
        for G in combinations(range(n),k):
            stats['tests']+=1
            O,M=idx(n,G);R={};P=[]
            for row in M:
                a=bytes(f[i] for i in row)
                P.append(R.setdefault(a,len(R)))
                if len(R)>2:break
            if len(R)==2:return G,O,tuple(R),bytes(P)
def solve(F,w,mode,shortcut=True):
    start=perf_counter();stats=Counter()
    @cache
    def rec(f,V,enable):
        stats['states']+=1
        n=len(V)
        if not n:return 0,['out',f[0]]
        if shortcut and full(f):return sum(w[i] for i in V),['read',V,list(f)]
        b=block(f,n,stats) if enable else None
        if b:
            stats['found']+=1
            if n==len(rootV):stats['root']=1
        best=sum(w[i] for i in V)+1;plan=None
        def attempt(G,O,R,sub,price):
            nonlocal best,plan
            if price>=best:return
            W=tuple(V[j] for j in O)
            paths=[];v=0
            for a in R:
                l,h=rec(*prune(a,W),mode=='dyn')
                v=max(v,l)
                if price+v>=best:return
                paths.append(h)
            best=price+v;plan=['ask',tuple(V[j] for j in G),list(sub),*paths]
        if b:
            G,O,R,sub=b
            p,_=rec(sub,tuple(V[j] for j in G),False)
            attempt(G,O,R,sub,p)
        for j in (b[1] if b else range(n)):
            O,R=split(f,(j,))
            attempt((j,),O,R,b'\x00\x01',w[V[j]])
        return best,plan
    # A root-only block must persist under outside reads. Dropping it
    # there expands to all raw choices and is also exact.
    f,rootV=prune(F,tuple(range(len(w))))
    cost,tree=rec(f,rootV,mode!='raw')
    result=[cost,tree,dict(stats),perf_counter()-start]
    rec.cache_clear();return result
def fixed(F,w,lb):
    # DP over the set of positions already passed. For each order the
    # worst path can depend on the prefix valuation, so enumerate orders
    # with memoization of residual + remaining sequence.
    from itertools import permutations
    @cache
    def go(f,V,order):
        if not V:return 0
        j=order[0]
        if j not in V:return go(f,V,order[1:])
        O,R=split(f,(V.index(j),))
        W=tuple(V[k] for k in O)
        return w[j]+max(go(*prune(a,W),order[1:]) for a in R)
    f,V=prune(F,tuple(range(len(w))))
    if full(f):return sum(w[j] for j in V),V
    ans=(sum(w)+1,V)
    for p in permutations(V):
        ans=min(ans,(go(f,V,p),p))
        if ans[0]==lb:break
    go.cache_clear()
    return ans
