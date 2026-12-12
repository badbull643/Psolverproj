"""Independent checking over raw equations, no generator or learner imported."""
from itertools import permutations
def outcomes(D):
    k,n,N,X,U,terms=D
    if k=='pick':return [1<<j for j in range(U.bit_length()) if U>>j&1]
    if k=='match':
        return [w for P in permutations(range(n)) if (w:=sum(1<<(i*n+P[i]) for i in range(n)))&U==w]
    ans=[]
    def dfs(path,w):
        i=path[-1]
        if i==n-1:ans.append(w);return
        for j in range(n):
            v=1<<(i*n+j)
            if U&v and j not in path:dfs(path+[j],w|v)
    dfs([0],0)
    return sorted(ans)
def test(a,h):return (a&h).bit_count()%2
def equation(X,a):
    f=0
    for i,x in enumerate(X):
        if a>>i&1:f^=x
    return f
def read(D,h):
    assert 0<=h<(1<<D[2])
    A=D[4]
    for L,E in D[5]:
        if all(test(a,h)==b for a,b in E):A&=~L
    return sum(test(a,h)<<j for j,a in enumerate(D[3])),A
def impossible(E):
    # Pivot on the least significant column, eliminating from every other row.
    rows=[(a<<1)|b for a,b in E]
    while rows:
        v=rows.pop()
        if v==1:return True
        if v:
            low=(v&-v) if not v&1 else ((v-1)&(1-v))
            rows=[r^v if r&low else r for r in rows]
    return False
def valid(D,kind,result):
    if result is None or result=='cap':return
    k,n,N,X,U,terms=D;O=outcomes(D)
    def leaf(w,P):
        assert w in O
        for A,E in terms:
            if A&w:assert impossible(list(E)+P)
    def walk(t,P):
        if len(t)==1:leaf(t[0],P)
        else:
            assert 0<=t[0]<len(X)
            for b in (0,1):walk(t[1+b],P+[(X[t[0]],b)])
    if kind=='tree':walk(result,[])
    else:
        a,l,r=result;assert 0<=a<1<<len(X)
        leaf(l,[(equation(X,a),0)]);leaf(r,[(equation(X,a),1)])
def contradictions(D,cert,full):
    O=outcomes(D)
    if full:assert set((a,b) for a,b,L in cert)==set(permutations(O,2)) and len(O)>=2
    for a,b,L in cert:
        rhs=mask=0
        for h,i in L:
            x,A=read(D,h)
            assert i in (0,1) and (a,b)[i]&~A
            mask^=x;rhs^=1-i
        assert mask==0 and rhs==1
