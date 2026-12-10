"""Stage 31 finite regression tests; standard library only.
Exact route search for small graphs, not a random-graph experiment.
"""
from itertools import combinations, permutations
from functools import lru_cache
from fractions import Fraction
from collections import deque

P=Fraction(44529,100000)

def subsets(xs):
    xs=tuple(xs)
    for m in range(1<<len(xs)):
        yield frozenset(x for i,x in enumerate(xs) if m>>i&1)

def vertices(E): return frozenset(v for e in E for v in e)
def incident(E,A): return frozenset(e for e in E if any(v in A for v in e))
def delete(E,A): return E-incident(E,A)
@lru_cache(None)
def tau(E):
    V=vertices(E)
    return min(len(A) for A in subsets(V) if incident(E,A)==E)
@lru_cache(None)
def lp(E):
    # Half-integrality of vertex cover LP. Exact enumeration.
    from itertools import product
    V=sorted(vertices(E))
    return min(Fraction(sum(x),2) for x in product(range(3),repeat=len(V))
               if all(x[V.index(a)]+x[V.index(b)]>=2 for a,b in E))

def components(E):
    V=set(vertices(E)); out=[]
    while V:
        A={min(V)}
        while True:
            B=A|set(vertices(incident(E,A)))
            if B==A: break
            A=B
        out.append(incident(E,A)); V-=A
    return out

def partitions(xs):
    if not xs:
        yield (); return
    a,*rest=xs
    for part in partitions(rest):
        yield (a,)+part
        for j in range(len(part)):
            yield part[:j]+(part[j]|a,)+part[j+1:]

# Fact state stores uncovered edges D, rather than covered C.
# Instance: ('i',E,b); fact: ('f',E,b,order,j,D,g).
def fact_info(F):
    _,E,b,order,j,D,g=F; A=frozenset(order[:j]); U=vertices(E)-A
    dead=any(set(e)<=A for e in D)
    J=A&vertices(D)
    Phi=vertices(incident(D,A))-A
    H=delete(D,A|Phi)
    T=vertices(D)-A
    K=delete(D,A)
    return A,U,dead,J,Phi,H,b-g-len(Phi),T,K,b-g

def safe(F):
    _,_,dead,_,_,H,b,_,_,_=fact_info(F)
    return dead or tau(H)>b

def prefix(F,I):
    _,E,b,order,j,D,g=F
    A=frozenset(order[:j]); cover=A-I
    return not incident(D,cover) and g<=len(cover)

def virtual(s):
    if s[0]=='i': return vertices(s[1]),s[1],s[2]
    info=fact_info(s); return info[7],info[8],info[9]

def ordinary(s):
    if s[0]=='i': return vertices(s[1]),s[1],s[2]
    info=fact_info(s); return vertices(info[5]),info[5],info[6]

def mem(s): return 0 if s[0]=='i' else len(fact_info(s)[3])

def potential(T,c,n,b0): return b0-c-(1-P)*(n-len(T))
def is_leaf(s):
    if s[0]=='i': return lp(s[1])>s[2]
    return s[4]==len(s[3])

