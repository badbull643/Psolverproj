"""Exact single-route live-state model; integer arithmetic, simple graphs.
See Stage32 supplement for scope and lifting proof. No DAG size claims.
"""
from itertools import combinations
from functools import lru_cache
from collections import deque
from time import monotonic
P=44529; Q=100000-P; SCALE=100000

def subsets(xs):
    xs=tuple(xs)
    for mask in range(1<<len(xs)):
        yield frozenset(x for i,x in enumerate(xs) if mask>>i&1)
@lru_cache(None)
def vertices(E): return frozenset(v for e in E for v in e)
def incident(E,A): return frozenset(e for e in E if A.intersection(e))
def delete(E,A): return E-incident(E,A)
@lru_cache(None)
def tau(E):
    if not E: return 0
    a,b=next(iter(E))
    return 1+min(tau(delete(E,{a})),tau(delete(E,{b})))
@lru_cache(None)
def lp2(E):
    # maximum matching of bipartite double cover = 2*vertex cover LP.
    adj={v:[] for v in vertices(E)}
    for a,b in E: adj[a].append(b); adj[b].append(a)
    match={}
    def aug(v,seen):
        for u in adj[v]:
            if u in seen: continue
            seen.add(u)
            if u not in match or aug(match[u],seen): match[u]=v; return True
        return False
    return sum(aug(v,set()) for v in adj)
@lru_cache(None)
def comps(E):
    remaining=set(vertices(E)); out=[]
    while remaining:
        A={min(remaining)}
        while True:
            B=A|set(vertices(incident(E,A)))
            if B==A: break
            A=B
        out.append(incident(E,A)); remaining-=A
    return tuple(out)
# live fact: ('f',D,J,c,h), instance ('i',E,b)
@lru_cache(None)
def info(s):
    if s[0]=='i': return vertices(s[1]),s[1],s[2],vertices(s[1]),s[2],frozenset(),frozenset()
    _,D,J,c,h=s
    T=vertices(D)-J
    Phi=vertices(incident(D,J))-J
    H=delete(D,J|Phi)
    return T,delete(D,J),c,vertices(H),c-len(Phi),J,Phi

@lru_cache(None)
def safe_subgraphs(E,b):
    return tuple((D,tau(D)) for D in subsets(sorted(E)) if tau(D)>b)

def leaf(s): return (s[0]=='i' and lp2(s[1])>2*s[2]) or (s[0]=='f' and not vertices(s[1]) and s[4]==0 and s[3]<0)

def search(G,I,t,m,empty_comp=False,limit=None):
    n=len(vertices(G)); b0=tau(G)-1; root=('i',G,b0)
    def potential(V,b): return SCALE*(b0-b)-Q*(n-len(V))
    # One selected composition child suffices: split complement into components.
    def nexts(s):
        if s[0]=='i':
            _,E,b=s; V=vertices(E)
            for v in sorted(V):
                N=vertices(incident(E,{v}))-{v}
                removed={v} if v not in I else N|{v}
                H=delete(E,removed); c=b-(1 if v not in I else len(N))
                yield ('i',H,c),V-removed-vertices(H),('exact',v)
            for D,_ in safe_subgraphs(E,b):
                if D!=E:
                    yield ('i',D,b),V-vertices(D),('weakening',)
            cs=comps(E)
            for chosen in subsets(range(len(cs))):
                if not chosen or (len(chosen)==len(cs) and not empty_comp): continue
                H=frozenset().union(*(cs[i] for i in chosen))
                other=[cs[i] for i in range(len(cs)) if i not in chosen]
                if any(len(vertices(B))>len(vertices(H)) for B in other): continue
                for c in range(b-sum(map(tau,other)),tau(H)):
                    if H==E and c==b: continue
                    yield ('i',H,c),frozenset(),('compose',)
            # Segment entry. h counts unprocessed, already covered vertices.
            for D,td in safe_subgraphs(E,b):
                for c in range(b,td):
                    yield ('f',D,frozenset(),c,len(V-vertices(D))),V-vertices(D),('enter',)
        else:
            _,D,J,c,h=s
            T,K,_,W,b,_,Phi=info(s)
            yield ('i',delete(D,J|Phi),b),frozenset(),('close',)
            for v in list(sorted(T))+([None] if h else []):
                take=v is not None and v not in I
                D0=delete(D,{v}) if take else D
                for D1 in subsets(sorted(D0)):
                    J1=(J|({v} if v is not None else set()))&vertices(D1)
                    if len(J1)>m or not J1<=I: continue
                    T1=vertices(D1)-J1
                    h1=h+len(T)-len(T1)-1
                    assert h1>=0
                    Phi1=vertices(incident(D1,J1))-J1
                    H1=delete(D1,J1|Phi1)
                    for c1 in range(c-int(take),len(Phi1)+tau(H1)):
                        target=('f',D1,J1,c1,h1)
                        Z=W-vertices(H1)-Phi1-({v} if v is not None else set())
                        yield target,Z,('process',v)
    best={root:0}; prev={(root,0):None}; queue=deque([(root,0)])
    while queue:
        s,low=queue.popleft()
        if best[s]!=low: continue
        if leaf(s):
            path=[]; key=(s,low)
            while key is not None:
                pred=prev[key]; path.append((key[0],None if pred is None else pred[1])); key=None if pred is None else pred[0]
            return path[::-1],len(best)
        if limit is not None and len(best)>limit: raise RuntimeError('state limit')
        for w,Z,op in nexts(s):
            T,K,c,W,b,J,Phi=info(w)
            a=potential(T,c); z=potential(W|Z,b)
            if len(J)>m or a>t or potential(W,b)>t or z>t or a-low>t: continue
            new=min(low,a)
            if best.get(w,-10**30)>=new: continue
            best[w]=new; prev[w,new]=((s,low),op); queue.append((w,new))
    return None,len(best)

def threshold(G,I,m,empty_comp=False,limit=None):
    # Every threshold lies on 1/100000 grid. Binary search, or finite exact interval.
    n=len(vertices(G))
    values=sorted({0}|{SCALE*a-Q*d for a in range(-2*n,2*n+1) for d in range(-n,n+1) if 0<=SCALE*a-Q*d<=n*SCALE})
    lo=-1; hi=len(values)-1
    maxstates=0
    while hi-lo>1:
        mid=(lo+hi)//2
        path,k=search(G,I,values[mid],m,empty_comp,limit);maxstates=max(k,maxstates)
        if path is None: lo=mid
        else: hi=mid
    path,k=search(G,I,values[hi],m,empty_comp,limit)
    assert path is not None
    return values[hi],max(maxstates,k),path
