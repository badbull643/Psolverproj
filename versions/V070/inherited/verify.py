"""Independent direct evaluation. No imports of the learner, word engine or generator."""
from itertools import combinations
def labels(L):
    return tuple(L.index(x) for x in L)
def data(A,b):
    words={tuple(b)};active=list(words)
    for v in active:
        for a in A:
            c=tuple(v[x] for x in a)
            if c not in words:words.add(c);active.append(c)
    # All binary sums of individual observed columns, modulo overall complement.
    space={0}
    for v in words:
        m=sum((j!=v[0])<<i for i,j in enumerate(v))
        if m not in space:space.update([x^m for x in space])
    return space
def admissible(space,H):
    return [m for m in space if all(s or ((m>>i)^(m>>j))&1==0 for i,j,s in H)]
def relation(n,S):
    R=[sum(((x>>i)&1)<<k for k,x in enumerate(S)) for i in range(n)]
    return labels(R)
def explains(n,S,H):
    R=relation(n,S)
    return all((R[i]!=R[j])==s for i,j,s in H)
def strict(n,H):
    pool=[{i} for i in range(n)]
    for i,j,s in H:
        if not s:
            c=pool[i]|pool[j]
            for v in c:pool[v]=c
    R=[min(z) for z in pool];D={frozenset((R[i],R[j])) for i,j,s in H if s}
    if any(len(z)==1 for z in D):return 'conflict',None
    return ('unique' if len(D)==len(set(R))*(len(set(R))-1)//2 else 'ask'),tuple(R)
def decision(n,space,H,r,unrestricted=False):
    state=r['state']
    if unrestricted:
        k,R=strict(n,H);assert k==state
    else:
        S=admissible(space,H);R=relation(n,S)
        possible=all((R[i]!=R[j])==s for i,j,s in H)
        if state=='conflict':assert not possible
        else:assert possible
        if state=='unique':
            # Try every potential extra equal pair. Cache identical retained test sets.
            tried=set()
            for i,j in combinations(range(n),2):
                if R[i]!=R[j]:
                    K=tuple(x for x in S if ((x>>i)^(x>>j))&1==0)
                    if K in tried:continue
                    tried.add(K)
                    assert not explains(n,K,H)
    if state=='unique':assert labels(r['answer'])==R
    if state=='ask':
        i,j=r['pair'];ys=[]
        for part in [r['first'],r['second']]:
            assert all((part[u]!=part[v])==s for u,v,s in H)
            if not unrestricted:
                extra=[(u,v,False) for u,v in enumerate(labels(part))]
                assert relation(n,admissible(space,extra))==labels(part)
            ys.append(part[i]==part[j])
        assert ys[0]!=ys[1]
def word(A,b,w):
    col=[]
    for i in range(len(b)):
        for j in w:i=A[j][i]
        col.append(b[i])
    return sum(x<<i for i,x in enumerate(col))
def depth(A,b,L):
    n=len(b);seen={tuple(b)};level=[tuple(b)];S={0}
    for d in range(n+1):
        for v in level:
            m=sum((x^v[0])<<i for i,x in enumerate(v))
            if m not in S:S.update([z^m for z in S])
        extra=[(u,v,False) for u,v in enumerate(labels(L))]
        if relation(n,admissible(S,extra))==labels(L):return d
        new={tuple(v[j] for j in a) for a in A for v in level}-seen
        if not new:return None
        level=new;seen|=new
def construction(A,b,L,r):
    V=range(len(b));C=[word(A,b,w) for w in r['words']]
    for m in r['log']:
        p=m['mask'];i,j=m['pair'];assert L[i]!=L[j]
        assert all((p&x).bit_count()%2==0 for x in C[:m['available']])
        y=p^(1<<i)^(1<<j)
        assert all(sum(y>>v&1 for v in V if L[v]==z)%2==0 for z in set(L))
        if 'chosen' in m:assert (word(A,b,m['chosen'])&p).bit_count()%2==1
    if r['status']=='solved':
        output=[tuple(sum((x>>i)&1 for j,x in enumerate(C) if m>>j&1)%2 for m in r['tuple']) for i in V]
        assert labels(output)==labels(L)
    elif r['status']=='impossible':
        p=r['log'][-1]['mask'];assert all((p&c).bit_count()%2==0 for c in data(A,b))
    else:assert r['status']=='cap'