def routes(G,I,threshold,mmax,drawup=True,full=True,prune=False):
    """Exact bounded normalized single-route reachability for fixed I.
    Composition uses nonempty blocks, deterministic lexicographic tie among
    largest blocks (we permit any tied largest child, equivalently order them).
    Stops may be LP, trivial or terminal fact. No side proof size constraint.
    """
    n=len(vertices(G)); b0=tau(G)-1; root=('i',G,b0)
    @lru_cache(None)
    def nexts(s):
        out=[]
        if is_leaf(s): return () # stopping now can only help feasibility
        if s[0]=='i':
            _,E,b=s; V=vertices(E)
            for v in V:
                N=vertices(incident(E,{v}))-{v}
                removed={v} if v not in I else N|{v}
                H=delete(E,removed); c=b-(1 if v not in I else len(N))
                out.append((('i',H,c),V-removed-vertices(H)))
            for D in subsets(E):
                if D!=E and tau(D)>b:
                    out.append((('i',D,b),V-vertices(D)))
            cs=components(E)
            for blocks in partitions(cs):
                k=len(blocks)
                if k<2: continue
                # Assign true budgets. Contributions b_i+1 <= tau_i;
                # sum b_i+1 = b+1. All possible selected child budgets.
                for H in blocks:
                    if len(vertices(H))!=max(map(lambda e:len(vertices(e)),blocks)): continue
                    others=sum(tau(B) for B in blocks if B!=H)
                    for c in range(b-others,tau(H)):
                        out.append((('i',H,c),frozenset()))
            for order in permutations(V):
                for D in subsets(E):
                    for g in range(b+1-len(V),1):
                        F=('f',E,b,order,0,D,g)
                        if safe(F): out.append((F,V-vertices(fact_info(F)[5])))
        else:
            _,E,b,order,j,D,g=s
            A,U,dead,J,Phi,H,c,T,K,cv=fact_info(s)
            assert not dead
            out.append((('i',H,c),frozenset()))
            v=order[j]; take=v not in I and bool(incident(D,{v}))
            D0=delete(D,{v}) if take else D
            for D1 in subsets(D0):
                for g1 in range(b+1-(len(U)-1), min(j+1,g+int(take))+1):
                    F=('f',E,b,order,j+1,D1,g1)
                    if safe(F) and prefix(F,I):
                        a,u,de,jj,ph,h,cc,*_=fact_info(F)
                        assert not de
                        Z=vertices(H)-vertices(h)-a-ph
                        out.append((F,Z))
        return tuple(out)
    queue=deque([(root,Fraction(0))]); prev={(root,Fraction(0)):None}
    best={root:Fraction(0)}
    while queue:
        s,low=queue.popleft()
        if prune and low<best[s]: continue
        if is_leaf(s):
            path=[]; node=(s,low)
            while node is not None:
                path.append(node[0]); node=prev[node]
            return path[::-1],len(prev)
        for t,Z in nexts(s):
            T,K,c=virtual(t); W,H,b=ordinary(t)
            v=potential(T,c,n,b0); a=potential(W,b,n,b0)
            if t==s or mem(t)>mmax or v>threshold or a>threshold: continue
            if drawup and v-low>threshold: continue
            if full and potential(W|Z,b,n,b0)>threshold: continue
            lo=min(low,v) if drawup else Fraction(0)
            key=(t,lo)
            if prune and t in best and best[t]>=lo: continue
            if key not in prev:
                if prune: best[t]=lo
                prev[key]=(s,low); queue.append(key)
    return None,len(prev)

def check_facts():
    checks=0; pairs=0
    for E in subsets(combinations(range(4),2)):
        V=vertices(E)
        if not E: continue
        order=tuple(sorted(V))
        for j in range(len(V)+1):
            A=frozenset(order[:j]); U=V-A
            for D in subsets(E):
                F=('f',E,0,order,j,D,0)
                a,u,dead,J,Phi,H,b,T,K,c=fact_info(F)
                completions=[Q for Q in subsets(U) if incident(D,Q)==D]
                assert dead == (not completions)
                if completions:
                    assert min(map(len,completions))==len(Phi)+tau(H)
                    for Q in subsets(U):
                        assert (incident(D,Q)==D)==(Phi<=Q and incident(H,Q)==H)
                        checks+=1
                # Correct normalized safe g lower bound.
                for b0 in range(0,len(V)):
                    for g in range(-len(V)-1,j+1):
                        f=('f',E,b0,order,j,D,g)
                        if not dead and safe(f):
                            assert g>=b0+1-len(U)
                        pairs+=1
    print('Completion language checks:',checks,'budget checks:',pairs)

def collision():
    E=frozenset({(0,2),(0,3),(1,2),(1,3)})
    F=('f',E,1,(0,1,2,3),2,frozenset({(0,2),(1,3)}),0)
    G=('f',E,1,(0,1,2,3),2,frozenset({(0,3),(1,2)}),0)
    # Same full derived statistics including exact T,K,J,Phi,H,b,c, dead.
    assert fact_info(F)==fact_info(G) and safe(F) and safe(G)
    target=('f',E,1,(0,1,2,3),3,frozenset({(0,3)}),1)
    def can_take(f,t): return t[5]<=delete(f[5],{2}) and t[6]<=f[6]+1
    assert safe(target) and not can_take(F,target) and can_take(G,target)
    assert prefix(F,frozenset({0,1})) and prefix(G,frozenset({0,1}))
    print('Derived-state collision: same J,Phi,T,K,H,b,c and legality; different legal take targets.')

def check_route():
    G=frozenset(combinations(range(4),2)); I=frozenset({0})
    # Exact minimum threshold .44529 for K4. All potentials lie on grid 1/100000.
    fail,c1=routes(G,I,P-Fraction(1,100000),4)
    good,c2=routes(G,I,P,4)
    assert fail is None and good is not None
    print('K4 exact normalized-route threshold:',P,'states below/at:',c1,c2)
    print('Witness:',good)
    checks=0
    for I in (frozenset(),frozenset({0})):
        for t in (Fraction(0),Fraction(1,5),P-Fraction(1,100000),P,Fraction(1,2),Fraction(4,5)):
            for m in (0,1,4):
                a,_=routes(G,I,t,m,prune=False); b,_=routes(G,I,t,m,prune=True)
                assert bool(a)==bool(b); checks+=1
    print('Running-min dominance comparisons:',checks)
    # All tested paths can stop at LP; this does not determine a DAG minimum.

if __name__=='__main__':
    check_facts(); collision(); check_route()
