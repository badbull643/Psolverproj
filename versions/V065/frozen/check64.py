"""Check all proof objects against the original sets. No solver import."""
from verify import check

def signed(S,A,z):
    assert len(z)==len(A) and all(type(x)==int for x in z)
    left=[0]*S.bit_length()
    cost=len(z)+len(left)
    for j,w in enumerate(z):
        if not w: continue
        a=A[j];assert a&S==a
        while a:
            b=a&-a; a-=b; i=b.bit_length()-1
            left[i]+=w;cost+=1+abs(left[i]).bit_length()//64
    assert all(x==((S>>i)&1) for i,x in enumerate(left))
    return cost

def final(n,A,P):
    assert __debug__ and n>0 and all(type(a)==int and 0<a<1<<n for a in A)
    if P[0]!='quad':return check(n,A,P)
    # Symbolic expansion in a different representation from the solver.
    rows=P[1]; assert rows and len(set(map(tuple,rows)))==len(rows)
    terms=set(); cost=n+len(A)
    for i,j in rows:
        assert type(i)==type(j)==int and 0<=i<n and -1<=j<len(A)
        cost+=len(A)+1
        terms.symmetric_difference_update([(j,)] if j>=0 else [()])
        for k,a in enumerate(A):
            if not a>>i&1:continue
            cost+=1
            if j<0 or j==k: t=(k,)
            elif a&A[j]: continue
            else:t=(min(k,j),max(k,j))
            terms.symmetric_difference_update([t])
    assert terms=={()}
    return cost

def evidence(n,A,D):
    """Audit the trigger trail, including at a cap."""
    U=(1<<n)-1;cost=0
    if 'root' in D:cost+=signed(U,A,D['root'])
    if 'child' in D:
        i,j,z=D['child'];assert 'root' in D and 0<=i<n and 0<=j<len(A) and A[j]>>i&1
        cost+=signed(U^A[j],A,z)+1
    if 'term' in D:
        # Independently evaluate the synthesised expression, including transport.
        assert 'child' in D
        def ev(t,a,b):
            nonlocal cost
            cost+=1
            if t=='a':return a
            if t=='b':return b
            if t[0]=='~':return 1-ev(t[1],a,b)
            op,l,r=t;assert op in ['|','^']
            x=ev(l,a,b);y=ev(r,a,b)
            return x|y if op=='|' else x^y
        f=[ev(D['term'],a,b) for a in range(2) for b in range(2)]
        assert f in ([0,0,0,1],[0,1,0,0])
        i,j=D['failure'];assert 0<=i<n and 0<=j<len(A)
        z=D['root']; a=z[j]%2; cost+=len(A)
        # Extend by evaluation on odd coordinates with conflicts set to zero.
        assert sum(f[2*a+(z[k]%2)] if k==j or not A[j]&v else f[z[k]%2] for k,v in enumerate(A) if v>>i&1)%2!=f[2*a+1]
    return cost
