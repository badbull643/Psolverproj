"""Separate local synthesis diagnostic. No product, transport or clash template."""
from engine import ids
def plain(n,A,z,affine=False):
    odd={j for j,x in enumerate(z) if x%2}
    cost=len(A);L=[[] for _ in range(n)]
    for j,a in enumerate(A):
        for i in ids(a):L[i].append(j);cost+=1
    for i,O in enumerate(L):
        cost+=len(O)
        if sum(j in odd for j in O)>1:break
    else:return dict(result='rounded',cost=cost)
    d=len(O);target=1<<d;full=2*target-1
    # semantics on all local alternatives and one alleged assignment
    T={1<<j | (target if k in odd else 0):k for j,k in enumerate(O)}
    cost+=d
    while True:
        V=list(T)
        for a in V:
            T.setdefault(full^a,['~',T[a]]);cost+=1
            for b in V:
                for op in ('^',) if affine else ('^','|'):
                    val=a^b if op=='^' else a|b
                    T.setdefault(val,[op,T[a],T[b]]);cost+=1
                    if val==target or val==target-1:
                        t=T[val] if val==target else ['~',T[val]]
                        return dict(result='separator',cost=cost+1,row=i,expr=t)
                    if cost>=50000:return dict(result='limit',cost=cost)
        if len(T)==len(V):return dict(result='closed',cost=cost)
def diagnose(n,A,z,R):
    if R['result']!='separator':return 0
    i=R['row'];O=[k for k,a in enumerate(A) if a>>i&1];cost=len(A)
    def ev(t,x):
        nonlocal cost
        cost+=1
        if type(t)==int:
            assert t in O
            return int(t in x)
        if t[0]=='~':return 1-ev(t[1],x)
        a,b=ev(t[1],x),ev(t[2],x)
        return a^b if t[0]=='^' else a|b
    assert all(not ev(R['expr'],{j}) for j in O)
    assert ev(R['expr'],{j for j,w in enumerate(z) if w%2})
    return cost+len(A)

def classify(R):
    # Post-score only. Does the unrestricted Boolean function equal a two-leaf product?
    # Recognise independence of all other leaves by a full truth table on support.
    if R['result']!='separator':return 'none'
    def variables(t):
        if type(t)==int:return {t}
        return set().union(*(variables(u) for u in t[1:]))
    T=R['expr'];J=sorted(variables(T))
    if len(J)>12:return 'too large'
    def value(t,b):
        if type(t)==int:return (b>>J.index(t))&1
        if t[0]=='~':return 1-value(t[1],b)
        x,y=value(t[1],b),value(t[2],b)
        return x|y if t[0]=='|' else x^y
    H={x for x in range(1<<len(J)) if value(T,x)}
    for h in H:
        if h.bit_count()==2 and H=={x for x in range(1<<len(J)) if x&h==h}:return 'pair'
    return 'other'
